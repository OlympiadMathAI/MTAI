"""Audit frozen Pilot 004 chats with Soup's formatter and pinned TRL collator.

Run with .venv-inference Python. No model weights, training, inference, downloads,
or package installations are used. The default mode refuses draft/missing data.
The optional self-check exercises dependencies on one labelled synthetic example
and must never be reported as a successful audit of the training dataset.
"""
from __future__ import annotations

import argparse
import ast
import dataclasses
import hashlib
import importlib.metadata
import inspect
import json
import os
from pathlib import Path
import sys
import typing
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.capture_pilot004_training import audit_labels, checkpoint_steps
from scripts.run_kaggle_pilot004 import DATA_NAMES, EXPECTED_COUNTS, MODEL, REVISION, read_jsonl, sha256, validate_data
from solver_prompt import format_messages
from prepare_soup import soup_config

WHEEL = ROOT / 'outputs/pilot003-runtime-preflight/wheels/trl-0.29.1-py3-none-any.whl'
WHEEL_SHA256 = 'f9490cd1af93f3dce1cfdfe0fa1de108dbc46a2f6c2f90485cc2b4021c43eef3'
TRL_SOURCES = {
    'trl/trainer/utils.py': 'e1a6acd42c169f731056bb02b14f0096008c6def977822f325c1a7bf1f645d1f',
    'trl/trainer/sft_trainer.py': '0c3a1a67e479a2b7037010844882b3170af3e8df856fe37ec1b9942e4e3c6544',
}


def object_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def load_formatter_and_collator():
    # Use the installed Soup formatter without importing/loading a model trainer.
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
    sys.path.append(str(ROOT / '.venv-soup/Lib/site-packages'))
    import numpy as np
    import torch
    from transformers import AutoTokenizer
    from transformers.data.data_collator import DataCollatorMixin
    from soup_cli.config.schema import DataConfig, TrainingConfig
    from soup_cli.data.sft_format import build_format_row

    if importlib.metadata.version('soup-cli') != '0.78.0':
        raise ValueError('Preflight requires installed Soup 0.78.0')
    if sha256(WHEEL) != WHEEL_SHA256:
        raise ValueError('Pinned TRL wheel changed')
    namespace = {'torch': torch, 'np': np, 'Any': typing.Any, 'dataclass': dataclasses.dataclass,
                 'DataCollatorMixin': DataCollatorMixin}
    source_hashes = {}
    with zipfile.ZipFile(WHEEL) as archive:
        for filename, name in [('trl/trainer/utils.py', 'pad'),
                               ('trl/trainer/sft_trainer.py', 'DataCollatorForLanguageModeling')]:
            raw = archive.read(filename)
            digest = hashlib.sha256(raw).hexdigest()
            if digest != TRL_SOURCES[filename]:
                raise ValueError('Pinned TRL source changed: ' + filename)
            nodes = [n for n in ast.parse(raw.decode()).body if getattr(n, 'name', None) == name]
            if len(nodes) != 1:
                raise ValueError('Expected exactly one pinned definition: ' + name)
            # Compile the unchanged registry-wheel definition and its pad helper,
            # avoiding imports of unrelated optional model/trainer integrations.
            exec(compile(ast.Module(body=nodes, type_ignores=[]), filename, 'exec'), namespace)
            source_hashes[filename] = digest
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION,
                                              local_files_only=True, trust_remote_code=False)
    if tokenizer.pad_token_id is None or tokenizer.eos_token_id is None or not tokenizer.chat_template:
        raise ValueError('Cached tokenizer must have pad/EOS IDs and its chat template')
    config = soup_config(ROOT / '.cache/tokenizer-only-placeholder', ROOT / 'data/tokenizer-only-placeholder',
                         ROOT / 'outputs/tokenizer-only-placeholder', max_length=2048, quantization='4bit')
    config['training'].update(lr=1e-4, seed=42, data_seed=42, logging_steps=1, save_steps=41)
    data_cfg = DataConfig(**config['data'])
    training_cfg = TrainingConfig(**config['training'])
    if training_cfg.packing or training_cfg.multipack or not data_cfg.train_on_responses_only:
        raise ValueError('Preflight must match the unpacked assistant-only hosted route')
    formatter = build_format_row(tokenizer, data_cfg, training_cfg=training_cfg)
    collator = namespace['DataCollatorForLanguageModeling'](
        pad_token_id=tokenizer.pad_token_id, completion_only_loss=True, padding_free=False,
        pad_to_multiple_of=None)
    soup_path = Path(inspect.getfile(build_format_row))
    schema_path = Path(inspect.getfile(TrainingConfig))
    from soup_cli.data import loss_mask
    evidence = {
        'soup_version': importlib.metadata.version('soup-cli'),
        'transformers_version': importlib.metadata.version('transformers'),
        'torch_version': torch.__version__, 'trl_collator_version': '0.29.1',
        'trl_wheel_sha256': WHEEL_SHA256, 'trl_source_sha256': source_hashes,
        'installed_soup_source_sha256': {
            'data/sft_format.py': sha256(soup_path), 'config/schema.py': sha256(schema_path),
            'data/loss_mask.py': sha256(Path(inspect.getfile(loss_mask))),
            'trainer/sft.py': sha256(soup_path.parent.parent / 'trainer/sft.py'),
        },
        'chat_template_sha256': hashlib.sha256(tokenizer.chat_template.encode()).hexdigest(),
        'format_route': 'Installed Soup build_format_row; labels-derived assistant_masks; unchanged pinned TRL DataCollatorForLanguageModeling.',
        'limitation': 'Local Transformers may differ from hosted 5.20.2. The hosted observer checks every actual formatted/collated row before optimization.',
    }
    return tokenizer, formatter, collator, evidence


