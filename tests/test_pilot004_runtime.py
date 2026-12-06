"""Pilot 004 protocol/packaging checks; no model loading, training, or network."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from prepare_data import problem_id
from scripts import build_pilot004_notebook as builder
from scripts import run_kaggle_pilot004 as runtime
from scripts.capture_pilot004_training import audit_labels, checkpoint_steps, install_observer

ROOT = Path(__file__).resolve().parents[1]


class Pilot004Inputs(unittest.TestCase):
    def setUp(self):
        parent = ROOT / 'outputs/pilot004-runtime-preflight'
        parent.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=parent)
        self.directory = Path(self.temp.name).resolve()
        assert self.directory.is_relative_to(parent.resolve())
        self.addCleanup(self.temp.cleanup)
        self.data = self.directory / 'data'
        self.data.mkdir()
        self.training = [{'id': problem_id(f'Compute {i}+1.'), 'problem': f'Compute {i}+1.',
                          'solution': f'The answer is {i+1}.', 'token_count': 140}
                         for i in range(350)]
        # Synthetic fixtures test the protocol contract, not mathematical category quality.
        categories = (['cases'] * 90 + ['bounds'] * 90 + ['counting'] * 90 + ['general'] * 45
                      + ['cases'] * 10 + ['bounds'] * 10 + ['counting'] * 10 + ['general'] * 5)
        for row, category in zip(self.training, categories):
            row['category'] = category
        self.questions = [{'id': f'dev{i}', 'problem': f'Compute {i}+1000.', 'type': 'exact_answer',
                           'problem_sha256': problem_id(f'Compute {i}+1000.')}
                          for i in range(32)]
        self.refs = [{'id': q['id'], 'answer': str(i+1000), 'solution': 'Addition gives the stated integer.',
                      'reference_status': 'assistant_reviewed_not_formally_verified',
                      'review_rationale': 'Individually checked the integer sum.'}
                     for i, q in enumerate(self.questions)]
        self.reviews = [{'id': r['id'], 'status': 'accepted', 'rationale': 'Checked the integer sum.',
                         'read_full_response': True, 'category_confirmed': True, 'category': r['category'],
                         'problem_sha256': hashlib.sha256(r['problem'].encode()).hexdigest(),
                         'solution_sha256': hashlib.sha256(r['solution'].encode()).hexdigest()}
                        for r in self.training]
        self.manifest = {
            'experiment': 'pilot-004', 'status': 'reviewed_and_frozen',
            'model': runtime.MODEL, 'model_revision': runtime.REVISION,
            'tokenizer': {'model': runtime.MODEL, 'revision': runtime.REVISION, 'max_length': 2048},
            'optimizer_ids': [r['id'] for r in self.training[:315]],
            'internal_validation_ids': [r['id'] for r in self.training[315:]],
            'counts': {'external_train': 350, 'optimizer_train': 315, 'internal_validation': 35,
                       'development': 32, 'external_validation': 32, 'locked_test': 32},
            'training_by_category': {'cases': 100, 'bounds': 100, 'counting': 100, 'general': 50},
            'optimizer_by_category': {'cases': 90, 'bounds': 90, 'counting': 90, 'general': 45},
            'internal_validation_by_category': {'cases': 10, 'bounds': 10, 'counting': 10, 'general': 5},
        }
        self.write('train.jsonl', self.training)
        self.write('validation.jsonl', [{'problem': q['problem'], 'solution': self.refs[i]['solution']}
                                       for i, q in enumerate(self.questions)])
        self.write('dev-questions.jsonl', self.questions)
        self.write('dev-references.jsonl', self.refs)
        self.write('training-review.jsonl', self.reviews)
        self.save_manifest()
        (self.data / 'exclusions.sha256.txt').write_text('', encoding='ascii')

    def write(self, name, rows):
        (self.data / name).write_text(''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8')

    def save_manifest(self):
        (self.data / 'manifest.json').write_text(json.dumps(self.manifest), encoding='utf-8')

    def request(self):
        return {
            'experiment': 'pilot-004', 'model': runtime.MODEL, 'revision': runtime.REVISION,
            'planned_counts': copy.deepcopy(runtime.EXPECTED_COUNTS), 'learning_rates': [1e-4],
            'epochs': 1, 'seed': 42, 'max_new_tokens': 1536,
            'base_initialization': 'fresh_original_base', 'variants': list(runtime.VARIANTS),
            'source_files': {name: 'a' * 64 for name in runtime.SOURCE_FILES},
            'data_files': {name: runtime.sha256(self.data / name) for name in runtime.DATA_NAMES},
            'data_zip_sha256': 'b' * 64, 'source_zip_sha256': 'c' * 64,
        }

    def test_fixed_counts_and_safe_archive_roundtrip(self):
        self.assertEqual(runtime.validate_data(self.data), runtime.EXPECTED_COUNTS)
        archive_path = self.directory / 'mtai-pilot004-data.zip'
        with zipfile.ZipFile(archive_path, 'w') as archive:
            for name in runtime.DATA_NAMES:
                archive.write(self.data / name, name)
        expected = self.request()['data_files']
        restored = self.directory / 'restored'
        runtime.restore_data(self.directory, restored, expected, runtime.sha256(archive_path))
        self.assertEqual(runtime.validate_data(restored), runtime.EXPECTED_COUNTS)
        with self.assertRaises(FileExistsError):
            runtime.restore_data(self.directory, restored, expected, runtime.sha256(archive_path))

    def test_unreviewed_and_wrong_experiment_block_training(self):
        for field, value in [('status', 'draft'), ('experiment', 'pilot-003'), ('model_revision', 'changed')]:
            original = self.manifest[field]
            self.manifest[field] = value
            self.save_manifest()
            with self.assertRaises(ValueError):
                runtime.validate_data(self.data)
            self.manifest[field] = original

    def test_missing_or_edited_review_blocks_training(self):
        self.write('training-review.jsonl', self.reviews[:-1])
        with self.assertRaisesRegex(ValueError, 'review'):
            runtime.validate_data(self.data)
        self.write('training-review.jsonl', self.reviews)
        self.training[0]['solution'] = 'A changed unreviewed solution.'
        self.write('train.jsonl', self.training)
        with self.assertRaisesRegex(ValueError, 'exact problem/solution'):
            runtime.validate_data(self.data)

    def test_prior_training_or_test_question_cannot_enter_training(self):
        (self.data / 'exclusions.sha256.txt').write_text(self.training[0]['id'] + '\n', encoding='ascii')
        with self.assertRaisesRegex(ValueError, 'excluded'):
            runtime.validate_data(self.data)

    def test_incomplete_review_or_mismatched_category_cannot_be_uploaded(self):
        for field in ('read_full_response', 'category_confirmed'):
            self.reviews[0][field] = False
            self.write('training-review.jsonl', self.reviews)
            with self.assertRaisesRegex(ValueError, 'complete solution review'):
                runtime.validate_data(self.data)
            self.reviews[0][field] = True
        self.reviews[0]['category'] = 'bounds'
        self.write('training-review.jsonl', self.reviews)
        with self.assertRaisesRegex(ValueError, 'category differs'):
            runtime.validate_data(self.data)

    def test_category_totals_cannot_hide_a_changed_internal_split(self):
        self.training[0]['category'], self.training[-1]['category'] = self.training[-1]['category'], self.training[0]['category']
        for row, review in zip(self.training, self.reviews):
            review['category'] = row['category']
        self.write('train.jsonl', self.training)
        self.write('training-review.jsonl', self.reviews)
        with self.assertRaisesRegex(ValueError, 'optimizer_by_category'):
            runtime.validate_data(self.data)

    def test_development_prompt_never_contains_reference(self):
        self.questions[0]['answer'] = '1000'
        self.write('dev-questions.jsonl', self.questions)
        with self.assertRaisesRegex(ValueError, 'reference fields'):
            runtime.validate_data(self.data)

    def test_training_development_overlap_rejected(self):
        self.questions[0]['problem'] = self.training[0]['problem']
        self.questions[0]['problem_sha256'] = self.training[0]['id']
        self.write('dev-questions.jsonl', self.questions)
        with self.assertRaisesRegex(ValueError, 'overlap'):
            runtime.validate_data(self.data)

    def test_symbolic_answers_allowed_only_with_review(self):
        self.refs[0]['answer'] = r'\sqrt{2}'
        self.write('dev-references.jsonl', self.refs)
        self.assertEqual(runtime.validate_data(self.data), runtime.EXPECTED_COUNTS)
        self.refs[0]['review_rationale'] = ''
        self.write('dev-references.jsonl', self.refs)
        with self.assertRaisesRegex(ValueError, 'individual review'):
            runtime.validate_data(self.data)

    def test_external_validation_must_retain_exact_reviewed_solution(self):
        validation = runtime.read_jsonl(self.data / 'validation.jsonl')
        validation[0]['solution'] = 'Different answer than the reviewed reference.'
        self.write('validation.jsonl', validation)
        with self.assertRaisesRegex(ValueError, 'validation bytes'):
            runtime.validate_data(self.data)

    def test_manifest_split_and_counts_cannot_drift(self):
        self.manifest['optimizer_ids'][0], self.manifest['optimizer_ids'][1] = self.manifest['optimizer_ids'][1], self.manifest['optimizer_ids'][0]
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, 'split IDs'):
            runtime.validate_data(self.data)

    def test_request_rejects_old_adapter_and_extra_arm_or_variant(self):
        request = self.request()
        runtime.validate_request(request)
        for name, value in [('base_initialization', 'resume_run_002'), ('learning_rates', [1e-4, 3e-5]),
                            ('variants', runtime.VARIANTS + ['other']), ('max_new_tokens', 2048),
                            ('planned_counts', {**runtime.EXPECTED_COUNTS, 'optimizer_train': 144})]:
            changed = copy.deepcopy(request)
            changed[name] = value
            with self.assertRaisesRegex(ValueError, 'frozen protocol'):
                runtime.validate_request(changed)

    def test_locked_test_file_rejected_before_restore(self):
        expected = self.request()['data_files']
        expected['locked-test.jsonl'] = 'a' * 64
        with self.assertRaisesRegex(ValueError, 'locked test'):
            runtime.restore_data(self.directory, self.directory / 'restored', expected, 'b' * 64)
        self.assertFalse((self.directory / 'restored').exists())

    def test_corrupt_member_rejected_before_any_write(self):
        archive_path = self.directory / 'mtai-pilot004-data.zip'
        with zipfile.ZipFile(archive_path, 'w') as archive:
            for name in runtime.DATA_NAMES:
                archive.writestr(name, b'changed' if name == 'train.jsonl' else (self.data / name).read_bytes())
        with self.assertRaisesRegex(ValueError, 'checksum'):
            runtime.restore_data(self.directory, self.directory / 'restored', self.request()['data_files'], runtime.sha256(archive_path))
        self.assertFalse((self.directory / 'restored').exists())

    def test_bundle_excludes_locked_data_and_bootstrap_restores_jupyter_args(self):
        repo = self.directory / 'repo'
        (repo / 'notebooks').mkdir(parents=True)
        for name in runtime.SOURCE_FILES:
            target = repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)
        (self.data / 'locked-test.jsonl').write_text('DO NOT PACKAGE', encoding='utf-8')
        with patch.object(builder, 'ROOT', repo), patch.object(builder.subprocess, 'check_output', side_effect=['a'*40+'\n', '']):
            summary = builder.build(self.data, self.directory / 'bundle')
        with zipfile.ZipFile(self.directory / 'bundle/mtai-pilot004-data.zip') as archive:
            self.assertEqual(sorted(archive.namelist()), sorted(runtime.DATA_NAMES))
            self.assertNotIn(b'DO NOT PACKAGE', b''.join(archive.read(n) for n in archive.namelist()))
        notebook = json.loads(Path(summary['notebook']).read_text(encoding='utf-8'))
        code = ''.join(notebook['cells'][1]['source'])
        ast.parse(code)
        project = self.directory / 'hosted-project'
        code = code.replace('Path("/kaggle/working")', f'Path({str(self.directory)!r})').replace(
            'Path("/kaggle/working/MTAI/math-core-solver")', f'Path({str(project)!r})')
        prior_argv, prior_cwd = sys.argv, Path.cwd()
        try:
            sys.argv = ['ipykernel_launcher', '-f', 'connection.json']
            expected = sys.argv
            def observe(path, run_name):
                self.assertEqual(sys.argv, [str(project / 'scripts/run_kaggle_pilot004.py')])
                self.assertEqual(run_name, '__main__')
            with patch.object(runpy, 'run_path', side_effect=observe):
                exec(compile(code, 'bootstrap-test', 'exec'), {})
            self.assertIs(sys.argv, expected)
            with patch.object(runpy, 'run_path', side_effect=RuntimeError('injected worker failure')):
                with self.assertRaisesRegex(RuntimeError, 'injected'):
                    exec(compile(code, 'bootstrap-test', 'exec'), {})
            self.assertIs(sys.argv, expected)
        finally:
            os.chdir(prior_cwd)
            sys.argv = prior_argv
        with self.assertRaises(FileExistsError):
            builder.build(self.data, self.directory / 'bundle')


class Pilot004Observer(unittest.TestCase):
    def test_frozen_steps_include_fractional_final_batch(self):
        self.assertEqual(checkpoint_steps(315), [14, 27, 40])
        for count in (True, 144, 314, 316, 10000):
            with self.assertRaises(ValueError):
                checkpoint_steps(count)

    def test_prompt_solution_and_eos_masks(self):
        ids = [1, 2, 3] + list(range(4, 12)) + [99]
        labels = [-100, -100] + ids[2:]
        self.assertEqual(audit_labels(ids, labels, [1, 2], 99, [1, 2, 3])['supervised_tokens'], 10)
        for index in (0, 5, len(labels)-1):
            changed = list(labels)
            changed[index] = ids[index] if index == 0 else -100
            with self.assertRaises(ValueError):
                audit_labels(ids, changed, [1, 2], 99, [1, 2, 3])

    def test_resume_rejected_before_trainer_or_model_use(self):
        class Trainer:
            def train(self, *args, **kwargs):
                raise AssertionError('No actual training is permitted in this test')
        install_observer(Trainer, object, {})
        with self.assertRaisesRegex(ValueError, 'does not resume'):
            Trainer().train(resume_from_checkpoint='old-adapter')
        with self.assertRaisesRegex(ValueError, 'does not resume'):
            Trainer().train('old-adapter')


if __name__ == '__main__':
    unittest.main()
