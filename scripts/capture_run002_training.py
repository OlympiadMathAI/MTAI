"""Observe the authorized Soup run without changing its optimizer or schedule.

Invoke this script with the ordinary Soup arguments, e.g. ``train --config ...
--yes``. MTAI_EXPECTED_TRAIN_COUNT must identify the post-Soup-split row count.
Completion here means Trainer.train returned normally; the caller must also
verify Soup's final model save, exit code, and completed native run record.
"""

from __future__ import annotations

from datetime import datetime, timezone
import functools
import json
import math
import os
from pathlib import Path
import time


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def inspect_training_contract(trainer, expected_count: int) -> dict:
    """Fail before optimizer work if the actual trainer differs from run 002."""
    if isinstance(expected_count, bool) or not isinstance(expected_count, int) or expected_count < 10_000:
        raise ValueError("MTAI_EXPECTED_TRAIN_COUNT must be an integer of at least 10000.")
    count = len(trainer.train_dataset)
    if count != expected_count:
        raise ValueError(f"Actual Soup training rows {count} differ from expected {expected_count}.")
    validation_count = len(trainer.eval_dataset) if trainer.eval_dataset is not None else 0
    expected_validation = os.environ.get("MTAI_EXPECTED_EVAL_COUNT")
    if expected_validation is not None:
        expected_validation_count = int(expected_validation)
        if expected_validation_count < 1 or validation_count != expected_validation_count:
            raise ValueError(
                f"Actual Soup validation rows {validation_count} differ from expected {expected_validation}."
            )
    args = trainer.args
    if int(args.per_device_train_batch_size) != 1 or int(args.gradient_accumulation_steps) != 8:
        raise ValueError("Run 002 requires batch size 1 and accumulation 8.")
    if int(args.world_size) != 1 or bool(args.dataloader_drop_last):
        raise ValueError("Run 002 requires one worker and no dropped final batch.")
    if float(args.num_train_epochs) != 1.0 or int(args.max_steps) > 0:
        raise ValueError("Run 002 requires exactly one epoch and no max_steps override.")
    return {
        "training_rows": count,
        "validation_rows": validation_count,
        "expected_optimizer_steps": math.ceil(count / 8),
        "epochs_requested": 1,
        "batch_size": 1,
        "gradient_accumulation_steps": 8,
        "world_size": 1,
    }


def progress_callback(callback_base, directory: Path, contract: dict):
    class ProgressObserver(callback_base):
        def __init__(self):
            self.started = None
            self.initial_step = 0
            self.pilot_written = False

        def on_train_begin(self, args, state, control, **kwargs):
            self.started = time.monotonic()
            self.initial_step = int(state.global_step)
            return control

        def on_step_end(self, args, state, control, **kwargs):
            step = int(state.global_step)
            if self.started is None or step % 10:
                return control
            elapsed = time.monotonic() - self.started
            advanced = step - self.initial_step
            if advanced <= 0:
                return control
            remaining = max(0, int(state.max_steps) - step)
            record = {
                "status": "training", "global_step": step,
                "max_steps": int(state.max_steps), "initial_step": self.initial_step,
                "epoch": float(state.epoch or 0), "session_elapsed_seconds": elapsed,
                "session_steps_per_second": advanced / elapsed if elapsed > 0 else None,
                "estimated_remaining_training_seconds": elapsed * remaining / advanced,
                "estimate_excludes_final_evaluation_and_export": True,
                "updated_at_utc": datetime.now(timezone.utc).isoformat(),
                **contract,
            }
            _write_json(directory / "training-progress.json", record)
            if advanced >= 100 and not self.pilot_written:
                _write_json(directory / "pilot-100-steps.json", record)
                print("MTAI_PILOT " + json.dumps(record), flush=True)
                self.pilot_written = True
            return control

    return ProgressObserver()


def install_observer(trainer_class, callback_base, *, expected_count: int) -> None:
    original = trainer_class.train
    if getattr(original, "_mtai_observer", False):
        raise RuntimeError("The run observer is already installed.")

    @functools.wraps(original)
    def observed_train(self, *args, **kwargs):
        contract = inspect_training_contract(self, expected_count)
        directory = Path(self.args.output_dir)
        observer = progress_callback(callback_base, directory, contract)
        record = {"status": "started", "scope": "Trainer.train only", **contract}
        _write_json(directory / "training-observer.json", record)
        self.add_callback(observer)
        try:
            result = original(self, *args, **kwargs)
            actual_step = int(self.state.global_step)
            actual_epoch = float(self.state.epoch or 0)
            if actual_step != contract["expected_optimizer_steps"] or not math.isclose(actual_epoch, 1.0, abs_tol=1e-6):
                raise RuntimeError("Trainer returned before the complete planned epoch; do not finalize as completed.")
            self.save_state()
            record.update(
                status="optimizer_completed", global_step=actual_step, epoch=actual_epoch,
                metrics=dict(getattr(result, "metrics", {}) or {}),
                completed_at_utc=datetime.now(timezone.utc).isoformat(),
                note="Soup final model save and native completed run must still be checked.",
            )
            _write_json(directory / "training-observer.json", record)
            return result
        except BaseException as error:
            record.update(status="interrupted" if isinstance(error, (KeyboardInterrupt, SystemExit)) else "failed",
                          error_type=type(error).__name__,
                          global_step=int(getattr(self.state, "global_step", 0)),
                          note="Existing native checkpoints are retained; this is not a completed run.")
            _write_json(directory / "training-observer.json", record)
            raise
        finally:
            self.remove_callback(observer)

    observed_train._mtai_observer = True
    trainer_class.train = observed_train


def main() -> None:
    expected = int(os.environ.get("MTAI_EXPECTED_TRAIN_COUNT", "0"))
    if expected < 10_000:
        raise SystemExit("Set MTAI_EXPECTED_TRAIN_COUNT to the validated post-split count (at least 10000).")
    from transformers import Trainer, TrainerCallback
    install_observer(Trainer, TrainerCallback, expected_count=expected)
    from soup_cli.cli import run
    run()


if __name__ == "__main__":
    main()
