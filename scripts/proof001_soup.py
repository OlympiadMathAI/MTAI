"""Proof 001. Local preflight is setup only. Only hosted execution can train."""
import hashlib
from importlib.metadata import version
import json
import math
import os
from pathlib import Path

from mtai.proof_data import BASE, REVISION, candidate, encode, messages, require, sha
from mtai.proof_trial import thirds, once
from scripts import factor_soup as fs


PINS = {
    "model.safetensors": "08faf1e950173bb44c11d26df28c55da7237dc55c77dbc1cbae4a5d7584540d9",
    "config.json": "a48e6ab280ad87a25f06da604d486aa819b9c1bc467dae7c25fe5d05c57f5511",
    "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
    "tokenizer_config.json": "d743761ff02297cc5cdf38a612b0f78d5cdf5ceb3f251ab1d25ad353d24b1887",
    "generation_config.json": "6cdbb935125f725b568855b396e182b00c9c736fdfab1ef3970087f4ee5cac3f",
}
ACCUMULATION = 4
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj"]


def file_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def check_gpu():
    import torch
    require(Path("/kaggle/working").is_dir() and os.environ.get("CUDA_VISIBLE_DEVICES") == "0"
            and torch.cuda.device_count() == 1 and torch.cuda.get_device_name(0) == "Tesla T4"
            and torch.cuda.current_device() == 0, "Requires one visible Kaggle T4 on device 0")


def load(directory, hosted):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

    if hosted:
        check_gpu()
    require(all(file_hash(directory / k) == h for k, h in PINS.items()), "Base drift")
    set_seed(42)
    kwargs = dict(local_files_only=True, trust_remote_code=False)
    tok = AutoTokenizer.from_pretrained(directory, **kwargs)
    require((tok.pad_token_id, tok.eos_token_id) == (151643, 151645), "Tokenizer drift")
    model = AutoModelForCausalLM.from_pretrained(directory, dtype=torch.float16,
                                                device_map={"": 0 if hosted else "cpu"}, **kwargs)
    require(not getattr(model, "peft_config", None) and model.config.max_position_embeddings == 4096
            and model.get_input_embeddings().weight.dtype == torch.float16, "Unexpected base")
    return model, tok


def initialize(model):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import set_seed

    set_seed(42)
    config = LoraConfig(r=16, lora_alpha=32, lora_dropout=.05, task_type="CAUSAL_LM", bias="none",
                        init_lora_weights=True, target_modules=TARGETS, inference_mode=False)
    model = get_peft_model(model, config, autocast_adapter_dtype=True)
    model.peft_config["default"].base_model_name_or_path = BASE
    model.peft_config["default"].revision = REVISION
    groups = {"A": set(), "B": set()}
    for name, parameter in model.named_parameters():
        if parameter.requires_grad:
            prefix, tail = name.split(".lora_")
            require(prefix.split(".")[-1] in TARGETS and tail in ("A.default.weight", "B.default.weight"),
                    "Unexpected trainable parameter")
            parameter.data = parameter.data.float()
            require((torch.count_nonzero(parameter).item() == 0) == (tail[0] == "B"), "Not fresh")
            groups[tail[0]].add(prefix)
    hashes, digest, count = fs._snapshot(model)
    require(len(hashes) == 224 and count == 4358144 and len(groups["B"]) == 112
            and groups["A"] == groups["B"], "Adapter coverage changed")
    return model, dict(tensors=len(hashes), params=count, zero_B=len(groups["B"]), digest=digest)


def setup(directory, proofs, work, hosted):
    from transformers.trainer_utils import SaveStrategy

    require(version("soup-cli") == "0.78.0" and version("trl") == "0.29.1", "Soup or TRL drift")
    fs.EPOCHS, fs.BATCH, fs.ACCUMULATION = 1, 1, ACCUMULATION
    fs.MAX_LENGTH, fs.LR, fs.INITIAL_SCALE = 2048, 1e-4, 8.
    rows = [json.loads(line) for line in proofs.read_bytes().splitlines()]
    for row in rows:
        candidate(row, row["topic"])
    require([r["level"] for r in rows] == sorted(r["level"] for r in rows), "Curriculum order")
    schedule = thirds(math.ceil(len(rows) / ACCUMULATION))
    chats = [{"messages": messages(r["problem"], r["steps"])} for r in rows]
    model, tok = load(directory, hosted)
    tok.padding_side = "right"
    model.config.use_cache = False
    model, initial = initialize(model)
    engine = fs._wrapper(model, tok, chats, work, device="cuda" if hosted else "cpu")
    trainer = engine.trainer
    if hosted:
        fs._settings(trainer, model, expected_rows=len(rows))
        fs._scale(trainer)
    require(trainer.model is model and trainer.optimizer is None and trainer.eval_dataset is None
            and not trainer.args.push_to_hub and not trainer.args.report_to, "Unexpected trainer")
    trainer.args.save_strategy = SaveStrategy.NO
    trainer.args.train_sampling_strategy = "sequential"
    stats = fs._supervision(trainer, tok, chats)
    require(fs._snapshot(model)[1] == initial["digest"], "Setup modified adapter")
    order = list(trainer._get_train_sampler(trainer.train_dataset))
    require(order == list(range(len(rows))), "Sequential curriculum required")
    contract = dict(proofs=file_hash(proofs), schedule=schedule, initial=initial, supervision=stats,
                    order=sha(encode([r["id"] for r in rows])))
    return engine, contract


