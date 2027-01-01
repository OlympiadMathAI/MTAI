"""Offline reader tests. No weights, downloads or GPU are needed."""

from contextlib import nullcontext
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, Mock, patch

from mtai import handwriting as hw

try:
    from PIL import Image
except ImportError:
    Image = None


class ModelFiles(unittest.TestCase):
    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory())) / "reader"
        self.path = directory / "model.safetensors"
        self.data = b"local test fixture"
        self.expected = sha256(self.data).hexdigest()
        self.enterContext(patch.object(hw, "DIRECTORY", directory))
        self.enterContext(patch.object(hw, "DIGESTS", {self.path.name: self.expected}))
        self.open_url = self.enterContext(patch("urllib.request.urlopen"))
        self.enterContext(patch("builtins.print"))

    def test_setup_checks_missing_changed_and_cached_files(self):
        with self.assertRaises(hw.ModelError):
            hw.check_model()
        self.open_url.assert_not_called()
        self.open_url.return_value = BytesIO(self.data)
        hw.setup()
        self.assertEqual(self.path.read_bytes(), self.data)
        self.assertEqual(hw.digest(self.path), self.expected)
        hw.check_model()
        hw.setup()
        self.open_url.assert_called_once()
        self.assertEqual(self.open_url.call_args.args[0],
                         f"https://huggingface.co/{hw.MODEL}/resolve/{hw.REVISION}/{self.path.name}")
        self.path.write_bytes(b"changed")
        with self.assertRaises(hw.ModelError):
            hw.check_model()

    def test_bad_download_does_not_replace_existing_file(self):
        self.path.parent.mkdir()
        self.path.write_bytes(b"previous")
        self.open_url.return_value = BytesIO(b"incomplete")
        with self.assertRaises(hw.ModelError):
            hw.setup()
        self.assertEqual(self.path.read_bytes(), b"previous")


@unittest.skipIf(Image is None, "Optional Pillow tests require the inference environment")
class ImageInput(unittest.TestCase):
    @staticmethod
    def encoded(image, fmt="PNG", **options):
        with BytesIO() as stream:
            image.save(stream, format=fmt, **options)
            return stream.getvalue()

    def test_rejects_damaged_unsupported_blank_and_bad_dimensions(self):
        def sample(size):
            image = Image.new("RGB", size, "white")
            image.paste(0, (1, 1, 12, 12))
            return image

        image = sample((60, 40))
        blank = Image.new("RGB", image.size, "white")
        for data in (b"\x89PNG\r\n\x1a\nbroken", self.encoded(image, "BMP"), self.encoded(blank),
                     self.encoded(sample((19, 40))), self.encoded(sample((20, 620))),
                     self.encoded(image, save_all=True, append_images=[blank])):
            with self.subTest(size=len(data)), self.assertRaises(hw.InputError):
                hw.decode_image(data)
        with patch.object(hw, "MAX_PIXELS", 2399), self.assertRaises(hw.InputError):
            hw.decode_image(self.encoded(image))

    def test_exif_rotation_and_rgb_conversion(self):
        image = Image.new("L", (60, 40), 255)
        image.paste(0, (0, 0, 12, 12))
        exif = image.getexif()
        exif[274] = 6  # Rotate the upper left corner to the upper right.
        output = hw.decode_image(self.encoded(image, "JPEG", exif=exif.tobytes()))
        self.assertEqual((output.mode, output.size), ("RGB", (40, 60)))
        self.assertLess(output.getpixel((35, 5))[0], 30)
        self.assertGreater(output.getpixel((5, 5))[0], 220)

    def test_transparent_background_is_white_and_ink_survives(self):
        image = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
        image.putpixel((10, 10), (0, 0, 0, 255))
        output = hw.decode_image(self.encoded(image))
        self.assertEqual(output.getpixel((10, 10)), (0, 0, 0))
        self.assertEqual(output.getpixel((15, 15)), (255, 255, 255))


