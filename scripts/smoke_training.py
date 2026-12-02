"""Exercise training, adapter reload, inference, and merged export without a network.

Uses a randomly initialized tiny Qwen2 model. This verifies the code path, not
mathematical capability. The normal training dependencies must be installed.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", type=Path, help="An absent or empty directory for smoke artifacts")
    args = parser.parse_args()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_DATASETS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["CUDA_VISIBLE_DEVICES"] = ""

    import torch
    from peft import PeftModel
    from safetensors.torch import load_file
    from tokenizers import Tokenizer
    from tokenizers.models import WordLevel
    from tokenizers.pre_tokenizers import WhitespaceSplit
    from tokenizers.trainers import WordLevelTrainer
    from transformers import AutoModelForCausalLM, AutoTokenizer, PreTrainedTokenizerFast, Qwen2Config, Qwen2ForCausalLM

    from solver_prompt import format_messages
    from train import build_parser as training_parser, train

    torch.set_num_threads(2)
    torch.manual_seed(42)
    if args.work_dir:
        work_dir = args.work_dir.resolve()
        if work_dir.exists() and (not work_dir.is_dir() or any(work_dir.iterdir())):
            parser.error("--work-dir must be absent or empty")
        work_dir.mkdir(parents=True, exist_ok=True)
    else:
        outputs = ROOT / "outputs"
        outputs.mkdir(exist_ok=True)
        work_dir = Path(tempfile.mkdtemp(prefix="smoke-training-", dir=outputs))
    base_dir = work_dir / "tiny-base"
    data_dir = work_dir / "data"
    adapter_dir = work_dir / "adapter"
    merged_dir = work_dir / "merged"
    data_dir.mkdir()
    rows = [
        {"problem": f"What is {value} + {value}?", "solution": f"Adding {value} to itself gives {2 * value}."}
        for value in range(1, 7)
    ]
    for name, examples in (("train.jsonl", rows[:4]), ("validation.jsonl", rows[4:])):
        (data_dir / name).write_text("".join(json.dumps(row) + "\n" for row in examples), encoding="utf-8")

    special_tokens = ["[PAD]", "[UNK]", "[EOS]", "[SYSTEM]", "[USER]", "[ASSISTANT]"]
    tokenizer_core = Tokenizer(WordLevel(unk_token="[UNK]"))
    tokenizer_core.pre_tokenizer = WhitespaceSplit()
    corpus = [
        message["content"]
        for row in rows
        for message in format_messages(row["problem"], row["solution"])
    ]
    tokenizer_core.train_from_iterator(corpus, WordLevelTrainer(special_tokens=special_tokens))
    chat_template = (
        "{% for message in messages %}"
        "{{ '[' + message['role'] | upper + '] ' + message['content'] + ' [EOS] ' }}"
        "{% endfor %}"
        "{% if add_generation_prompt %}{{ '[ASSISTANT] ' }}{% endif %}"
    )
    tokenizer = PreTrainedTokenizerFast(
        tokenizer_object=tokenizer_core,
        pad_token="[PAD]", unk_token="[UNK]", eos_token="[EOS]",
        chat_template=chat_template,
        model_input_names=["input_ids", "attention_mask"],
    )
    config = Qwen2Config(
        vocab_size=len(tokenizer), hidden_size=32, intermediate_size=64,
        num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2,
        max_position_embeddings=512,
        pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id,
        tie_word_embeddings=True,
    )
    Qwen2ForCausalLM(config).save_pretrained(base_dir, safe_serialization=True)
    tokenizer.save_pretrained(base_dir)
    training_args = training_parser().parse_args([
        "--model", str(base_dir), "--data-dir", str(data_dir),
        "--output-dir", str(adapter_dir), "--allow-cpu", "--max-steps", "1",
        "--gradient-accumulation-steps", "1", "--max-length", "256", "--lora-rank", "4",
    ])
    train(training_args)
    weights = load_file(str(adapter_dir / "adapter_model.safetensors"))
    updated = [tensor for name, tensor in weights.items() if "lora_B" in name]
    if not updated or not any(torch.count_nonzero(tensor).item() for tensor in updated):
        raise AssertionError("No LoRA B weights changed from their zero initialization")
    metrics = json.loads((adapter_dir / "metrics.json").read_text(encoding="utf-8"))
    for group, field in (("baseline", "baseline_loss"), ("trained", "trained_loss")):
        if not math.isfinite(metrics[group][field]):
            raise AssertionError(f"Nonfinite {field}")
    manifest = json.loads((adapter_dir / "training_manifest.json").read_text(encoding="utf-8"))
    if manifest["status"] != "complete":
        raise AssertionError("Training did not finish")

    base = AutoModelForCausalLM.from_pretrained(base_dir, local_files_only=True)
    adapted = PeftModel.from_pretrained(base, adapter_dir, local_files_only=True).eval()
    saved_tokenizer = AutoTokenizer.from_pretrained(adapter_dir, local_files_only=True)
    inputs = saved_tokenizer.apply_chat_template(
        format_messages(rows[-1]["problem"]), tokenize=True, add_generation_prompt=True,
        return_tensors="pt", return_dict=True,
    )
    with torch.inference_mode():
        adapter_logits = adapted(**inputs).logits
        generated = adapted.generate(**inputs, max_new_tokens=1, do_sample=False)
    if generated.shape[1] != inputs["input_ids"].shape[1] + 1:
        raise AssertionError("Reloaded adapter did not generate a token")
    merged = adapted.merge_and_unload(safe_merge=True).eval()
    merged.config.use_cache = True
    merged.save_pretrained(merged_dir, safe_serialization=True)
    saved_tokenizer.save_pretrained(merged_dir)
    standalone = AutoModelForCausalLM.from_pretrained(merged_dir, local_files_only=True).eval()
    with torch.inference_mode():
        merged_logits = standalone(**inputs).logits
    torch.testing.assert_close(merged_logits, adapter_logits, rtol=1e-4, atol=1e-5)
    result = {
        "status": "passed",
        "network": "disabled",
        "optimizer_steps": 1,
        "adapter_weights_updated": True,
        "adapter_reload_and_generation": True,
        "merged_model_matches_adapter": True,
        "baseline_loss": metrics["baseline"]["baseline_loss"],
        "trained_loss": metrics["trained"]["trained_loss"],
        "note": "Random tiny model smoke test; this is not a trained math solver or a quality benchmark.",
    }
    (work_dir / "smoke_result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: offline training/reload/merge smoke; artifacts retained at {work_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
