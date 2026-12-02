"""Fine-tune an open math model with LoRA on prepared problem/solution pairs.

Run ``python train.py --help`` without installing the training dependencies.
The original Gemini API client is independent of this training path.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
from typing import Any


DEFAULT_MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"


def read_training_splits(data_dir: Path) -> tuple[list[dict], list[dict]]:
    """Reject malformed rows, duplicate questions, and train/validation leakage."""
    from prepare_data import normalize_problem

    splits = []
    questions: set[str] = set()
    for filename in ("train.jsonl", "validation.jsonl"):
        rows = []
        path = data_dir / filename
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if not isinstance(row, dict) or any(
                    not isinstance(row.get(key), str) or not row[key].strip()
                    for key in ("problem", "solution")
                ):
                    raise ValueError(f"{path}:{line_number}: expected nonempty problem and solution strings")
                question = normalize_problem(row["problem"])
                if question in questions:
                    raise ValueError(f"{path}:{line_number}: duplicate question within or between splits")
                questions.add(question)
                rows.append(row)
        if not rows:
            raise ValueError(f"{path} has no examples; prepare a nonempty training and validation split")
        splits.append(rows)
    return splits[0], splits[1]


def encode_example(row: dict, tokenizer: Any, max_length: int) -> dict | None:
    """Keep complete solutions and apply loss only to assistant completion tokens."""
    from solver_prompt import format_messages

    prefix_ids = tokenizer.apply_chat_template(
        format_messages(row["problem"]), tokenize=True, add_generation_prompt=True
    )
    input_ids = tokenizer.apply_chat_template(
        format_messages(row["problem"], row["solution"]),
        tokenize=True,
        add_generation_prompt=False,
    )
    if input_ids[:len(prefix_ids)] != prefix_ids:
        raise ValueError(
            "This tokenizer's chat template changes the prompt when the answer is added; "
            "cannot safely mask prompt loss. Use the supported Qwen model/template."
        )
    if len(input_ids) <= len(prefix_ids):
        raise ValueError("Chat template produced no assistant completion tokens")
    if len(input_ids) > max_length:
        return None
    return {
        "input_ids": input_ids,
        "attention_mask": [1] * len(input_ids),
        "labels": [-100] * len(prefix_ids) + input_ids[len(prefix_ids):],
    }


def prepare_examples(rows: list[dict], tokenizer: Any, max_length: int) -> tuple[list[dict], int]:
    examples = []
    dropped = 0
    for row in rows:
        example = encode_example(row, tokenizer, max_length)
        if example is None:
            dropped += 1
        else:
            examples.append(example)
    return examples, dropped


class CompletionCollator:
    """Right-pad tokens while excluding every padding token from the loss."""

    def __init__(self, tokenizer: Any):
        if tokenizer.pad_token_id is None:
            raise ValueError("Tokenizer needs a pad token")
        self.pad_token_id = tokenizer.pad_token_id

    def __call__(self, features: list[dict]) -> dict:
        import torch

        width = max(len(feature["input_ids"]) for feature in features)
        batch = {"input_ids": [], "attention_mask": [], "labels": []}
        for feature in features:
            padding = width - len(feature["input_ids"])
            batch["input_ids"].append(feature["input_ids"] + [self.pad_token_id] * padding)
            batch["attention_mask"].append(feature["attention_mask"] + [0] * padding)
            batch["labels"].append(feature["labels"] + [-100] * padding)
        return {key: torch.tensor(value, dtype=torch.long) for key, value in batch.items()}


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Hugging Face model ID or local model directory")
    parser.add_argument("--revision", default="main", help="Model revision; resolved to a commit for Hub models")
    parser.add_argument("--data-dir", type=Path, default=Path("data/math"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/math-lora"))
    parser.add_argument("--max-length", type=int, default=2048, help="Drop longer examples; never truncate solutions")
    parser.add_argument("--max-steps", type=int, default=-1, help="Positive value overrides epochs")
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--lora-rank", type=int, default=16)
    parser.add_argument("--load-in-4bit", action="store_true", help="Use QLoRA; requires CUDA and bitsandbytes")
    parser.add_argument("--allow-cpu", action="store_true", help="Allow very slow CPU training, mainly for tiny smoke tests")
    return parser


def train(args: argparse.Namespace) -> Path:
    for key in ("max_length", "batch_size", "gradient_accumulation_steps", "lora_rank"):
        if getattr(args, key) <= 0:
            raise ValueError(f"--{key.replace('_', '-')} must be positive")
    if not math.isfinite(args.epochs) or args.epochs <= 0:
        raise ValueError("--epochs must be finite and positive")
    if not math.isfinite(args.learning_rate) or args.learning_rate <= 0:
        raise ValueError("--learning-rate must be finite and positive")
    if args.max_steps != -1 and args.max_steps <= 0:
        raise ValueError("--max-steps must be -1 or a positive integer")
    if args.output_dir.exists() and (not args.output_dir.is_dir() or any(args.output_dir.iterdir())):
        raise ValueError(f"Output path is not an empty directory: {args.output_dir}; choose a new --output-dir")
    training_rows, validation_rows = read_training_splits(args.data_dir)

    try:
        import torch
        from huggingface_hub import HfApi
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from transformers import (
            AutoConfig, AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
            Trainer, TrainingArguments, set_seed,
        )
    except ImportError as error:
        raise RuntimeError("Install requirements-training.txt in your training environment first") from error

    cuda = torch.cuda.is_available()
    if not cuda and not args.allow_cpu:
        raise RuntimeError(
            "No CUDA GPU is available. Run this on a CUDA GPU with a CUDA-enabled PyTorch build. "
            "Use --allow-cpu only for a tiny model smoke test or deliberately slow CPU training."
        )
    if args.load_in_4bit and not cuda:
        raise ValueError("--load-in-4bit requires a CUDA GPU in this training pipeline")
    if args.load_in_4bit:
        try:
            import bitsandbytes  # noqa: F401
        except ImportError as error:
            raise RuntimeError("Install requirements-qlora.txt before using --load-in-4bit") from error

    set_seed(args.seed)
    local_model = Path(args.model).is_dir()
    revision = None if local_model else HfApi().model_info(args.model, revision=args.revision).sha
    if not local_model and not revision:
        raise ValueError("Could not resolve an immutable model revision")
    model_kwargs = {"trust_remote_code": False}
    if revision is not None:
        model_kwargs["revision"] = revision
    config = AutoConfig.from_pretrained(args.model, **model_kwargs)
    context_limit = getattr(config, "max_position_embeddings", None)
    if context_limit is not None and args.max_length > context_limit:
        raise ValueError(f"--max-length {args.max_length} exceeds model context limit {context_limit}")
    tokenizer = AutoTokenizer.from_pretrained(args.model, **model_kwargs)
    if not tokenizer.chat_template:
        raise ValueError("Model tokenizer has no chat template; choose an instruction-tuned model")
    if tokenizer.pad_token_id is None:
        if tokenizer.eos_token_id is None:
            raise ValueError("Model tokenizer has neither a pad token nor an EOS token")
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    train_examples, dropped_train = prepare_examples(training_rows, tokenizer, args.max_length)
    validation_examples, dropped_validation = prepare_examples(validation_rows, tokenizer, args.max_length)
    if not train_examples or not validation_examples:
        raise ValueError(
            "No complete examples remain in at least one split after length filtering. "
            "Increase --max-length within the model context limit or prepare more examples."
        )
    print(
        f"Kept {len(train_examples)} training / {len(validation_examples)} validation examples; "
        f"dropped {dropped_train} / {dropped_validation} overlong examples."
    )
    bf16 = cuda and torch.cuda.is_bf16_supported()
    dtype = torch.bfloat16 if bf16 else (torch.float16 if cuda else torch.float32)
    load_kwargs = dict(model_kwargs, torch_dtype=dtype)
    if args.load_in_4bit:
        load_kwargs.update(
            quantization_config=BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
                bnb_4bit_compute_dtype=dtype,
            ),
            device_map={"": torch.cuda.current_device()},
        )
    model = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    model.config.use_cache = False
    if args.load_in_4bit:
        model = prepare_model_for_kbit_training(
            model, gradient_checkpointing_kwargs={"use_reentrant": False}
        )
    lora_config = LoraConfig(
        r=args.lora_rank,
        lora_alpha=2 * args.lora_rank,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        bias="none",
        task_type="CAUSAL_LM",
    )
    # PEFT records the immutable revision in adapter_config.json for later loading.
    lora_config.revision = revision
    model = get_peft_model(model, lora_config)
    model.enable_input_require_grads()
    model.print_trainable_parameters()

    manifest_path = args.output_dir / "training_manifest.json"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    data_manifest_path = args.data_dir / "manifest.json"
    data_manifest = json.loads(data_manifest_path.read_text(encoding="utf-8")) if data_manifest_path.exists() else None
    manifest = {
        "status": "training",
        "model": args.model,
        "model_revision": revision,
        "settings": {key: str(value) if isinstance(value, Path) else value for key, value in vars(args).items()},
        "device": torch.cuda.get_device_name() if cuda else "cpu",
        "dtype": str(dtype),
        "counts": {
            "train": len(train_examples), "validation": len(validation_examples),
            "dropped_overlong_train": dropped_train, "dropped_overlong_validation": dropped_validation,
        },
        "data_manifest": data_manifest,
        "data_sha256": {name: file_hash(args.data_dir / name) for name in ("train.jsonl", "validation.jsonl")},
        "versions": {name: importlib.metadata.version(name) for name in ("torch", "transformers", "peft", "accelerate")},
        "evaluation_note": "Held-out completion loss measures fit to reference text, not mathematical correctness.",
    }
    write_json(manifest_path, manifest)

    training_args = TrainingArguments(
        output_dir=str(args.output_dir),
        num_train_epochs=args.epochs,
        max_steps=args.max_steps,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        learning_rate=args.learning_rate,
        # A one-step smoke run must actually update weights rather than spend
        # its only optimizer step at the warmup schedule's initial zero LR.
        warmup_ratio=0.0 if args.max_steps == 1 else 0.03,
        lr_scheduler_type="cosine",
        optim="adamw_torch",
        bf16=bf16,
        fp16=cuda and not bf16,
        use_cpu=not cuda,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,
        logging_steps=1 if args.max_steps > 0 and args.max_steps < 10 else 10,
        report_to=[],
        push_to_hub=False,
        seed=args.seed,
        data_seed=args.seed,
        dataloader_num_workers=0,
        dataloader_pin_memory=cuda,
        label_names=["labels"],
        prediction_loss_only=True,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_examples,
        eval_dataset=validation_examples,
        data_collator=CompletionCollator(tokenizer),
        processing_class=tokenizer,
    )
    try:
        baseline_metrics = trainer.evaluate(metric_key_prefix="baseline")
        result = trainer.train()
        trained_metrics = trainer.evaluate(metric_key_prefix="trained")
        trainer.save_model(str(args.output_dir))
        tokenizer.save_pretrained(str(args.output_dir))
        trainer.save_state()
        write_json(args.output_dir / "metrics.json", {
            "baseline": baseline_metrics, "trained": trained_metrics, "training": result.metrics,
            "note": manifest["evaluation_note"],
        })
    except BaseException:
        manifest["status"] = "failed_or_interrupted"
        write_json(manifest_path, manifest)
        raise
    manifest["status"] = "complete"
    write_json(manifest_path, manifest)
    print(f"Saved LoRA adapter, tokenizer, metrics, and provenance to {args.output_dir}")
    return args.output_dir


def main() -> int:
    args = build_parser().parse_args()
    try:
        train(args)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
