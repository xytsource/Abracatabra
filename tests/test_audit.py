import ast
import io
import random
import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

from PIL import Image, PngImagePlugin

from abracatabra.engine import ConversionError, SIZES, ico_bytes, load_image, save_ico
from tools.package_release import archive_directory, safe_component, sha256_file
from tools import package_release
from zipfile import ZipFile


class TestInputSafety(unittest.TestCase):
    def test_directory_not_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ConversionError):
                load_image(temp)

    def test_decoder_allowlist(self):
        with tempfile.TemporaryDirectory() as temp:
            sample = Path(temp) / "sample.png"
            Image.new("RGB", (5, 5)).save(sample)
            with patch("abracatabra.engine.Image.open", wraps=Image.open) as opened:
                load_image(sample)
                self.assertEqual(set(opened.call_args.kwargs["formats"]), {"PNG", "JPEG", "WEBP", "BMP"})

    def test_pixel_limit_checked_before_decode(self):
        def chunk(name, data):
            return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data) & 0xffffffff)
        raw = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8001, 4000, 8, 6, 0, 0, 0))
        raw += chunk(b"IDAT", zlib.compress(b"\0")) + chunk(b"IEND", b"")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "oversized.png"
            path.write_bytes(raw)
            with self.assertRaisesRegex(ConversionError, "32 megapixel limit"):
                load_image(path)

    def test_malformed_data(self):
        rng = random.Random(42)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.png"
            for _ in range(60):
                path.write_bytes(rng.randbytes(rng.randint(0, 1024)))
                with self.assertRaises(ConversionError):
                    load_image(path)

    def test_truncated_png(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "truncated.png"
            image = Image.effect_noise((100, 100), 80).convert("RGBA")
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            path.write_bytes(buffer.getvalue()[:64])
            with self.assertRaises(ConversionError):
                load_image(path)

    def test_palette_transparency(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "palette.png"
            image = Image.new("P", (10, 10), 0)
            image.putpalette([255, 0, 0, 0, 255, 0] + [0, 0, 0] * 254)
            image.putpixel((0, 0), 1)
            image.save(path, transparency=0)
            result = load_image(path)
            self.assertEqual(result.getpixel((0, 0)), (0, 255, 0, 255))
            self.assertEqual(result.getpixel((1, 1))[3], 0)

    def test_animated_webp_first_frame(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "animated.webp"
            first = Image.new("RGB", (20, 20), (255, 0, 0))
            second = Image.new("RGB", (20, 20), (0, 0, 255))
            first.save(path, format="WEBP", save_all=True, append_images=[second], duration=100, loop=0, lossless=True)
            self.assertEqual(load_image(path).getpixel((10, 10)), (255, 0, 0, 255))

    def test_source_metadata_not_in_ico(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "metadata.png"
            pnginfo = PngImagePlugin.PngInfo()
            pnginfo.add_text("description", "private-fixture-marker")
            Image.new("RGBA", (64, 64), (120, 50, 40, 255)).save(path, pnginfo=pnginfo)
            data = ico_bytes(load_image(path))
            self.assertNotIn(b"private-fixture-marker", data)
            for index, size in enumerate(SIZES):
                _, _, _, _, _, _, length, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * index)
                with Image.open(io.BytesIO(data[offset:offset+length])) as icon:
                    self.assertNotIn("description", icon.info)
                    self.assertEqual(icon.size, (size, size))

    def test_save_missing_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "missing" / "out.ico"
            with self.assertRaises(ConversionError):
                save_ico(Image.new("RGBA", (5, 5)), target)
            self.assertFalse(target.exists())

    def test_source_runtime_network_process_regression(self):
        package = Path(__file__).resolve().parents[1] / "abracatabra"
        prohibited = {"socket", "requests", "urllib", "http", "httpx", "ftplib", "subprocess", "pickle", "ctypes"}
        for filename in package.glob("*.py"):
            tree = ast.parse(filename.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules = [name.name for name in node.names]
                elif isinstance(node, ast.ImportFrom):
                    modules = [node.module or ""]
                else:
                    modules = []
                for module in modules:
                    self.assertNotIn(module.split(".")[0], prohibited, filename.name)
                    self.assertNotEqual(module, "PySide6.QtNetwork")
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        self.assertNotIn(node.func.id, {"eval", "exec", "__import__"}, filename.name)
                    elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "os":
                        self.assertNotIn(node.func.attr, {"system", "popen", "spawnl", "spawnv"}, filename.name)


class TestPackaging(unittest.TestCase):
    def test_verified_zip_and_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Abracatabra"
            source.mkdir()
            (source / "Abracatabra.exe").write_bytes(b"test fixture only")
            (source / ".hidden").write_text("included")
            output = base / "portable.zip"
            digest = archive_directory(source, output)
            self.assertEqual(digest, sha256_file(output))
            with ZipFile(output) as zipfile:
                self.assertIsNone(zipfile.testzip())
                self.assertEqual(zipfile.read("Abracatabra/Abracatabra.exe"), b"test fixture only")
                self.assertIn("Abracatabra/.hidden", zipfile.namelist())

    def test_archive_must_be_outside_source(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            with self.assertRaises(ValueError):
                archive_directory(source, source / "bad.zip")

    def test_failed_archive_does_not_replace_previous(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "source"
            source.mkdir()
            (source / "file.txt").write_text("fixture")
            output = base / "portable.zip"
            output.write_bytes(b"original")
            with patch("tools.package_release.os.replace", side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    archive_directory(source, output)
            self.assertEqual(output.read_bytes(), b"original")
            self.assertEqual(list(base.glob(".abracatabra-*")), [])

    def test_safe_metadata_path(self):
        self.assertEqual(safe_component("../.."), "_")
        self.assertEqual(safe_component("CON"), "_CON")
        self.assertLessEqual(len(safe_component("a" * 500)), 120)


    def test_license_documents_and_version(self):
        from abracatabra import __version__
        source = Path(__file__).resolve().parents[1]
        self.assertEqual(__version__, "1.0.4")
        for document in ("LICENSE", "NOTICE", "README.md", "THIRD_PARTY_NOTICES.md",
                         "DISTRIBUTION_CHECKLIST.md", "QT_SOURCE_AND_REPLACEMENT.md", "RELEASE_NOTES.md"):
            text = (source / document).read_text(encoding="utf-8")
            self.assertRegex(text, r"(?i)MIT(?:[ -]licen[cs]e)?", document)
            self.assertNotIn("XYTSOURCE Free Use License 1.0", text, document)
            self.assertNotIn("SPDX-License-Identifier: PolyForm", text, document)
        license_text = (source / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(license_text.startswith("MIT License\n\nCopyright (c) 2026 XYTSOURCE"))
        self.assertIn("sublicense, and/or sell", license_text)
        self.assertIn("The above copyright notice and this permission notice", license_text)
        self.assertIn("SPDX-License-Identifier: MIT", (source / "NOTICE").read_text(encoding="utf-8"))
        self.assertIn("Licencia MIT", (source / "LICENSE_ES.md").read_text(encoding="utf-8"))
        self.assertIn("1.0.4", (source / "version_info.txt").read_text(encoding="utf-8"))
        self.assertIn("v1.0.4_Windows_x64.zip", (source / "BUILD_EXE.bat").read_text(encoding="utf-8"))

    def test_portable_release_includes_application_license(self):
        from contextlib import redirect_stdout
        from abracatabra import __version__
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            portable = root / "dist" / "Abracatabra"
            portable.mkdir(parents=True)
            (portable / "Abracatabra.exe").write_bytes(b"packaging fixture")
            documents = ("PORTABLE_README.md", "LICENSE", "LICENSE_ES.md", "NOTICE", "THIRD_PARTY_NOTICES.md", "DISTRIBUTION_CHECKLIST.md", "CHANGELOG.md", "QT_SOURCE_AND_REPLACEMENT.md")
            source = Path(__file__).resolve().parents[1]
            for document in documents:
                (root / document).write_bytes((source / document).read_bytes())
            with patch.object(package_release, "ROOT", root), patch.object(package_release, "copy_dependency_metadata"), patch.object(package_release, "inventory_qt_bundle", return_value=[]), patch.object(package_release, "inspect_native_bundle", return_value=[]), patch.object(package_release, "prepare_qt_materials", return_value=None), redirect_stdout(io.StringIO()):
                package_release.main()
            output = root / "dist" / f"Abracatabra_v{__version__}_Windows_x64.zip"
            with ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                for document in documents:
                    self.assertEqual(archive.read(f"Abracatabra/{document}"), (root / document).read_bytes())
                self.assertIn(b"MIT License", archive.read("Abracatabra/LICENSE"))
                self.assertIn(b"Copyright (c) 2026 XYTSOURCE", archive.read("Abracatabra/NOTICE"))
            checksum = output.with_suffix(output.suffix + ".sha256")
            self.assertEqual(checksum.read_text().split()[0], sha256_file(output))


if __name__ == "__main__":
    unittest.main()
