"""Check the custom-message inference path using an existing tiny local adapter.

Run scripts/smoke_training.py first, then pass its adapter directory. This does
not train, download weights, use Gemini, or measure mathematical accuracy.
"""

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", required=True, type=Path)
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_DATASETS_OFFLINE="1", TOKENIZERS_PARALLELISM="false", CUDA_VISIBLE_DEVICES="")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from solve_local import generate
    from solver_prompt import format_messages

    torch.set_num_threads(2)
    adapter = args.adapter.resolve()
    adapter_config = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    base_path = Path(adapter_config["base_model_name_or_path"])
    if not base_path.is_dir():
        parser.error("The smoke adapter must reference an existing local tiny base model.")
    base_config = json.loads((base_path / "config.json").read_text(encoding="utf-8"))
    if base_config.get("hidden_size", 1_000_000) > 128 or base_config.get("num_hidden_layers", 1_000_000) > 2:
        parser.error("This check accepts only a tiny smoke model, never production Qwen weights.")
    tokenizer = AutoTokenizer.from_pretrained(adapter, local_files_only=True)
    problem = "What is 1 + 1?"
    messages = [{"role": "system", "content": "You are a mathematical olympiad solver."},
                {"role": "user", "content": "What is 2 + 2?"}]
    expected_default = tokenizer.apply_chat_template(
        format_messages(problem), tokenize=True, add_generation_prompt=True, return_tensors="pt",
    )
    expected_custom = tokenizer.apply_chat_template(
        messages, tokenize=True, add_generation_prompt=True, return_tensors="pt",
    )
    if torch.equal(expected_default, expected_custom):
        raise AssertionError("Smoke prompts must produce different input tokens.")
    model_args = argparse.Namespace(adapter=adapter, base_model=None, revision=None,
                                    offline=True, device="cpu", max_new_tokens=2)
    real_loader = AutoModelForCausalLM.from_pretrained
    observed = []

    def load_and_observe(*loader_args, **loader_kwargs):
        model = real_loader(*loader_args, **loader_kwargs)
        first_call = []

        def capture_first_input(module, positional, keyword):
            if not first_call:
                input_ids = keyword.get("input_ids")
                if input_ids is None and positional:
                    input_ids = positional[0]
                if input_ids is not None:
                    first_call.append(True)
                    observed.append(input_ids.detach().cpu().clone())
        model.register_forward_pre_hook(capture_first_input, with_kwargs=True)
        return model

    with patch.object(AutoModelForCausalLM, "from_pretrained", side_effect=load_and_observe):
        default_output = generate(model_args, problem)
        custom_output = generate(model_args, problem, messages=messages)
    if len(observed) != 2:
        raise AssertionError("Both real inference runs must reach the model forward pass.")
    torch.testing.assert_close(observed[0], expected_default, rtol=0, atol=0)
    torch.testing.assert_close(observed[1], expected_custom, rtol=0, atol=0)
    if not isinstance(default_output, str) or not isinstance(custom_output, str):
        raise AssertionError("Both inference paths must return decoded text.")
    args.output_root.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="smoke-messages-", dir=args.output_root)).resolve()
    result = {"status": "passed", "network": "disabled", "production_model_used": False,
              "real_adapter_reload_and_inference_runs": 2,
              "default_prompt_tokens_match": True, "custom_prompt_tokens_match": True,
              "default_prompt_tokens": int(expected_default.shape[-1]),
              "custom_prompt_tokens": int(expected_custom.shape[-1]),
              "note": "Tiny-model input-routing check, not mathematical accuracy evidence."}
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: default/custom message inference; evidence at {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
