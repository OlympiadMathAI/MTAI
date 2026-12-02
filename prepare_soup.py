"""Prepare complete chat examples and a pinned local-model config for Soup.

Run from the repository root. The original validation split is never included in
Soup training; Soup's internal validation is carved out of training rows only.
After training, --finalize-adapter makes its base-model reference portable.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

from prepare_data import file_sha256, require_empty_output
from solver_prompt import format_messages
from train import DEFAULT_MODEL, read_training_splits

SOUP_VERSION = "0.78.0"


def convert_rows(rows: list[dict], tokenizer: Any, max_length: int) -> tuple[list[dict], list[dict], int]:
    """Filter whole examples; never manufacture a truncated target proof."""
    chats, retained, dropped = [], [], 0
    for row in rows:
        messages = format_messages(row["problem"], row["solution"])
        tokens = tokenizer.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=False,
            return_dict=False,
        )
        if not tokens:
            raise ValueError("Tokenizer produced an empty conversation")
        if len(tokens) > max_length:
            dropped += 1
            continue
        chats.append({"messages": messages})
        retained.append(row)
    return chats, retained, dropped


def soup_config(base_path: Path, data_dir: Path, model_output: Path, *, max_length: int, quantization: str) -> dict:
    return {
        "base": str(base_path.resolve()),
        "task": "sft",
        "backend": "transformers",
        "data": {
            "train": str((data_dir / "train.jsonl").resolve()),
            "format": "chatml",
            "max_length": max_length,
            "train_on_responses_only": True,
            "val_split": 0.1,
        },
        "training": {
            "epochs": 1, "lr": 0.0001, "batch_size": 1,
            "gradient_accumulation_steps": 8,
            "gradient_checkpointing": True,
            "optimizer": "adamw_torch", "seed": 42,
            "lora": {
                "r": 16, "alpha": 32, "dropout": 0.05,
                "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj"],
            },
            "quantization": quantization,
        },
        "output": str(model_output.resolve()),
    }


def load_pinned_model(model_id: str, revision: str, cache_dir: Path) -> tuple[Any, dict]:
    from huggingface_hub import HfApi, snapshot_download
    from transformers import AutoConfig, AutoTokenizer

    info = HfApi(token=False).model_info(model_id, revision=revision)
    if not info.sha or not re.fullmatch(r"[0-9a-f]{40}", info.sha):
        raise RuntimeError("Hugging Face did not return an immutable model commit")
    print(f"Caching {info.id}@{info.sha}, including model weights, for Soup training...")
    snapshot = Path(snapshot_download(
        repo_id=info.id, revision=info.sha, token=False,
        cache_dir=str(cache_dir),
        allow_patterns=["*.json", "*.safetensors", "*.model", "*.txt", "LICENSE", "README.md"],
    )).resolve()
    if not any(snapshot.glob("*.safetensors")):
        raise ValueError("The model snapshot has no safetensors weights")
    tokenizer = AutoTokenizer.from_pretrained(str(snapshot), local_files_only=True, trust_remote_code=False)
    config = AutoConfig.from_pretrained(str(snapshot), local_files_only=True, trust_remote_code=False)
    if not tokenizer.chat_template:
        raise ValueError("The selected model has no chat template")
    context_length = getattr(config, "max_position_embeddings", None)
    if not isinstance(context_length, int) or context_length < 64:
        raise ValueError("Cannot establish the model's actual context length")
    return tokenizer, {
        "model": info.id, "model_revision": info.sha,
        "requested_revision": revision, "local_snapshot": str(snapshot),
        "context_length": context_length,
        "chat_template_sha256": hashlib.sha256(tokenizer.chat_template.encode("utf-8")).hexdigest(),
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def require_distinct_empty_outputs(output_dir: Path, model_output: Path) -> None:
    prepared, model = output_dir.resolve(), model_output.resolve()
    if prepared == model or prepared in model.parents or model in prepared.parents:
        raise ValueError("--output-dir and --model-output must be separate, non-overlapping directories")
    require_empty_output(output_dir)
    require_empty_output(model_output)


def run(args: argparse.Namespace) -> dict:
    if not 64 <= args.max_length <= 4096:
        raise ValueError("--max-length must be between 64 and 4096")
    require_distinct_empty_outputs(args.output_dir, args.model_output)

    import yaml

    train_rows, validation_rows = read_training_splits(args.data_dir)
    tokenizer, base = load_pinned_model(args.model, args.revision, args.cache_dir)
    if args.max_length > base["context_length"]:
        raise ValueError("--max-length exceeds the model's actual context limit")
    train_chats, _, train_dropped = convert_rows(train_rows, tokenizer, args.max_length)
    val_chats, val_retained, val_dropped = convert_rows(validation_rows, tokenizer, args.max_length)
    if len(train_chats) < 2 or not val_chats:
        raise ValueError("Need at least two complete training examples and one held-out example after length filtering")
    config = soup_config(
        Path(base["local_snapshot"]), args.output_dir, args.model_output,
        max_length=args.max_length, quantization=args.quantization,
    )
    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "trainer": {"package": "soup-cli", "version": SOUP_VERSION, "backend": "transformers", "task": "sft"},
        "base": base,
        "source_files": {
            name: {"path": str((args.data_dir / name).resolve()), "sha256": file_sha256(args.data_dir / name)}
            for name in ("train.jsonl", "validation.jsonl")
        },
        "counts": {
            "training": len(train_chats), "heldout": len(val_chats),
            "training_dropped_overlength": train_dropped,
            "heldout_dropped_overlength": val_dropped,
        },
        "max_length": args.max_length,
        "training_output": str(args.model_output.resolve()),
        "validation_policy": "Soup internally splits 10% of train.jsonl; validation.jsonl remains held out and is never passed to training.",
        "length_policy": "Full chat-template tokenization, including system prompt and solution markers; drop overlength rows, never truncate.",
        "limitations": ["Validation loss does not establish mathematical correctness.", "Source split deduplication does not exclude paraphrases or pretraining contamination."],
    }
    source_manifest = args.data_dir / "manifest.json"
    if source_manifest.exists():
        manifest["source_preparation"] = json.loads(source_manifest.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.output_dir / "train.jsonl", train_chats)
    write_jsonl(args.output_dir / "validation_chat.jsonl", val_chats)
    write_jsonl(args.output_dir / "validation.jsonl", val_retained)
    (args.output_dir / "soup.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    manifest["generated_files"] = {
        name: file_sha256(args.output_dir / name)
        for name in ("train.jsonl", "validation_chat.jsonl", "validation.jsonl", "soup.yaml")
    }
    (args.output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(train_chats)} training and {len(val_chats)} held-out examples.")
    print(f"Train with: soup train --config {args.output_dir / 'soup.yaml'} --yes")
    return manifest


def finalize_adapter(adapter_dir: Path, prepared_dir: Path) -> dict:
    """Replace a verified local snapshot reference with its immutable Hub identity."""
    preparation = json.loads((prepared_dir / "manifest.json").read_text(encoding="utf-8"))
    base = preparation["base"]
    if adapter_dir.resolve() != Path(preparation["training_output"]).resolve():
        raise ValueError("Adapter directory does not match the prepared training output")
    if not re.fullmatch(r"[0-9a-f]{40}", base["model_revision"]):
        raise ValueError("Preparation metadata has no immutable model revision")
    config_path = adapter_dir / "adapter_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if not (adapter_dir / "adapter_model.safetensors").is_file():
        raise ValueError("No trained safetensors adapter found")
    recorded = config.get("base_model_name_or_path", "")
    already_portable = recorded == base["model"] and config.get("revision") == base["model_revision"]
    if not already_portable and Path(recorded).resolve() != Path(base["local_snapshot"]).resolve():
        raise ValueError("Adapter's base model does not match the prepared model snapshot")
    if not already_portable and config.get("revision") not in (None, base["model_revision"]):
        raise ValueError("Adapter revision conflicts with preparation metadata")
    if preparation.get("trainer", {}).get("version") != SOUP_VERSION:
        raise ValueError("Unexpected Soup preparation version")
    for name, expected_hash in preparation["generated_files"].items():
        if file_sha256(prepared_dir / name) != expected_hash:
            raise ValueError(f"Prepared {name} changed after its manifest was written")
    manifest = {
        "model": base["model"], "model_revision": base["model_revision"],
        "trainer": preparation["trainer"],
        "preparation_manifest_sha256": file_sha256(prepared_dir / "manifest.json"),
        "preparation": preparation,
        "note": "Portable base reference only; adapter weights were not changed. This does not verify proof quality.",
    }
    output_manifest = adapter_dir / "training_manifest.json"
    if output_manifest.exists():
        existing = json.loads(output_manifest.read_text(encoding="utf-8"))
        if existing != manifest:
            raise ValueError("A different training_manifest.json already exists; refusing to overwrite it")
    config["base_model_name_or_path"] = base["model"]
    config["revision"] = base["model_revision"]
    temporary = adapter_dir / "adapter_config.portable.tmp"
    temporary.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    temporary.replace(config_path)
    output_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Made {adapter_dir} portable: {base['model']}@{base['model_revision']}")
    return manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/math"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/soup"))
    parser.add_argument("--model-output", type=Path, default=Path("outputs/math-soup"))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--revision", default="main", help="Resolved to an immutable SHA before any files are downloaded")
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/huggingface/hub"))
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--quantization", choices=("4bit", "none"), default="4bit")
    parser.add_argument("--finalize-adapter", type=Path, help="Make a trained adapter portable using --output-dir's preparation manifest; does not download")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.finalize_adapter:
            finalize_adapter(args.finalize_adapter, args.output_dir)
        else:
            run(args)
    except (ImportError, OSError, RuntimeError, ValueError, KeyError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