def audit_rows(rows, tokenizer, formatter, collator, optimizer_count):
    details, features = [], []
    for index, row in enumerate(rows):
        messages = format_messages(row['problem'], row['solution'])
        feature = formatter({'messages': messages})
        if not all(key in feature for key in ('input_ids', 'labels', 'attention_mask')):
            raise ValueError('Soup formatter did not take the pretokenized assistant-only route')
        # Same transformation as Soup's _ensure_assistant_masks before SFTTrainer.
        feature['assistant_masks'] = [1 if int(label) != -100 else 0 for label in feature['labels']]
        full = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=False, return_dict=False)
        prefix = tokenizer.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=False, return_dict=False)
        response = tokenizer.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=True, return_dict=False)
        if len(full) > 2048 or feature['input_ids'] != full or feature['attention_mask'] != [1] * len(full):
            raise ValueError('Formatter truncated or changed complete chat tokens')
        if 'token_count' in row and row['token_count'] != len(full):
            raise ValueError('Frozen complete-chat token count changed')
        batch = collator([feature])
        ids, labels = batch['input_ids'][0].tolist(), batch['labels'][0].tolist()
        if ids != full or labels != feature['labels']:
            raise ValueError('Actual collator changed tokens or supervised labels')
        masks = audit_labels(ids, labels, prefix, tokenizer.eos_token_id, response)
        details.append({'index': index, 'id': row['id'], 'split': 'optimizer' if index < optimizer_count else 'internal_validation',
                        'input_ids_sha256': object_hash(ids), 'labels_sha256': object_hash(labels), **masks})
        features.append(feature)
    # Extra padding check; real training uses batch size1, so no pack is introduced.
    for start in range(0, len(features), 2):
        pair = features[start:start+2]
        batch = collator(pair)
        for index, feature in enumerate(pair):
            length = len(feature['input_ids'])
            if batch['input_ids'][index, :length].tolist() != feature['input_ids']:
                raise ValueError('Padded batch changed token sequence')
            if batch['labels'][index, :length].tolist() != feature['labels']:
                raise ValueError('Padded batch changed existing loss labels')
            if any(value != -100 for value in batch['labels'][index, length:].tolist()):
                raise ValueError('Padding contributes to loss')
            if batch['attention_mask'][index, :length].tolist() != [1] * length or any(batch['attention_mask'][index, length:].tolist()):
                raise ValueError('Padding attention mask differs')
    return details


def check(data_dir: Path, output: Path, self_check: bool = False):
    output = output.resolve()
    if not output.is_relative_to(ROOT.resolve()):
        raise ValueError('Keep preflight evidence inside the repository')
    if output.exists():
        raise FileExistsError('Retain previous preflight evidence; use a new output path')
    if self_check:
        from prepare_data import problem_id
        problem = 'How many positive odd integers are less than 10?'
        solution = 'The positive odd integers less than 10 are 1, 3, 5, 7, and 9. There are five, so the answer is 5.'
        rows = [{'id': problem_id(problem), 'problem': problem, 'solution': solution}]
        counts = {'external_train': 1, 'optimizer_train': 1, 'internal_validation': 0}
        source_hashes, manifest = {}, None
    else:
        # This gate is deliberately before tokenizer/Torch/Soup imports.
        counts = validate_data(data_dir)
        if counts != EXPECTED_COUNTS or checkpoint_steps(counts['optimizer_train']) != [14, 27, 40]:
            raise ValueError('Frozen split or checkpoint schedule changed')
        manifest = json.loads((data_dir / 'manifest.json').read_text(encoding='utf-8'))
        rows = read_jsonl(data_dir / 'train.jsonl')
        source_hashes = {name: sha256(data_dir / name) for name in DATA_NAMES}
    tokenizer, formatter, collator, evidence = load_formatter_and_collator()
    if manifest and evidence['chat_template_sha256'] != manifest['tokenizer']['chat_template_sha256']:
        raise ValueError('Cached tokenizer chat template differs from frozen manifest')
    details = audit_rows(rows, tokenizer, formatter, collator, counts['optimizer_train'])
    if len(details) != counts['external_train']:
        raise ValueError('Incomplete supervision coverage')
    if not self_check:
        if [r['id'] for r in details[:315]] != manifest['optimizer_ids'] or [r['id'] for r in details[315:]] != manifest['internal_validation_ids']:
            raise ValueError('Audited order differs from the frozen 315/35 split')
        if source_hashes != {name: sha256(data_dir / name) for name in DATA_NAMES}:
            raise ValueError('Data changed during supervision audit')
    result = {'status': 'SYNTHETIC_SELF_CHECK_PASS' if self_check else 'PASS',
              'scope': 'One synthetic dependency fixture only; not a dataset audit.' if self_check else 'All 350 frozen chats: 315 optimizer and 35 internal validation.',
              'counts': counts, 'data_files_sha256': source_hashes, **evidence, 'details': details,
              'model_loaded': False, 'training_or_inference_run': False, 'network_used': False}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'details'}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, default=ROOT / 'data/pilot-004-20261205')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--self-check', action='store_true')
    args = parser.parse_args()
    output = args.output or ROOT / 'outputs/pilot004-runtime-preflight' / ('synthetic-collator-self-check.json' if args.self_check else 'frozen-data-collator-check.json')
    check(args.data_dir, output, args.self_check)


if __name__ == '__main__':
    main()
