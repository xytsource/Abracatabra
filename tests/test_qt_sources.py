import hashlib
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from tools.qt_sources import (
    SOURCES, SourceArchive, attribution_references, checked_zip, collect_notices,
    download_source, is_notice, safe_member, verify_source,
)


class QtSourceTests(unittest.TestCase):
    def test_official_manifest(self):
        self.assertEqual(len(SOURCES), 3)
        for archive in SOURCES:
            self.assertEqual(len(archive.sha256), 64)
            int(archive.sha256, 16)
            self.assertTrue(archive.url.startswith("https://download.qt.io/"))
            self.assertGreater(archive.size, 0)

    def test_verify_cached_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "source.tar.xz"
            data = b"verified fixture"
            path.write_bytes(data)
            source = SourceArchive(path.name, "https://example.invalid/source", len(data), hashlib.sha256(data).hexdigest())
            with patch("tools.qt_sources.urlopen") as opener:
                self.assertEqual(download_source(root, source), path)
                opener.assert_not_called()
            path.write_bytes(b"corrupt fixture!")
            self.assertFalse(verify_source(path, source))

    def test_source_download_rejects_wrong_hash_and_preserves_old_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "source.tar.xz"
            path.write_bytes(b"old file")
            source = SourceArchive(path.name, "https://example.invalid/source", 3, hashlib.sha256(b"yes").hexdigest())
            class Response(io.BytesIO):
                def geturl(self):
                    return source.url
            with patch("tools.qt_sources.urlopen", return_value=Response(b"bad")):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    download_source(root, source)
            self.assertEqual(path.read_bytes(), b"old file")
            self.assertEqual(list(root.glob("*.part")), [])

    def test_notice_selection_and_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "fixture.tar.xz"
            files = {
                "qtbase/LICENSES/LGPL-3.0-only.txt": b"license fixture",
                "qtbase/src/corelib/qt_attribution.json": json.dumps([
                    {"LicenseFile": "legal-terms", "CopyrightFile": "../copyright-record"}
                ]).encode(),
                "qtbase/src/corelib/legal-terms": b"terms fixture",
                "qtbase/src/copyright-record": b"copyright fixture",
                "qtbase/src/corelib/licensecheck.cpp": b"not a notice",
                "qtbase/src/corelib/module.cpp": b"not a notice",
            }
            with tarfile.open(source, "w:xz") as tar:
                for name, content in files.items():
                    item = tarfile.TarInfo(name)
                    item.size = len(content)
                    tar.addfile(item, io.BytesIO(content))
            output = root / "notices.zip"
            with ZipFile(output, "w") as z:
                count, warnings = collect_notices(source, z)
            self.assertEqual(count, 4)
            self.assertEqual(warnings, [])
            with ZipFile(output) as z:
                self.assertEqual(z.read("fixture/qtbase/src/corelib/legal-terms"), b"terms fixture")
                self.assertFalse(any(name.endswith(".cpp") for name in z.namelist()))

    def test_attribution_cannot_escape_source(self):
        for path in ("/absolute", "../escape", "a/../file", "C:/file", "a\\..\\file"):
            with self.assertRaises(ValueError):
                safe_member(path)
        with self.assertRaises(ValueError):
            attribution_references("source/src/qt_attribution.json", b'{"LicenseFile":"../../other/file"}')
        self.assertFalse(is_notice("src/licenses/__init__.py"))

    def test_failed_zip_does_not_replace_previous(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "notice.zip"
            path.write_bytes(b"original")
            def fail(output):
                output.writestr("file", "fixture")
                raise ValueError("fixture error")
            from zipfile import ZIP_DEFLATED
            with self.assertRaisesRegex(ValueError, "fixture error"):
                checked_zip(path, fail, ZIP_DEFLATED)
            self.assertEqual(path.read_bytes(), b"original")
            self.assertEqual(list(Path(temp).iterdir()), [path])

    def test_complete_source_and_notices_bundle(self):
        from tools.qt_sources import prepare_qt_materials, file_hash
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cache = root / ".qt-sources"
            cache.mkdir()
            portable = root / "dist" / "Abracatabra"
            portable.mkdir(parents=True)
            (root / "QT_SOURCE_AND_REPLACEMENT.md").write_text("source instructions fixture")
            sources = []
            for num in range(3):
                name = f"source{num}.tar.xz"
                path = cache / name
                with tarfile.open(path, "w:xz") as tar:
                    data = b"license fixture"
                    entry = tarfile.TarInfo(f"source{num}/LICENSE")
                    entry.size = len(data)
                    tar.addfile(entry, io.BytesIO(data))
                sources.append(SourceArchive(name, f"https://example.invalid/{name}", path.stat().st_size, file_hash(path)))
            with patch("tools.qt_sources.SOURCES", tuple(sources)):
                output = prepare_qt_materials(root, portable)
            with ZipFile(output) as z:
                self.assertIsNone(z.testzip())
                for source in sources:
                    self.assertEqual(z.read(source.name), (cache / source.name).read_bytes())
                self.assertEqual(len(json.loads(z.read("SOURCE_MANIFEST.json"))["source_archives"]), 3)
            self.assertEqual(output.with_suffix(".zip.sha256").read_text().split()[0], file_hash(output))
            notices = portable / "third_party_licenses/Qt-LGPLv3/Qt_6.12.1_UPSTREAM_NOTICES.zip"
            with ZipFile(notices) as z:
                self.assertEqual(sum(name.endswith("/LICENSE") for name in z.namelist()), 3)
                self.assertIn("NOTICE_SCAN.txt", z.namelist())

    def test_nonstandard_upstream_json_preserves_and_resolves_references(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "fixture.tar.xz"
            data = b'{"Copyright":"first line\nsecond line","LicenseFile":"custom-terms"}'
            with tarfile.open(source, "w:xz") as tar:
                for name, content in {
                    "qtbase/src/qt_attribution.json": data,
                    "qtbase/src/custom-terms": b"license fixture",
                }.items():
                    item = tarfile.TarInfo(name)
                    item.size = len(content)
                    tar.addfile(item, io.BytesIO(content))
            output = root / "notice.zip"
            with ZipFile(output, "w") as z:
                count, report = collect_notices(source, z)
            self.assertEqual(count, 2)
            self.assertEqual(len(report), 1)
            self.assertIn("Resolved literal control characters", report[0])
            with ZipFile(output) as z:
                self.assertEqual(z.read("fixture/qtbase/src/qt_attribution.json"), data)
                self.assertEqual(z.read("fixture/qtbase/src/custom-terms"), b"license fixture")
