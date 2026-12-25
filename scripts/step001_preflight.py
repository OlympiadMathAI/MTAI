"""Offline CPU check of Soup DPO collation. No forward pass, loss or update."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version

from mtai.proof_data import BASE, REVISION, encode, require, sha
from mtai.step001 import LIMIT, audit_collation, compile_pairs, load_examples, prepare_steps
from scripts.planner_soup import _snapshot
from scripts.proof001_soup import TARGETS, file_hash, initialize, load


def _config(output):
    from soup_cli.config.schema import SoupConfig

    return SoupConfig(
        base=BASE, task="dpo", backend="transformers", output=str(output),
        data=dict(train="pairs.jsonl", format="dpo", max_length=LIMIT, val_split=0.0),
        training=dict(
            epochs=1, batch_size=1, gradient_accumulation_steps=4, gradient_checkpointing=True,
            lr=5e-6, quantization="none", dpo_beta=0.1, optimizer="adamw_torch", weight_decay=0.0,
            max_grad_norm=1.0, scheduler="cosine", warmup_ratio=0.0, seed=42, data_seed=42,
            logging_steps=1, save_steps=1000, packing=False, rewind_log=False,
            lora=dict(r=16, alpha=32, dropout=0.05, target_modules=TARGETS),
        ),
    )


def _reference(trainer, model):
    """Check the reference context without running either policy."""
    import torch
    from peft.tuners.lora import LoraLayer
    from trl.trainer.dpo_trainer import use_adapter

    require(trainer.ref_model is None and trainer.model is model
            and trainer.accelerator.unwrap_model(model) is model
            and not trainer.precompute_ref_logps and not trainer.args.sync_ref_model,
            "Unexpected reference setup")
    # TRL 0.29.1 clones even a fresh injected PEFT adapter. Check its identity
    # before discarding this in-memory clone so TRL selects the frozen base.
    require(set(model.peft_config) == {"default", "ref"} and model.active_adapter == "default",
            "Unexpected adapter inventory")
    copied = [(p, model.get_parameter(k.replace(".ref.", ".default.")))
              for k, p in model.named_parameters() if ".ref." in k]
    require(len(copied) == 224 and all(torch.equal(p, q) for p, q in copied), "Bad reference copy")
    model.delete_adapter("ref")
    layers = [m for m in model.modules() if isinstance(m, LoraLayer)]
    require(set(model.peft_config) == {"default"} and len(layers) == 112
            and not any(".ref." in k for k, _ in model.named_parameters()), "Reference cleanup failed")
    with use_adapter(model, adapter_name=None):
        require(all(m.disable_adapters for m in layers), "Reference did not disable LoRA")
    require(all(not m.disable_adapters and m.active_adapters == ["default"] for m in layers),
            "Policy did not restore LoRA")


def _base_hash(parameters):
    digest = sha256()
    for p in parameters:
        require(p.device.type == "cpu" and not p.requires_grad, "Base must be frozen on CPU")
        digest.update(memoryview(p.detach().contiguous().numpy()).cast("B"))
    return digest.hexdigest()


def _check_batches(trainer, tok):
    # A shuffled stream is fine. Each prompt must still own the right two tails.
    features = list(trainer.train_dataset)
    indexed = {tuple(item["prompt_ids"]): item for item in features}
    require(len(indexed) == len(features), "Aliased DPO prompts")
    seen = Counter()
    for batch in trainer.get_train_dataloader():
        require(all(batch[k].device.type == "cpu"
                    for k in ("input_ids", "completion_mask", "attention_mask")), "Expected CPU")
        position = batch["completion_mask"][0].tolist().index(1)
        key = tuple(batch["input_ids"][0, :position].tolist())
        require(key in indexed, "Unknown or truncated prompt")
        audit_collation([indexed[key]], batch, tok.pad_token_id)
        seen[key] += 1
    require(seen == Counter(indexed.keys()), "Omitted or repeated preference pair")
    return len(seen)


def preflight(base, examples, output):
    """Return a reproducible setup receipt for the public teaching fixtures."""
    import torch
    from soup_cli.trainer.dpo import DPOTrainerWrapper

    versions = {k: version(k) for k in ("soup-cli", "trl", "datasets", "transformers",
                                        "peft", "accelerate", "torch")}
    require(versions["soup-cli"] == "0.78.0" and versions["trl"] == "0.29.1", "Runtime drift")
    require(not torch.cuda.is_available(), "CPU preflight only")
    groups = load_examples(examples)
    core, tok = load(base, hosted=False)

    def forbidden(*args):
        raise RuntimeError("No model forward pass is permitted")

    guard = core.register_forward_pre_hook(forbidden)
    try:
        core.config.use_cache = False
        base_parameters = list(core.parameters())
        model, initial = initialize(core)
        baseline = _base_hash(base_parameters)
        pairs = compile_pairs(groups, tok)

        class StepDPO(DPOTrainerWrapper):
            def _setup_transformers(self, cfg, tcfg):
                self.model, self.tokenizer = model, tok

        engine = StepDPO(_config(output), device="cpu", report_to="none")
        engine.setup({"train": pairs})
        trainer = engine.trainer
        args = trainer.args
        require(args.device.type == "cpu" and args.world_size == 1 and args.num_train_epochs == 1
                and args.per_device_train_batch_size == 1 and args.gradient_accumulation_steps == 4
                and args.learning_rate == 5e-6 and args.gradient_checkpointing and args.max_length == LIMIT
                and trainer.beta == 0.1 and trainer.loss_types == ["sigmoid"]
                and not args.push_to_hub and not args.report_to and trainer.eval_dataset is None,
                "Unexpected trainer configuration")
        _reference(trainer, model)
        stats = prepare_steps(trainer, tok, pairs)
        batches = _check_batches(trainer, tok)
        require(trainer.optimizer is None and trainer.state.global_step == 0
                and all(p.grad is None for p in model.parameters()), "Unexpected optimization")
        require(_base_hash(base_parameters) == baseline and _snapshot(model)[1] == initial["digest"],
                "Parameters changed")
        return dict(versions=versions, base=BASE, revision=REVISION, examples=file_hash(examples),
                    groups=len(groups), pairs_sha256=sha(encode(pairs)), batches=batches, stats=stats,
                    reference="adapter-disabled", base_parameters_sha256=baseline, initial=initial,
                    device="cpu", forward_passes=0, updates=0)
    finally:
        guard.remove()
