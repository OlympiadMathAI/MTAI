"""Offline recognition of a proof excerpt or one formula. No proof grading."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path

MODEL = "PaddlePaddle/PaddleOCR-VL-1.5"
REVISION = "c58f4eb0888f3eef2be7a5e9b093476b27f4af51"
DIRECTORY = Path(__file__).resolve().parents[1] / ".cache" / "handwriting" / "paddleocr-vl-1.5" / REVISION
KATEX = DIRECTORY.parents[2] / "lesson-tools" / "katex-0.19.6.cjs"
KATEX_HASH = "44911655bc66ff7c0e5c0b9b60b6cc9a8f53aafee64c7e3398da672d306c5cf8"
KATEX_URL = "https://cdn.jsdelivr.net/npm/katex@0.19.6/dist/katex.min.js"
PDFJS_VERSION = "5.4.624"
PDFJS_DIR = DIRECTORY.parents[1] / f"pdfjs-{PDFJS_VERSION}"
PDFJS_URL = f"https://cdn.jsdelivr.net/npm/pdfjs-dist@{PDFJS_VERSION}/build/"
# Exact bytes from the npm package, including the license notices.
PDFJS = {
    "/pdf.mjs": ("pdf.min.mjs", "5f1177175790dcf5b5b0a888205f132bea690c35194e4613099d421a16423d0b"),
    "/pdf.worker.mjs": ("pdf.worker.min.mjs", "f499515a0dc93d97787d693a75218a439675719283f56812067c036dcae1f8d5"),
}
PROMPTS = {"text": "OCR:", "section": "OCR:", "formula": "Formula Recognition:"}
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 24_000_000
TOKEN_LIMIT = 512
SECTION_TOKEN_LIMIT = 224
DIGESTS = {
    "LICENSE": "b8c4d7deccd236af023af1c88c4d4e8f0fc2f41914e0fb23a3ec9678fb5a8456",
    "config.json": "84821ebfdaf43b9ecf3d0839546dcc03f9dbbac655ad5700b67c7accf6179e02",
    "chat_template.jinja": "2f27812dab7f333e471884e0c803d807f11953d5453140dfb1aaba234f872bc8",
    "generation_config.json": "a6701d78ab3b4d972307cdec3b69d4c13f46e0d5140514f50ab7d84259324b94",
    "preprocessor_config.json": "111872ab1e8bb7fd040ac5087bfced7ab8f011f02139b088cba294964c3b1d0e",
    "processor_config.json": "1568858960a9760c54431dae693a6152e601ff55cdf6d2eab97a4a99958faea0",
    "special_tokens_map.json": "d3a125c03103deb2acaf7730791bdbbf196f620e5a2213b664511ff9b4b25bab",
    "tokenizer_config.json": "1f979337347cc0cb72a6282d8a23ed183539aa81a87a906f022aee2bab83c7c5",
    "added_tokens.json": "f59f889088e0fe21c523e7cf121bb6dca3b0bb148cb7159fbb4572c74dfc5644",
    "tokenizer.json": "c8a215a59183d0d0781adc33bacd3ce6162716f7fd568fb30234a74d69803a7d",
    "model.safetensors": "d557c9d8997ae57ed3b1b33bdf347be878cc335687f32ca105341c16973f8958",
}


class InputError(ValueError):
    """Feedback safe to display to the student."""


class ModelError(RuntimeError):
    """Setup or inference issue with a public, local-only diagnostic."""


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_model():
    for name, expected in DIGESTS.items():
        path = DIRECTORY / name
        if not path.is_file() or digest(path) != expected:
            raise ModelError("The reader model is missing or damaged. Run python -m mtai.handwriting --setup.")


def setup():
    """Only this explicit setup path uses the network. Never import model repository code."""
    from urllib.request import urlopen
    from shutil import copyfileobj
    from tempfile import TemporaryDirectory

    DIRECTORY.mkdir(parents=True, exist_ok=True)
    for name, expected in DIGESTS.items():
        path = DIRECTORY / name
        if path.is_file() and digest(path) == expected:
            continue
        print(f"Fetching {name} ...", flush=True)
        with TemporaryDirectory(dir=DIRECTORY) as work:
            temp = Path(work) / name
            with urlopen(f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}", timeout=120) as src:
                with temp.open("wb") as dest:
                    copyfileobj(src, dest, length=1024 * 1024)
            if digest(temp) != expected:
                raise ModelError(f"Checksum mismatch for {name}. Check the connection and retry setup.")
            temp.replace(path)
    print("All handwriting model files match their pinned SHA-256 hashes.")


def _setup_script(path, expected, url):
    from tempfile import TemporaryDirectory
    from urllib.request import urlopen

    if path.is_file() and digest(path) == expected:
        return
    with urlopen(url, timeout=60) as src:
        bundle = src.read(2 * 1024 * 1024)
    if hashlib.sha256(bundle).hexdigest() != expected:
        raise ModelError(f"Checksum mismatch for {path.name}. Check the connection and retry setup.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as work:
        temp = Path(work) / path.name
        temp.write_bytes(bundle)
        temp.replace(path)


def setup_preview():
    _setup_script(KATEX, KATEX_HASH, KATEX_URL)


def setup_pdf():
    for name, expected in PDFJS.values():
        _setup_script(PDFJS_DIR / name, expected, PDFJS_URL + name)


def decode_image(data: bytes):
    if not data or len(data) > MAX_BYTES:
        raise InputError("Choose a JPEG or PNG up to 10 MiB.")
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise ModelError("Install Pillow in the inference environment to open images.") from exc
    try:
        with Image.open(BytesIO(data), formats=("JPEG", "PNG")) as src:
            w, h = src.size
            if w * h > MAX_PIXELS or min(w, h) < 20 or max(w, h) > 30 * min(w, h):
                raise InputError("Use a clearer crop, at least 20 pixels per side and at most 24 megapixels.")
            if getattr(src, "is_animated", False):
                raise InputError("Choose a single still photograph.")
            src.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
            image = ImageOps.exif_transpose(src)
            if image.has_transparency_data:
                rgba = image.convert("RGBA")
                image = Image.new("RGB", rgba.size, "white")
                image.paste(rgba, mask=rgba.getchannel("A"))
            else:
                image = image.convert("RGB")
    except InputError:
        raise
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise InputError("Cannot read this image. Try another JPEG or PNG.") from exc
    lo, hi = image.convert("L").getextrema()
    if hi - lo < 12:
        raise InputError("The crop looks blank. Include the writing and improve the lighting.")
    return image


def _section_stopping(prompt_length, torch):
    """Stop a single greedy crop if the OCR decoder gets stuck repeating itself."""
    from transformers import StoppingCriteria, StoppingCriteriaList

    class RepetitionStop(StoppingCriteria):
        triggered = False

        def __call__(self, input_ids, scores, **kwargs):
            # Only inspect generated tokens. Image placeholders repeat in the prompt.
            ids = input_ids[0, prompt_length:].tolist()
            self.triggered = (
                len(ids) >= 24 and len(set(ids[-24:])) == 1
            ) or any(
                ids[-5 * width:] == ids[-width:] * 5
                for width in range(6, min(32, len(ids) // 5) + 1)
            )
            return input_ids.new_tensor([self.triggered], dtype=torch.bool)

    return StoppingCriteriaList([RepetitionStop()])


class Reader:
    """Load once per process. The HTTP service serializes access on CPU."""

    def __init__(self):
        self._engine = None

    def unload(self):
        self._engine = None

    @staticmethod
    def _load():
        check_model()
        try:
            import torch
            from transformers import PaddleOCRVLForConditionalGeneration, PaddleOCRVLProcessor

            torch.set_num_threads(min(5, os.cpu_count() or 1))
            processor = PaddleOCRVLProcessor.from_pretrained(
                DIRECTORY, local_files_only=True, trust_remote_code=False, backend="pil"
            )
            model = PaddleOCRVLForConditionalGeneration.from_pretrained(
                DIRECTORY, local_files_only=True, use_safetensors=True, dtype=torch.float32
            ).eval()
            return torch, processor, model
        except (ImportError, OSError, RuntimeError, ValueError, TypeError) as exc:
            raise ModelError("Cannot start the reader. Check the inference environment and free memory.") from exc

    def read(self, data: bytes, mode: str) -> dict:
        if mode not in PROMPTS:
            raise InputError("Choose text, section or formula mode.")
        image = decode_image(data)
        if self._engine is None:
            self._engine = self._load()
        torch, processor, model = self._engine
        messages = [{"role": "user", "content": [
            {"type": "image", "image": image}, {"type": "text", "text": PROMPTS[mode]},
        ]}]
        with torch.inference_mode():
            inputs = processor.apply_chat_template(
                messages, tokenize=True, add_generation_prompt=True, return_dict=True,
                return_tensors="pt", processor_kwargs={"images_kwargs": {"size": {"shortest_edge": 112896, "longest_edge": 501760}}},
            )
            prompt_length = inputs["input_ids"].shape[-1]
            limit = SECTION_TOKEN_LIMIT if mode == "section" else TOKEN_LIMIT
            options = {}
            if mode == "section":
                # The pinned snapshot disables caching. Reuse the image and
                # prefix states only inside this call, never across requests.
                options["use_cache"] = True
                options["stopping_criteria"] = _section_stopping(prompt_length, torch)
            output = model.generate(**inputs, max_new_tokens=limit, do_sample=False, **options)
            tokens = output[0, prompt_length:]
            result = processor.decode(tokens, skip_special_tokens=True).strip()
        if not result:
            raise InputError("No writing recognized. Crop one step and try again.")
        repeated = mode == "section" and options["stopping_criteria"][0].triggered
        return {"text": result, "truncated": len(tokens) >= limit or repeated}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--setup", action="store_true", help="Fetch and check the model, PDF reader and math preview")
    action.add_argument("--image", type=Path, help="Read a local JPEG or PNG into JSON")
    parser.add_argument("--mode", choices=PROMPTS, default="text")
    args = parser.parse_args()
    try:
        if args.setup:
            setup()
            setup_pdf()
            setup_preview()
        else:
            with args.image.open("rb") as f:
                data = f.read(MAX_BYTES + 1)
            print(json.dumps(Reader().read(data, args.mode), ensure_ascii=False))
    except (InputError, ModelError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