def export(model, dest):
    import torch
    from peft import get_peft_model_state_dict
    from safetensors.torch import load_file

    dest.mkdir()
    model.save_pretrained(dest, safe_serialization=True, save_embedding_layers=False)
    live = get_peft_model_state_dict(model, save_embedding_layers=False)
    weights = dest / "adapter_model.safetensors"
    cfg = dest / "adapter_config.json"
    saved = load_file(str(weights))
    require(len(saved) == 224 and saved.keys() == live.keys()
            and all(v.dtype == torch.float32 and torch.isfinite(v).all().item()
                    and torch.equal(v, live[k].detach().cpu()) for k, v in saved.items())
            and any(torch.count_nonzero(v).item() for k, v in saved.items() if "lora_B" in k),
            "Checkpoint contents mismatch")
    config = json.loads(cfg.read_bytes())
    require(config["base_model_name_or_path"] == BASE and config["revision"] == REVISION
            and config["r"] == 16 and config["lora_alpha"] == 32, "Identity changed")
    return {p.name: file_hash(p) for p in (weights, cfg)}


def train(directory, proofs, work, output, plan):
    import torch
    from transformers import TrainerCallback, set_seed

    check_gpu()
    require(plan["phase"] == "train" and plan["proofs"] == file_hash(proofs)
            and plan["registration"] == os.environ["MTAI_PROOF_LOCK"], "Wrong training data or plan")
    engine, contract = setup(directory, proofs, work, True)
    # CPU and CUDA can draw different random A matrices. Both require fresh zero B.
    require(all(contract[k] == plan["preflight"][k] for k in ("proofs", "schedule", "supervision", "order")),
            "Preflight mismatch")
    trainer = engine.trainer
    schedule = contract["schedule"]
    checkpoints, consumed = {}, []
    original = trainer.training_step

    def checked(model, inputs, *args, **kwargs):
        i = len(consumed)
        row = trainer.train_dataset[i]
        ids = inputs["input_ids"].tolist()
        labels = inputs["labels"].tolist()
        n = len(row["input_ids"])
        require(len(ids) == len(labels) == 1 and ids[0][:n] == row["input_ids"]
                and labels[0][:n] == row["labels"] and all(k == -100 for k in labels[0][n:]),
                "Actual batch, labels or curriculum drift")
        consumed.append(i)
        loss = original(model, inputs, *args, **kwargs)
        require(torch.isfinite(loss).all().item(), "Nonfinite loss")
        return loss

    trainer.training_step = checked

    class Audit(TrainerCallback):
        def on_train_begin(self, args, state, control, **kw):
            opt = kw["optimizer"]
            params = [p for g in opt.param_groups for p in g["params"]]
            require(state.max_steps == schedule[-1] and not state.global_step and not opt.state
                    and len(params) == 224 and {id(p) for p in params}
                    == {id(p) for p in trainer.model.parameters() if p.requires_grad}, "Optimizer drift")

        def on_step_end(self, args, state, control, **kw):
            k = state.global_step
            require(len(consumed) == min(k * ACCUMULATION, len(trainer.train_dataset))
                    and kw["lr_scheduler"].last_epoch == k
                    and not trainer.accelerator.optimizer_step_was_skipped, "Skipped step")
            if k in schedule:
                checkpoints[str(k)] = export(trainer.model, output / f"step-{k}")
                print("Proof 001 checkpoint", k, checkpoints[str(k)], flush=True)

    trainer.add_callback(Audit())
    set_seed(42)
    engine.train()
    metrics = fs._metrics(trainer.state, trainer.lr_scheduler.last_epoch, expected_steps=schedule[-1])
    require(list(map(int, checkpoints)) == schedule and len(consumed) == len(trainer.train_dataset)
            and len({h["adapter_model.safetensors"] for h in checkpoints.values()}) == 3, "Incomplete run")
    once(output / "training.json", dict(contract=contract, checkpoints=checkpoints,
                                        metrics=metrics, registration=plan["registration"]))
