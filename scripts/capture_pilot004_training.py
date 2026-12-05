"""Audit the actual Soup trainer and retain three controlled pilot checkpoints.

This observer never substitutes another optimizer or training dataset. It checks
the effective collator, parameter initialization, schedule and finite gradients,
then asks Trainer to save the prespecified checkpoint steps.
"""
from __future__ import annotations

from datetime import datetime, timezone
import functools
import hashlib
import json
import math
import os
from pathlib import Path


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def object_hash(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checkpoint_steps(count: int) -> list[int]:
    if isinstance(count, bool) or not isinstance(count, int) or count != 315:
        raise ValueError("Pilot 004 requires exactly 315 optimizer examples")
    steps = math.ceil(count / 8)
    return sorted({math.ceil(steps / 3), math.ceil(2 * steps / 3), steps})


def parameter_hash(model, *, require_fresh: bool = False) -> str:
    digest = hashlib.sha256()
    count = 0
    for name, value in sorted(model.named_parameters()):
        if value.requires_grad:
            if "lora_" not in name:
                raise ValueError("Pilot may train only LoRA parameters")
            import torch
            if not torch.isfinite(value).all().item():
                raise ValueError("Nonfinite trainable parameter")
            if require_fresh and "lora_B" in name and torch.count_nonzero(value).item():
                raise ValueError("Pilot 004 must start from a fresh zero-B adapter, not an earlier run")
            digest.update(name.encode())
            digest.update(str(tuple(value.shape)).encode())
            digest.update(value.detach().float().cpu().contiguous().numpy().tobytes())
            count += value.numel()
    if count != 4358144:
        raise ValueError(f"Unexpected trainable parameter count: {count}")
    return digest.hexdigest()


def audit_labels(ids: list[int], labels: list[int], prefix: list[int], eos_id: int,
                 response_prefix: list[int] | None = None) -> dict:
    """Validate a collated one-row batch against the actual original chat."""
    if len(ids) != len(labels) or ids[:len(prefix)] != prefix:
        raise ValueError("Tokenized chat/prompt alignment changed")
    if any(value != -100 for value in labels[:len(prefix)]):
        raise ValueError("System/user prompt tokens contribute to training loss")
    positions = [i for i, value in enumerate(labels) if value != -100]
    if len(positions) < 8 or any(labels[i] != ids[i] for i in positions):
        raise ValueError("Missing or invalid assistant completion labels")
    endings = [i for i in range(len(prefix), len(ids)) if ids[i] == eos_id]
    if not endings or labels[endings[-1]] != eos_id:
        raise ValueError("Assistant EOS token is absent from the effective loss")
    if response_prefix is not None:
        if ids[:len(response_prefix)] != response_prefix or len(response_prefix) > endings[-1]:
            raise ValueError("Assistant response prefix changed")
        if labels[len(response_prefix):endings[-1] + 1] != ids[len(response_prefix):endings[-1] + 1]:
            raise ValueError("Assistant solution content is partially masked")
    return {"tokens": len(ids), "supervised_tokens": len(positions), "assistant_eos_index": endings[-1]}


def inspect_contract(trainer, specification: dict) -> dict:
    args = trainer.args
    count = specification["optimizer_train"]
    steps = checkpoint_steps(count)
    if specification.get("external_train") != 350 or specification.get("internal_validation") != 35:
        raise ValueError("Pilot 004 requires its frozen 315/35 Soup split")
    if specification.get("learning_rate") != 1e-4:
        raise ValueError("Pilot 004 uses only the prespecified 0.0001 learning rate")
    if specification["checkpoint_steps"] != steps:
        raise ValueError("Checkpoint schedule differs from prespecified thirds")
    if len(trainer.train_dataset) != count or len(trainer.eval_dataset) != specification["internal_validation"]:
        raise ValueError("Soup's actual training/validation split differs")
    if (int(args.per_device_train_batch_size), int(args.gradient_accumulation_steps), int(args.world_size)) != (1, 8, 1):
        raise ValueError("Pilot requires batch 1, accumulation 8, one GPU worker")
    if (float(args.num_train_epochs) != 1.0 or int(args.max_steps) > 0
            or args.dataloader_drop_last or int(args.seed) != 42 or int(args.data_seed) != 42):
        raise ValueError("Unexpected epoch, seed, worker or dropped-batch settings")
    if not math.isclose(float(args.learning_rate), specification["learning_rate"], rel_tol=1e-12):
        raise ValueError("Incorrect learning-rate arm")
    if not args.fp16 or args.bf16 or args.load_best_model_at_end:
        raise ValueError("Expected FP16 training and no automatic best-model replacement")
    if not getattr(trainer.model, "is_loaded_in_4bit", False):
        raise ValueError("Pilot 004 requires the NF4 base representation")
    quantization = getattr(trainer.model.config, "quantization_config", None)
    if hasattr(quantization, "to_dict"):
        quantization = quantization.to_dict()
    if not isinstance(quantization, dict) or (quantization.get("bnb_4bit_quant_type"),
            str(quantization.get("bnb_4bit_compute_dtype")).removeprefix("torch."),
            quantization.get("bnb_4bit_use_double_quant")) != ("nf4", "float16", True):
        raise ValueError("Pilot 004 requires NF4, double quantization and FP16 computation")
    configs = getattr(trainer.model, "peft_config", {})
    if set(configs) != {"default"}:
        raise ValueError("Pilot 004 requires one new default LoRA adapter")
    lora = configs["default"]
    if (lora.r, lora.lora_alpha, lora.lora_dropout, set(lora.target_modules)) != (16, 32, .05, {"q_proj", "k_proj", "v_proj", "o_proj"}):
        raise ValueError("Pilot 004 LoRA configuration differs")
    tokenizer = trainer.processing_class
    if not tokenizer.chat_template or tokenizer.eos_token_id is None:
        raise ValueError("Missing tokenizer template or EOS")
    rows = [json.loads(line) for line in Path(specification["prepared_chats"]).read_text(encoding="utf-8").splitlines()]
    if len(rows) != count + specification["internal_validation"]:
        raise ValueError("Prepared chat count changed")
    details = []
    dataset_hash = hashlib.sha256()
    for split_name, dataset, originals in (
        ("train", trainer.train_dataset, rows[:count]),
        ("internal_validation", trainer.eval_dataset, rows[count:]),
    ):
        for index, original in enumerate(originals):
            messages = original["messages"]
            if len(messages) != 3 or [m["role"] for m in messages] != ["system", "user", "assistant"]:
                raise ValueError("Pilot expects one complete system/user/assistant chat")
            full = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=False, return_dict=False)
            prefix = tokenizer.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=False, return_dict=False)
            response_prefix = tokenizer.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=True, return_dict=False)
            if len(full) > 2048:
                raise ValueError("Overlength target would be truncated")
            feature = dataset[index]
            batch = trainer.data_collator([feature])
            ids = batch["input_ids"][0].tolist()
            labels = batch["labels"][0].tolist()
            # A single example may still be padded to a multiple by TRL.
            if ids[:len(full)] != full or any(v != -100 for v in labels[len(full):]):
                raise ValueError("Actual collator changed target tokens or padding loss")
            if "attention_mask" in batch:
                attention = batch["attention_mask"][0].tolist()
                if attention[:len(full)] != [1] * len(full) or any(attention[len(full):]):
                    raise ValueError("Collator attention/padding mask differs")
            info = audit_labels(ids[:len(full)], labels[:len(full)], prefix, tokenizer.eos_token_id, response_prefix)
            dataset_hash.update(object_hash({"split": split_name, "index": index, "ids": ids, "labels": labels}).encode())
            details.append({"split": split_name, "index": index, **info})
    initial_hash = parameter_hash(trainer.model, require_fresh=True)
    return {**specification, "training_rows": count, "validation_rows": specification["internal_validation"],
            "expected_optimizer_steps": steps[-1], "initial_trainable_sha256": initial_hash,
            "quantization": quantization, "initialization": "fresh_original_base_zero_lora_B",
            "effective_dataset_sha256": dataset_hash.hexdigest(), "collator_audit": details,
            "assistant_header_note": "Soup may include the assistant role header; all system/user tokens are masked.",
            "checkpoint_note": "Checkpoint adapters and Trainer state retained; optimizer state is omitted for this short non-resumable pilot."}


