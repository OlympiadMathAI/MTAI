"""Run the open math model or a trained LoRA adapter without Gemini."""

import argparse
from contextlib import contextmanager
from contextvars import ContextVar
import json
import sys
from pathlib import Path

from solver_prompt import extract_solution, format_messages


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    model = parser.add_mutually_exclusive_group()
    model.add_argument("--adapter", type=Path, help="Saved PEFT adapter directory")
    model.add_argument("--base-model", help="Run the unadapted model for comparison")
    parser.add_argument("--revision", help="Base model commit, if not recorded by training")
    problem = parser.add_mutually_exclusive_group()
    problem.add_argument("--problem")
    problem.add_argument("--problem-file", type=Path)
    parser.add_argument("--max-new-tokens", type=int, default=1536)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--offline", action="store_true", help="Use local files/cache only")
    parser.add_argument("--raw", action="store_true", help="Show unverified raw output without checking solution markers")
    parser.add_argument("--raw-output", type=Path, default=Path("debug_local_response.txt"))
    return parser


def read_problem(args: argparse.Namespace) -> str:
    if args.problem is not None:
        problem = args.problem
    elif args.problem_file:
        problem = args.problem_file.read_text(encoding="utf-8")
    else:
        print("Paste the problem; enter END on a separate line when finished.")
        lines = []
        for line in sys.stdin:
            if line.strip() == "END":
                break
            lines.append(line.rstrip("\n"))
        problem = "\n".join(lines)
    if not problem.strip():
        raise ValueError("The problem statement cannot be empty.")
    return problem.strip()


_session = ContextVar("mtai_model_session", default=None)


@contextmanager
def model_session():
    """Share one loaded model across the calls of a single solve."""
    cache = {}
    token = _session.set(cache)
    try:
        yield
    finally:
        cache.clear()
        _session.reset(token)


def _session_model(args: argparse.Namespace):
    cache = _session.get()
    if cache is None:
        return _load_model(args)
    key = (args.adapter, args.base_model, args.revision, args.device, args.offline)
    if key not in cache:
        # Release the old weights before loading another configuration.
        cache.clear()
        cache[key] = _load_model(args)
    return cache[key]


def _load_model(args: argparse.Namespace):
    import torch
    from peft import PeftConfig, PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    adapter = args.adapter if args.adapter else (None if args.base_model else Path("outputs/math-lora"))
    revision = args.revision
    if adapter:
        if not (adapter / "adapter_config.json").is_file():
            raise ValueError(f"No trained adapter in {adapter}. Train first or use --base-model.")
        adapter_config = PeftConfig.from_pretrained(str(adapter), local_files_only=True)
        model_id = adapter_config.base_model_name_or_path
        manifest_path = adapter / "training_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        saved_revision = manifest.get("model_revision") or adapter_config.revision
        if revision and saved_revision and revision != saved_revision:
            raise ValueError("--revision differs from the base revision recorded by training.")
        revision = saved_revision or revision
        tokenizer_id = str(adapter) if (adapter / "tokenizer_config.json").exists() else model_id
    else:
        model_id = args.base_model
        tokenizer_id = model_id

    device = ("cuda" if torch.cuda.is_available() else "cpu") if args.device == "auto" else args.device
    if device == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA is unavailable. Use --device cpu for local inference.")
    dtype = torch.float32 if device == "cpu" else (
        torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    )
    tokenizer = AutoTokenizer.from_pretrained(
        tokenizer_id, revision=revision if tokenizer_id == model_id else None,
        trust_remote_code=False, local_files_only=args.offline,
    )
    if not tokenizer.chat_template:
        raise ValueError("This model needs a chat template matching its training format.")
    model = AutoModelForCausalLM.from_pretrained(
        model_id, revision=revision, dtype=dtype,
        trust_remote_code=False, local_files_only=args.offline,
    ).to(device)
    if adapter:
        model = PeftModel.from_pretrained(model, str(adapter), local_files_only=True)
    model.eval()
    return model, tokenizer, device


def generate(args: argparse.Namespace, problem: str, *,
             messages: list[dict[str, str]] | None = None, message_builder=None) -> str:
    """Generate using the training chat format, or an explicit workflow prompt."""
    if messages is not None and message_builder is not None:
        raise ValueError("Choose explicit messages or a tokenizer-aware message builder, not both.")
    import torch

    model, tokenizer, device = _session_model(args)
    context_limit = getattr(model.config, "max_position_embeddings", 4096)
    if message_builder is not None:
        messages = message_builder(tokenizer, context_limit)
        if (not isinstance(messages, list) or not messages
                or any(not isinstance(message, dict) or not isinstance(message.get("role"), str)
                       or not isinstance(message.get("content"), str) for message in messages)):
            raise ValueError("The message builder must return a nonempty list of role/content messages.")
    inputs = tokenizer.apply_chat_template(
        format_messages(problem) if messages is None else messages,
        tokenize=True, add_generation_prompt=True,
        return_tensors="pt", return_dict=True,
    ).to(device)
    prompt_length = inputs["input_ids"].shape[-1]
    if prompt_length + args.max_new_tokens > context_limit:
        raise ValueError(
            f"Prompt ({prompt_length}) plus requested output ({args.max_new_tokens}) "
            f"exceeds the model's {context_limit}-token context. Shorten the prompt "
            "or reduce --max-new-tokens."
        )
    with torch.inference_mode():
        output = model.generate(
            **inputs, max_new_tokens=args.max_new_tokens, do_sample=False,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id,
        )
    return tokenizer.decode(output[0, prompt_length:], skip_special_tokens=True)


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.max_new_tokens < 1:
            raise ValueError("--max-new-tokens must be positive.")
        problem = read_problem(args)
        raw_text = generate(args, problem)
        args.raw_output.write_text(raw_text, encoding="utf-8")
        solution = raw_text if args.raw else extract_solution(raw_text)
    except (ValueError, OSError, ImportError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if args.raw:
        print("\n--- Raw model output (unverified; may be incomplete) ---\n")
    else:
        print("\n--- Model solution (not mathematically verified) ---\n")
    print(solution)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
