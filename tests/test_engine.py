import io
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

from abracatabra.engine import ConversionError, SIZES, ico_bytes, load_image, save_ico, square_preview
from abracatabra.sprites import ASSETS, MESSAGES, POSES, pose, wizard


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGBA", (120, 60), (100, 70, 220, 128))

    def test_all_resolutions_and_pixels(self):
        raw = ico_bytes(self.image)
        self.assertEqual(struct.unpack_from("<HHH", raw), (0, 1, 6))
        with Image.open(io.BytesIO(raw)) as ico:
            self.assertEqual(ico.ico.sizes(), {(n, n) for n in SIZES})
            for size in SIZES:
                frame = ico.ico.getimage((size, size)).convert("RGBA")
                self.assertEqual(frame.tobytes(), square_preview(self.image, size).tobytes())

    def test_directory_entries(self):
        raw = ico_bytes(self.image)
        offset_expected = 102
        for index, size in enumerate(SIZES):
            width, height, colors, reserved, planes, depth, length, offset = struct.unpack_from("<BBBBHHII", raw, 6 + index * 16)
            self.assertEqual((width or 256, height or 256), (size, size))
            self.assertEqual((colors, reserved, planes, depth), (0, 0, 1, 32))
            self.assertEqual(offset, offset_expected)
            self.assertEqual(raw[offset:offset+8], b"\x89PNG\r\n\x1a\n")
            offset_expected += length
        self.assertEqual(offset_expected, len(raw))

    def test_transparency_and_aspect(self):
        result = square_preview(self.image, 64)
        self.assertEqual(result.getbbox(), (0, 16, 64, 48))
        self.assertEqual(result.getpixel((0, 0)), (0, 0, 0, 0))
        self.assertEqual(result.getpixel((32, 32))[3], 128)
        result = square_preview(Image.new("RGB", (1, 20), "white"), 16)
        self.assertEqual(result.getbbox(), (7, 0, 8, 16))

    def test_custom_sizes(self):
        with Image.open(io.BytesIO(ico_bytes(self.image, [256, 16, 16]))) as ico:
            self.assertEqual(ico.ico.sizes(), {(256, 256), (16, 16)})

    def test_invalid_sizes(self):
        for sizes in ([], [12], [16, 1024], [16.0]):
            with self.assertRaises(ConversionError):
                ico_bytes(self.image, sizes)

    def test_supported_formats(self):
        with tempfile.TemporaryDirectory() as temp:
            for ext, fmt in (("png","PNG"), ("jpg","JPEG"), ("webp","WEBP"), ("bmp","BMP")):
                path = Path(temp) / f"test.{ext}"
                self.image.convert("RGB").save(path, fmt)
                loaded = load_image(path)
                self.assertEqual(loaded.mode, "RGBA")
                self.assertEqual(loaded.size, (120, 60))

    def test_exif_orientation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "orientation.jpg"
            image = Image.new("RGB", (20, 40))
            exif = image.getexif()
            exif[274] = 6
            image.save(path, exif=exif)
            self.assertEqual(load_image(path).size, (40, 20))

    def test_bad_file(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "bad.png"
            p.write_bytes(b"invalid")
            with self.assertRaises(ConversionError):
                load_image(p)
            with self.assertRaises(ConversionError):
                load_image(Path(temp) / "missing.png")

    def test_image_limits(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "small.png"
            self.image.save(p)
            with patch("abracatabra.engine.MAX_PIXELS", 20):
                with self.assertRaises(ConversionError):
                    load_image(p)
            with patch("abracatabra.engine.MAX_BYTES", 1):
                with self.assertRaises(ConversionError):
                    load_image(p)

    def test_unsupported_format(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "wrong.png"
            self.image.save(p, format="TIFF")
            with self.assertRaises(ConversionError):
                load_image(p)

    def test_unicode_output_and_existing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "hechizo ñ"
            saved = save_ico(self.image, target, [32])
            self.assertEqual(saved.suffix, ".ico")
            self.assertTrue(saved.is_file())
            save_ico(self.image, saved, [64])
            with Image.open(saved) as ico:
                self.assertEqual(ico.ico.sizes(), {(64, 64)})
            self.assertEqual(list(Path(temp).glob("*.tmp")), [])

    def test_failed_export_preserves_existing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "existing.ico"
            target.write_bytes(b"original")
            with patch("abracatabra.engine.os.replace", side_effect=PermissionError):
                with self.assertRaises(ConversionError):
                    save_ico(self.image, target)
            self.assertEqual(target.read_bytes(), b"original")
            self.assertEqual(list(Path(temp).glob("*.tmp")), [])

    def test_sprites(self):
        images = set()
        for state in ("idle", "loading", "loaded", "cast", "success", "error"):
            sprite = wizard(state, 0)
            self.assertEqual(sprite.mode, "RGBA")
            self.assertEqual(sprite.size, (256, 256))
            self.assertEqual(sprite.getpixel((0, 255))[3], 0)
            images.add(sprite.tobytes())
        self.assertGreaterEqual(len(images), 4)
        self.assertNotEqual(wizard("idle", 21).tobytes(), wizard("idle", 0).tobytes())

    def test_all_sprite_assets(self):
        variants = set()
        for name in POSES:
            with Image.open(ASSETS / f"{name}.png") as image:
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.size, (256, 256))
                self.assertEqual(image.getchannel("A").getextrema(), (0, 255))
                variants.add(image.tobytes())
        self.assertEqual(len(variants), 8)

    def test_animation_and_messages(self):
        for state in MESSAGES:
            for frame in range(36):
                self.assertIn(pose(state, frame), POSES)
        self.assertEqual(pose("cast", 0), "focus")
        self.assertEqual(pose("cast", 3), "cast")
        self.assertEqual(pose("error", 0), "error")
        self.assertEqual(pose("error", 20), "grumpy")

    def test_application_icon(self):
        with Image.open(ASSETS.parent / "icon.ico") as icon:
            self.assertEqual(icon.ico.sizes(), {(n, n) for n in SIZES})
            for size in SIZES:
                self.assertEqual(icon.ico.getimage((size, size)).mode, "RGBA")


if __name__ == "__main__":
    unittest.main()