class Recognition(unittest.TestCase):
    def test_section_limits_and_repetition_leave_partial_text_for_review(self):
        torch, processor, model = Mock(), Mock(), Mock()
        torch.inference_mode.side_effect = nullcontext
        processor.apply_chat_template.return_value = {"input_ids": Mock(shape=(1, 100))}
        processor.decode.return_value = "partial OCR"
        transformers = Mock(StoppingCriteria=object, StoppingCriteriaList=list)

        def generate(*, input_ids, max_new_tokens, do_sample, stopping_criteria, use_cache):
            self.assertTrue(use_cache)
            self.assertEqual(max_new_tokens, 224)
            self.assertFalse(do_sample)
            output = MagicMock()
            output.__getitem__.return_value.tolist.return_value = tokens
            output.__getitem__.return_value.__len__.return_value = len(tokens)
            stopping_criteria[0](output, None)
            output.__getitem__.assert_called_once_with((0, slice(100, None)))
            return output

        model.generate.side_effect = generate
        with (patch.dict("sys.modules", transformers=transformers),
              patch.object(hw, "decode_image", return_value=object()),
              patch.object(hw.Reader, "_load", return_value=(torch, processor, model))):
            reader = hw.Reader()
            phrase = list(range(7))
            for tokens, truncated in [([5] * 24, True), ([5] * 23, False),
                                      ([1, 2] + phrase * 5, True), (phrase * 4, False),
                                      (list(range(224)), True), (list(range(223)), False)]:
                with self.subTest(tokens=len(tokens)):
                    self.assertEqual(reader.read(b"x", "section"), {"text": "partial OCR", "truncated": truncated})
            self.assertEqual(processor.apply_chat_template.call_args.args[0][0]["content"][1]["text"], "OCR:")

    def test_invalid_request_never_loads_weights(self):
        with patch.object(hw.Reader, "_load") as load, patch.object(hw, "MAX_BYTES", 4):
            reader = hw.Reader()
            for data, mode in [(b"", "text"), (b"abcde", "formula"), (b"abc", "solve")]:
                with self.assertRaises(hw.InputError):
                    reader.read(data, mode)
            load.assert_not_called()

    def test_remove_prompt_handle_empty_and_flag_limit(self):
        torch, processor, model = Mock(), Mock(), Mock()
        torch.inference_mode.side_effect = nullcontext
        processor.apply_chat_template.return_value = {"input_ids": Mock(shape=(1, 3))}
        output = MagicMock()
        output.__getitem__.side_effect = [[7, 8], [7, 8, 9, 10], [0]]
        model.generate.return_value = output
        processor.decode.side_effect = ["  x = 1\nso x > 0  ", r"\frac{a}{b}", "   "]
        with (patch.object(hw, "TOKEN_LIMIT", 4),
              patch.object(hw, "decode_image", return_value=object()),
              patch.object(hw.Reader, "_load", return_value=(torch, processor, model)) as load):
            reader = hw.Reader()
            self.assertEqual(reader.read(b"a", "text"), {"text": "x = 1\nso x > 0", "truncated": False})
            output.__getitem__.assert_called_once_with((0, slice(3, None)))
            processor.decode.assert_called_once_with([7, 8], skip_special_tokens=True)
            self.assertFalse(model.generate.call_args.kwargs["do_sample"])
            self.assertNotIn("stopping_criteria", model.generate.call_args.kwargs)
            self.assertEqual(model.generate.call_args.kwargs["max_new_tokens"], 4)
            self.assertEqual(reader.read(b"b", "formula"), {"text": r"\frac{a}{b}", "truncated": True})
            prompts = [call.args[0][0]["content"][1]["text"] for call in processor.apply_chat_template.call_args_list]
            self.assertEqual(prompts, ["OCR:", "Formula Recognition:"])
            with self.assertRaises(hw.InputError):
                reader.read(b"c", "text")
            load.assert_called_once()
