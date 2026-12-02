"""Merge a trained adapter into a portable local model, with no Gemini dependency."""

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", type=Path, default=Path("outputs/math-lora"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/math-model"))
    parser.add_argument("--offline", action="store_true", help="Require cached/local base weights")
    args = parser.parse_args()
    try:
        if args.output_dir.exists() and (not args.output_dir.is_dir() or any(args.output_dir.iterdir())):
            raise ValueError("Output directory must be absent or empty.")
        if not (args.adapter / "adapter_config.json").is_file():
            raise ValueError("No trained adapter found; finish training first.")
        import torch
        from peft import PeftConfig, PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        config = PeftConfig.from_pretrained(str(args.adapter), local_files_only=True)
        manifest_file = args.adapter / "training_manifest.json"
        manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.exists() else {}
        revision = manifest.get("model_revision") or config.revision
        model = AutoModelForCausalLM.from_pretrained(
            config.base_model_name_or_path, revision=revision, dtype=torch.float32,
            trust_remote_code=False, local_files_only=args.offline,
        )
        model = PeftModel.from_pretrained(model, str(args.adapter), local_files_only=True)
        model = model.merge_and_unload(safe_merge=True)
        tokenizer_path = str(args.adapter) if (args.adapter / "tokenizer_config.json").is_file() else config.base_model_name_or_path
        tokenizer = AutoTokenizer.from_pretrained(
            tokenizer_path, revision=revision if tokenizer_path == config.base_model_name_or_path else None,
            trust_remote_code=False, local_files_only=args.offline,
        )
        model.config.use_cache = True
        model.save_pretrained(args.output_dir, safe_serialization=True)
        tokenizer.save_pretrained(args.output_dir)
        (args.output_dir / "export_manifest.json").write_text(json.dumps({
            "base_model": config.base_model_name_or_path,
            "base_revision": revision,
            "adapter": str(args.adapter.resolve()),
            "training": manifest,
        }, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Saved standalone weights to {args.output_dir}. Keep applicable model/data licenses.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
