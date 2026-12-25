"""Proof 002. Two recorded epoch permutations, eight exports, one fresh adapter."""
import json
import os
from importlib.metadata import version

from mtai.proof_data import candidate, encode, messages, require, sha
from mtai.proof_trial import once
from mtai.proof002_trial import curriculum, audit_order, N, STEPS
from scripts import factor_soup as fs
from scripts.proof001_soup import (ACCUMULATION, PINS, TARGETS, check_gpu, export, file_hash,
                                   initialize, load)


def setup(directory, proofs, work, hosted):
    from torch.utils.data import Sampler
    from transformers.trainer_utils import SaveStrategy

    require(version("soup-cli") == "0.78.0" and version("trl") == "0.29.1", "Runtime drift")
    fs.EPOCHS, fs.BATCH, fs.ACCUMULATION = 2, 1, ACCUMULATION
    fs.MAX_LENGTH, fs.LR, fs.INITIAL_SCALE = 2048, 1e-4, 8.
    rows = [json.loads(line) for line in proofs.read_bytes().splitlines()]
    for row in rows:
        candidate(row, row["topic"])
    orders = curriculum(rows)
    exposure = audit_order(rows, orders)
    chats = [{"messages": messages(r["problem"], r["steps"])} for r in rows]
    model, tok = load(directory, hosted)
    tok.padding_side = "right"
    model.config.use_cache = False
    model, initial = initialize(model)
    engine = fs._wrapper(model, tok, chats, work, device="cuda" if hosted else "cpu")
    trainer = engine.trainer
    if hosted:
        fs._settings(trainer, model, expected_rows=N)
        fs._scale(trainer)
    require(trainer.model is model and trainer.optimizer is None and trainer.eval_dataset is None
            and not trainer.args.push_to_hub and not trainer.args.report_to
            and trainer.args.dataloader_num_workers == 0, "Unexpected trainer")
    trainer.args.save_strategy = SaveStrategy.NO
    stats = fs._supervision(trainer, tok, chats)
    require(stats["supervised_tokens"] >= 400000 and stats["supervised_eos"] == N,
            "Insufficient proof supervision")
    require(fs._snapshot(model)[1] == initial["digest"], "Setup modified adapter")

    class Stratified(Sampler):
        epoch = 0

        def __len__(self):
            return N

        def __iter__(self):
            return iter(orders[self.epoch])

        def set_epoch(self, epoch):
            require(epoch in (0, 1), "Unexpected epoch")
            self.epoch = epoch

    sampler = Stratified()
    trainer._get_train_sampler = lambda *args, **kwargs: sampler
    contract = dict(proofs=file_hash(proofs), schedule=list(STEPS), initial=initial,
                    supervision=stats, order=exposure[-1]["digest"], exposure=exposure)
    return engine, contract, orders, sampler


def check_batch(trainer, inputs, index):
    row = trainer.train_dataset[index]
    fs._audit_batch([row], inputs, 151643)


def preflight_stream(engine, orders, sampler):
    """Exercise both real collated streams on CPU, with no forward or backward pass."""
    trainer = engine.trainer
    loader = trainer.get_train_dataloader()
    for epoch, order in enumerate(orders):
        sampler.set_epoch(epoch)
        loader.set_epoch(epoch)
        for index, inputs in zip(order, loader, strict=True):
            check_batch(trainer, inputs, index)
    require(not trainer.state.global_step and trainer.optimizer is None, "Unexpected optimizer")


def train(directory, proofs, work, output, plan):
    import torch
    from transformers import TrainerCallback, set_seed

    check_gpu()
    require(plan["phase"] == "train" and plan["proofs"] == file_hash(proofs)
            and plan["registration"] == os.environ["MTAI_PROOF_LOCK"], "Wrong data or plan")
    engine, contract, orders, sampler = setup(directory, proofs, work, True)
    require(all(contract[k] == plan["preflight"][k] for k in contract if k != "initial"),
            "Preflight mismatch")
    trainer = engine.trainer
    expected = orders[0] + orders[1]
    checkpoints, consumed = {}, []
    original = trainer.training_step

    def checked(model, inputs, *args, **kwargs):
        index = expected[len(consumed)]
        check_batch(trainer, inputs, index)
        consumed.append(index)
        loss = original(model, inputs, *args, **kwargs)
        require(torch.isfinite(loss).all().item(), "Nonfinite loss")
        return loss

    trainer.training_step = checked

    class Audit(TrainerCallback):
        def on_train_begin(self, args, state, control, **kw):
            opt = kw["optimizer"]
            params = [p for g in opt.param_groups for p in g["params"]]
            require(state.max_steps == STEPS[-1] and not state.global_step and not opt.state
                    and len(params) == 224 and {id(p) for p in params}
                    == {id(p) for p in trainer.model.parameters() if p.requires_grad}, "Optimizer drift")

        def on_epoch_begin(self, args, state, control, **kw):
            require(len(consumed) in (0, N), "Wrong epoch boundary")
            sampler.set_epoch(len(consumed) // N)

        def on_step_end(self, args, state, control, **kw):
            k = state.global_step
            require(len(consumed) == k * ACCUMULATION and kw["lr_scheduler"].last_epoch == k
                    and not trainer.accelerator.optimizer_step_was_skipped, "Skipped update")
            if k in STEPS:
                checkpoints[str(k)] = export(trainer.model, output / f"step-{k}")
                print("Proof 002 checkpoint", k, checkpoints[str(k)], flush=True)

    trainer.add_callback(Audit())
    set_seed(42)
    engine.train()
    metrics = fs._metrics(trainer.state, trainer.lr_scheduler.last_epoch, expected_steps=STEPS[-1])
    require(list(map(int, checkpoints)) == list(STEPS) and consumed == expected
            and len({h["adapter_model.safetensors"] for h in checkpoints.values()}) == 8, "Incomplete run")
    once(output / "training.json", dict(contract=contract, checkpoints=checkpoints,
                                        metrics=metrics, registration=plan["registration"]))