def install_observer(trainer_class, callback_base, specification: dict) -> None:
    original = trainer_class.train
    if getattr(original, "_mtai_pilot_observer", False):
        raise RuntimeError("Pilot observer already installed")

    @functools.wraps(original)
    def observed(self, *args, **kwargs):
        if kwargs.get("resume_from_checkpoint") not in (None, False) or (args and args[0] not in (None, False)):
            raise ValueError("Pilot 004 does not resume earlier checkpoints")
        contract = inspect_contract(self, specification)
        directory = Path(self.args.output_dir)
        write_json(directory / "training-contract.json", contract)
        # DefaultFlowCallback handles normal logging/evaluation. This callback
        # alone requests saves at the frozen thirds, retaining all three.
        self.args.save_steps = contract["expected_optimizer_steps"] + 1
        self.args.save_total_limit = 3
        self.args.save_only_model = True
        class Observer(callback_base):
            def on_step_end(inner, args, state, control, **kwargs):
                if int(state.global_step) in contract["checkpoint_steps"]:
                    control.should_save = True
                return control

            def on_pre_optimizer_step(inner, args, state, control, model=None, **kwargs):
                import torch
                found = False
                for name, value in model.named_parameters():
                    if value.requires_grad and value.grad is not None:
                        found = True
                        if not torch.isfinite(value.grad).all().item():
                            raise ValueError("Nonfinite gradient: " + name)
                if not found:
                    raise ValueError("Optimizer step has no trainable gradients")
                return control

            def on_log(inner, args, state, control, logs=None, **kwargs):
                for name, value in (logs or {}).items():
                    if isinstance(value, (int, float)) and not math.isfinite(value):
                        raise ValueError("Nonfinite training metric: " + name)
                return control
        callback = Observer()
        self.add_callback(callback)
        record = {"status": "started", **contract}
        write_json(directory / "training-observer.json", record)
        try:
            result = original(self, *args, **kwargs)
            if self.state.global_step != contract["expected_optimizer_steps"] or not math.isclose(self.state.epoch, 1.0, abs_tol=1e-6):
                raise ValueError("Pilot did not complete its prespecified epoch")
            self.save_state()
            for step in contract["checkpoint_steps"]:
                if not (directory / f"checkpoint-{step}" / "adapter_model.safetensors").is_file():
                    raise ValueError("Missing prespecified checkpoint")
            record.update(status="optimizer_completed", global_step=self.state.global_step, epoch=self.state.epoch,
                          final_trainable_sha256=parameter_hash(self.model), metrics=dict(result.metrics),
                          completed_at_utc=datetime.now(timezone.utc).isoformat())
            if record["final_trainable_sha256"] == record["initial_trainable_sha256"]:
                raise ValueError("No trainable weights changed")
            write_json(directory / "training-observer.json", record)
            return result
        except BaseException as error:
            record.update(status="failed", error_type=type(error).__name__, message=str(error))
            write_json(directory / "training-observer.json", record)
            raise
        finally:
            self.remove_callback(callback)
    observed._mtai_pilot_observer = True
    trainer_class.train = observed


def main() -> None:
    specification = json.loads(Path(os.environ["MTAI_PILOT004_CONTRACT"]).read_text(encoding="utf-8"))
    from transformers import Trainer, TrainerCallback, set_seed
    set_seed(42)
    install_observer(Trainer, TrainerCallback, specification)
    from soup_cli.cli import run
    run()


if __name__ == "__main__":
    main()
