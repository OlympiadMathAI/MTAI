import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("run002_observer", Path(__file__).resolve().parents[1] / "scripts/capture_run002_training.py")
observer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(observer)


def trainer_class(directory, *, count=10125, epoch=1.0, error=None):
    class Trainer:
        calls = []

        def __init__(self):
            self.args = SimpleNamespace(output_dir=directory, per_device_train_batch_size=1,
                gradient_accumulation_steps=8, world_size=1, dataloader_drop_last=False,
                num_train_epochs=1, max_steps=-1)
            self.train_dataset = range(count)
            self.eval_dataset = range(1125)
            self.state = SimpleNamespace(global_step=0, epoch=0, max_steps=1266)
            self.callbacks = []
            self.saved = False
            self.result = SimpleNamespace(metrics={"train_runtime": 12.0})

        def train(self, *args, **kwargs):
            self.calls.append((args, kwargs))
            if error:
                raise error
            self.state.global_step = 1266
            self.state.epoch = epoch
            return self.result

        def add_callback(self, callback): self.callbacks.append(callback)
        def remove_callback(self, callback): self.callbacks.remove(callback)
        def save_state(self): self.saved = True

    return Trainer


class TrainingObserverTests(unittest.TestCase):
    def test_delegates_exactly_once_preserves_resume_and_return_value(self):
        with tempfile.TemporaryDirectory() as directory:
            klass = trainer_class(directory)
            observer.install_observer(klass, object, expected_count=10125)
            trainer = klass()
            result = trainer.train(resume_from_checkpoint="checkpoint-100")
            self.assertIs(result, trainer.result)
            self.assertEqual(klass.calls, [((), {"resume_from_checkpoint": "checkpoint-100"})])
            self.assertTrue(trainer.saved)
            self.assertFalse(trainer.callbacks)
            record = json.loads((Path(directory) / "training-observer.json").read_text())
            self.assertEqual(record["status"], "optimizer_completed")
            self.assertEqual(record["training_rows"], 10125)
            self.assertEqual(record["global_step"], 1266)

    def test_wrong_count_refuses_before_any_optimizer_work(self):
        with tempfile.TemporaryDirectory() as directory:
            klass = trainer_class(directory, count=9999)
            observer.install_observer(klass, object, expected_count=10125)
            with self.assertRaises(ValueError): klass().train()
            self.assertEqual(klass.calls, [])

    def test_partial_epoch_cannot_be_reported_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            klass = trainer_class(directory, epoch=0.4)
            observer.install_observer(klass, object, expected_count=10125)
            trainer = klass()
            with self.assertRaises(RuntimeError): trainer.train()
            self.assertFalse(trainer.saved)
            self.assertEqual(json.loads((Path(directory) / "training-observer.json").read_text())["status"], "failed")

    def test_wrong_validation_count_refuses_before_any_optimizer_work(self):
        with tempfile.TemporaryDirectory() as directory:
            klass = trainer_class(directory)
            observer.install_observer(klass, object, expected_count=10125)
            with patch.dict(observer.os.environ, {"MTAI_EXPECTED_EVAL_COUNT": "1124"}):
                with self.assertRaises(ValueError): klass().train()
            self.assertEqual(klass.calls, [])

    def test_interrupt_is_preserved_and_checkpoint_is_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "checkpoint-100"
            checkpoint.mkdir()
            weights = checkpoint / "adapter_model.safetensors"
            weights.write_bytes(b"retained checkpoint")
            error = KeyboardInterrupt()
            klass = trainer_class(directory, error=error)
            observer.install_observer(klass, object, expected_count=10125)
            with self.assertRaises(KeyboardInterrupt) as caught: klass().train()
            self.assertIs(caught.exception, error)
            self.assertEqual(weights.read_bytes(), b"retained checkpoint")
            self.assertEqual(json.loads((Path(directory) / "training-observer.json").read_text())["status"], "interrupted")

    def test_pilot_observes_resumed_work_without_changing_control(self):
        with tempfile.TemporaryDirectory() as directory:
            callback = observer.progress_callback(object, Path(directory), {"training_rows": 10125})
            state = SimpleNamespace(global_step=400, max_steps=1266, epoch=0.3)
            control = object()
            with patch.object(observer.time, "monotonic", side_effect=[20, 120, 130]):
                self.assertIs(callback.on_train_begin(None, state, control), control)
                state.global_step = 500
                self.assertIs(callback.on_step_end(None, state, control), control)
                before = (Path(directory) / "pilot-100-steps.json").read_bytes()
                state.global_step = 510
                callback.on_step_end(None, state, control)
            record = json.loads(before)
            self.assertEqual(record["initial_step"], 400)
            self.assertEqual(record["session_steps_per_second"], 1)
            self.assertEqual(record["estimated_remaining_training_seconds"], 766)
            self.assertEqual(before, (Path(directory) / "pilot-100-steps.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
