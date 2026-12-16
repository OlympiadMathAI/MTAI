"""Run an offline calculator planner and write the answer with Pilot 004."""

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.calculator_tool import REQUEST_TOKENS, handle_request, with_calculation
from mtai.planner_policy import POLICIES, extract, messages
from mtai.providers import qwen_messages
from scripts.evaluate_calculator import batch
from scripts.evaluate_calculator_pairs import ANSWER_TOKENS
from scripts.evaluate_local import digest, save_json
from scripts.planner_soup import MODEL, REVISION
from scripts.sample_finite_rewards import load_checkpoint


WRITER_SHA256 = "2a027677fc30609fe4b8432c9b6b9f5987b9ffa0a579791a38ef0a293156e432"


def verify(adapter, role):
    receipt = json.loads((adapter / "pilot-checkpoint.json").read_bytes())
    config = json.loads((adapter / "adapter_config.json").read_bytes())
    if (receipt.get("model") != MODEL or receipt.get("revision") != REVISION
            or config.get("base_model_name_or_path") != MODEL or config.get("revision") != REVISION
            or digest(adapter / "adapter_config.json") != receipt.get("config_sha256")
            or digest(adapter / "adapter_model.safetensors") != receipt.get("adapter_sha256")):
        raise ValueError(f"Unexpected {role} checkpoint, hash or model revision")
    if role == "writer" and (receipt.get("step") != 14 or receipt["adapter_sha256"] != WRITER_SHA256):
        raise ValueError("The writer must be Pilot 004 step 14")
    if (config.get("peft_type") != "LORA" or config.get("task_type") != "CAUSAL_LM"
            or config.get("bias", "none") != "none" or config.get("lora_bias")
            or config.get("modules_to_save") or config.get("trainable_token_indices")
            or config.get("layer_replication")):
        raise ValueError(f"Expected a switchable LoRA adapter for {role}")
    return receipt


def activate(model, name):
    model.set_adapter(name)
    model.requires_grad_(False)
    model.eval()
    state = model.get_model_status()
    if (state.enabled is not True or state.merged_adapters
            or state.active_adapters != [name] or state.trainable_params):
        raise RuntimeError(f"Could not isolate the {name} adapter for inference")


def answer_warning(calculation, solution, eos):
    """Compare one explicit integer answer to a tool result, without choosing a winner."""
    if not eos or calculation["status"] != "computed" or solution.count(r"\boxed") != 1:
        return None
    value = calculation["value"]
    box = re.search(r"\\boxed\s*\{\s*([+-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+))\s*\}", solution)
    if not box or not re.fullmatch(r"-?[0-9]+", value):
        return None
    number = box[1].replace(",", "")
    if max(len(number), len(value)) > 256 or int(number) == int(value):
        return None
    return (f"The writer gave {number} and the calculator returned {value}. "
            "Check which quantity each number represents. The calculation may be an intermediate step.")


def solve(*, writer, planner, policy, problem, output, threads=5, request_only=False):
    problem = problem.strip()
    if not problem or threads < 1 or policy not in POLICIES:
        raise ValueError("Expected a problem, positive thread count and known policy")
    writer_info = verify(writer, "writer")
    planner_info = verify(planner, "planner")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Use a new or empty output directory")
    with (output / "problem.txt").open("x", encoding="utf-8") as stream:
        stream.write(problem)

    # The pinned loader enables offline mode before importing Transformers,
    # loads the base on CPU in FP32 and attaches the original writer as default.
    model, tok = load_checkpoint(writer, writer_info, threads)
    model.load_adapter(str(planner), adapter_name="planner", is_trainable=False,
                       torch_device="cpu", local_files_only=True, strict_adapter_check="error")
    activate(model, "planner")
    request, = batch(output / "request.json", model, tok, [("request", problem)],
                     [messages(problem, policy)], REQUEST_TOKENS)
    raw = request["raw"]
    (output / "calculator-request.txt").write_text(raw, encoding="utf-8")
    calculation = (handle_request(extract(raw, policy)) if request["eos"]
                   else {"status": "rejected", "reason": "token_limit"})
    result = dict(run_dir=str(output.resolve()), writer=writer_info, planner=planner_info,
                  policy=policy, request_only=request_only, request_raw=raw, request_eos=request["eos"],
                  calculator=calculation, solution=None, solution_eos=None, verified=False, warning=None,
                  artifacts={"calculator_request": "calculator-request.txt"})
    if not request_only:
        # A separate generation starts with a fresh cache and only the validated
        # expression and value. No planner explanation enters the writer prompt.
        activate(model, "default")
        prompt = with_calculation(problem, calculation)
        answer, = batch(output / "answer.json", model, tok, [("answer", problem)],
                        [qwen_messages(prompt)], ANSWER_TOKENS)
        (output / "solution.txt").write_text(answer["raw"], encoding="utf-8")
        result.update(solution=answer["raw"], solution_eos=answer["eos"])
        result["warning"] = answer_warning(calculation, answer["raw"], answer["eos"])
        result["artifacts"]["solution"] = "solution.txt"
    save_json(output / "result.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--writer", type=Path, required=True, help="Pilot 004 step 14 adapter directory")
    parser.add_argument("--planner", type=Path, required=True, help="Calculator adapter directory")
    parser.add_argument("--policy", choices=POLICIES, required=True)
    parser.add_argument("--problem", required=True)
    parser.add_argument("--output", type=Path, required=True, help="New or empty directory")
    parser.add_argument("--threads", type=int, default=5)
    parser.add_argument("--request-only", action="store_true", help="Run only the calculator request")
    args = parser.parse_args(argv)
    try:
        result = solve(**vars(args))
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
