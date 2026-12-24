"""Unaided Proof 001 inference. One pass per arm, no references or proof tools."""
import gc
import json
import os
from pathlib import Path
from zipfile import ZipFile

from mtai.proof_data import BASE, REVISION, encode, messages, require, sha
from mtai.proof_trial import once, DEV_SIZE, TEST_SIZE
from scripts.proof001_soup import check_gpu, load, file_hash


def recover(source, dest, checks):
    with ZipFile(source) as bundle:
        require(len(bundle.namelist()) == len(set(bundle.namelist())), "Duplicate files")
        for name, parts in checks.items():
            require(name.isdecimal() and set(parts) == {"adapter_config.json", "adapter_model.safetensors"},
                    "Checkpoint inventory")
            folder = dest / ("step-" + name)
            folder.mkdir()
            for leaf, digest in parts.items():
                data = bundle.read(folder.name + "/" + leaf)
                require(sha(data) == digest, "Unrecognized checkpoint")
                (folder / leaf).write_bytes(data)
            cfg = json.loads((folder / "adapter_config.json").read_bytes())
            require(cfg["base_model_name_or_path"] == BASE and cfg["revision"] == REVISION
                    and cfg["r"] == 16 and cfg["peft_type"] == "LORA", "Wrong checkpoint")


def generate(model, tok, questions, destination):
    import torch
    from transformers import GenerationConfig, set_seed

    model.eval()
    model.config.use_cache = True
    tok.padding_side = "left"
    cfg = GenerationConfig(max_new_tokens=2048, num_beams=1, do_sample=False,
                           repetition_penalty=1., pad_token_id=151643, eos_token_id=151645,
                           use_cache=True, return_dict_in_generate=False)
    set_seed(42)
    with torch.inference_mode(), destination.open("xb") as out:
        for start in range(0, len(questions), 4):
            batch = questions[start:start + 4]
            prefixes = [tok.apply_chat_template(messages(q["problem"]), tokenize=True,
                                                add_generation_prompt=True, return_dict=False) for q in batch]
            features = tok.pad({"input_ids": prefixes}, padding=True, return_attention_mask=True,
                               return_tensors="pt").to("cuda:0")
            width = features["input_ids"].shape[1]
            require(width + cfg.max_new_tokens <= 4096, "Input exceeds context")
            ids = model.generate(input_ids=features["input_ids"], attention_mask=features["attention_mask"],
                                 generation_config=cfg)
            require(len(ids) == len(batch) and torch.equal(ids[:, :width], features["input_ids"]),
                    "Generation batch changed")
            for row, prefix, sequence in zip(batch, prefixes, ids[:, width:].tolist(), strict=True):
                stop = sequence.index(151645) + 1 if 151645 in sequence else len(sequence)
                limited = 151645 not in sequence
                require((not limited or stop == 2048) and 0 < stop <= 2048
                        and all(t == 151643 for t in sequence[stop:]), "Missing EOS or invalid padding")
                body = sequence[:stop] if limited else sequence[:stop - 1]
                text = tok.decode(body, skip_special_tokens=False, clean_up_tokenization_spaces=False)
                out.write(encode(dict(id=row["id"], prompt=sha(encode(prefix)), tokens=sequence[:stop],
                                      text=text, limited=limited)))
            out.flush()
            print(destination.name, min(start + 4, len(questions)), "/", len(questions), flush=True)


def evaluate(base, panel, work, output, plan):
    import torch
    from peft import PeftModel, get_peft_model_state_dict
    from safetensors.torch import load_file

    check_gpu()
    phase = plan["phase"]
    dev = phase == "dev"
    require(phase in ("dev", "locked") and plan["registration"] == os.environ["MTAI_PROOF_LOCK"],
            "Invalid phase or receipt")
    questions = [json.loads(line) for line in panel.read_bytes().splitlines()]
    uids = [r["id"] for r in questions]
    require(len(questions) == (DEV_SIZE if dev else TEST_SIZE) and uids == sorted(set(uids))
            and file_hash(panel) == plan["panel"]
            and all(set(q) == {"id", "problem"} for q in questions), "Incorrect panel")
    checks = plan["checkpoints"]
    require(len(checks) == (3 if dev else 1) and (dev or list(checks) == [str(plan["selection"]["step"])]),
            "Checkpoint selection mismatch")
    sources = list(Path("/kaggle/input").rglob("mtai-proof-001-train.zip"))
    require(len(sources) == 1 and file_hash(sources[0]) == plan["archive"], "Missing frozen adapter archive")
    work.mkdir()
    recover(sources[0], work, checks)
    receipt = {}
    for arm in ["base", *sorted(checks, key=int)]:
        model, tok = load(base, hosted=True)
        if arm != "base":
            path = work / ("step-" + arm)
            model = PeftModel.from_pretrained(model, path, is_trainable=False, local_files_only=True)
            saved = load_file(str(path / "adapter_model.safetensors"))
            live = get_peft_model_state_dict(model, save_embedding_layers=False)
            require(len(saved) == 224 and live.keys() == saved.keys() and all(
                torch.equal(v.detach().cpu(), saved[k]) for k, v in live.items()), "Adapter reload failed")
            del saved, live
        dest = output / (arm + ".jsonl")
        generate(model, tok, questions, dest)
        receipt[arm] = file_hash(dest)
        del model, tok
        gc.collect()
        torch.cuda.empty_cache()
    once(output / "generation.json", dict(phase=phase, files=receipt, plan=sha(encode(plan))))
