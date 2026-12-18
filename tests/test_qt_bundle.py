import tempfile
import sys
import unittest
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from unittest.mock import patch

from tools.package_release import is_license_file
from tools.qt_bundle import keep_qt_entry, filter_toc, inventory_qt_bundle, validate_qt_environment, check_imports


class QtBundleTests(unittest.TestCase):
    def test_filter_uses_destination_paths(self):
        entries = [
            ("PySide6/Qt6Core.dll", "source1", "BINARY"),
            ("PySide6/plugins/platforms/qwindows.dll", "source2", "BINARY"),
            ("PySide6/plugins/platforminputcontexts/qtvirtualkeyboardplugin.dll", "source3", "BINARY"),
            ("PySide6/Qt6VirtualKeyboard.dll", "source4", "BINARY"),
            ("PySide6/Qt6Pdf.dll", "source5", "BINARY"),
        ]
        self.assertEqual(filter_toc(entries), entries[:2])

    def test_windows_path_and_case(self):
        self.assertTrue(keep_qt_entry(r"PySide6\Qt\plugins\imageformats\qsvg.dll"))
        self.assertFalse(keep_qt_entry(r"PYSIDE6\Qt6Qml.DLL"))
        self.assertFalse(keep_qt_entry(r"PySide6\qml\QtQuick\qmldir"))
        self.assertFalse(keep_qt_entry(r"PySide6\QtQuick.pyd"))
        self.assertTrue(keep_qt_entry(r"PySide6\QtCore.pyd"))
        self.assertTrue(keep_qt_entry("PIL/_imaging.pyd"))
        self.assertTrue(keep_qt_entry("abracatabra/assets/check.svg"))

    def test_required_plugins_retained(self):
        for part in ("platforms/qwindows.dll", "platforms/qoffscreen.dll",
                     "imageformats/qico.dll", "imageformats/qsvg.dll",
                     "iconengines/qsvgicon.dll"):
            self.assertTrue(keep_qt_entry(f"PySide6/plugins/{part}"))

    def test_inventory_pass_and_fail(self):
        paths = [
            "Qt6Core.dll", "Qt6Gui.dll", "Qt6Widgets.dll", "Qt6Svg.dll",
            "plugins/platforms/qwindows.dll", "plugins/platforms/qoffscreen.dll",
            "plugins/imageformats/qico.dll", "plugins/imageformats/qsvg.dll",
        ]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in paths:
                filename = root / "_internal/PySide6" / name
                filename.parent.mkdir(parents=True, exist_ok=True)
                filename.touch()
            self.assertEqual(len(inventory_qt_bundle(root)), len(paths))
            unwanted = root / "_internal/PySide6/Qt6VirtualKeyboard.dll"
            unwanted.touch()
            with self.assertRaisesRegex(ValueError, "Unexpected Qt bundle file"):
                inventory_qt_bundle(root)
            unwanted.unlink()
            (root / "_internal/PySide6/plugins/platforms/qwindows.dll").unlink()
            with self.assertRaisesRegex(ValueError, "Missing required Qt plugins"):
                inventory_qt_bundle(root)

    def test_metadata_gate(self):
        def distribution(name, version="6.12.1", license="LGPL-3.0-only OR GPL-3.0-only"):
            return SimpleNamespace(metadata={"Name": name, "License-Expression": license}, version=version)
        allowed = [distribution("PySide6_Essentials"), distribution("shiboken6")]
        with patch("tools.qt_bundle.metadata.distributions", return_value=allowed):
            self.assertEqual(validate_qt_environment()["pyside6-essentials"], "6.12.1")
        with patch("tools.qt_bundle.metadata.distributions", return_value=allowed + [distribution("PySide6_Addons")]):
            with self.assertRaisesRegex(ValueError, "Unexpected Qt package"):
                validate_qt_environment()
        with patch("tools.qt_bundle.metadata.distributions", return_value=[allowed[0], distribution("shiboken6", license="LicenseRef-Qt-Commercial")]):
            with self.assertRaisesRegex(ValueError, "LGPL metadata missing"):
                validate_qt_environment()
        with patch("tools.qt_bundle.metadata.distributions", return_value=[allowed[0], distribution("shiboken6", version="6.12.0")]):
            with self.assertRaisesRegex(ValueError, "matching versions"):
                validate_qt_environment()

    def test_license_inventory_keeps_text_only(self):
        for path in ("pillow.dist-info/licenses/LICENSE", "Qt.dist-info/licenses/LicenseRef-Qt-Commercial.txt",
                     "pkg.dist-info/COPYING.LESSER", "pip/_vendor/example/licenses/MIT.txt"):
            self.assertTrue(is_license_file(PurePosixPath(path)))
        for path in ("packaging/licenses/__init__.py", "packaging/licenses/__pycache__/abc.pyc",
                     "pkg.dist-info/licenses/example.dll", "../license.txt", "/licenses/LICENSE"):
            self.assertFalse(is_license_file(PurePosixPath(path)))

    def test_pe_import_validation(self):
        class FakePE:
            def __init__(self, source, fast_load):
                self.DIRECTORY_ENTRY_IMPORT = [SimpleNamespace(dll=b"Qt6Core.dll")]
                self.DIRECTORY_ENTRY_DELAY_IMPORT = [SimpleNamespace(dll=b"Qt6Svg.dll")]
            def parse_data_directories(self, directories):
                pass
            def close(self):
                pass
        fake = SimpleNamespace(PE=FakePE, DIRECTORY_ENTRY={
            "IMAGE_DIRECTORY_ENTRY_IMPORT": 1, "IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT": 13,
        })
        entries = [("PySide6/Qt6Core.dll", "Qt6Core.dll", "BINARY"),
                   ("PySide6/Qt6Svg.dll", "Qt6Svg.dll", "BINARY")]
        with patch.dict(sys.modules, {"pefile": fake}):
            check_imports(entries)
            with self.assertRaisesRegex(ValueError, "missing Qt library qt6svg.dll"):
                check_imports(entries[:1])

    def test_offline_native_allowlist(self):
        for filename in (
            "libssl-3.dll", "libcrypto-3.dll", "libssl-3-x64.dll", "libcrypto-3-x64.dll",
            "PySide6/Qt6Network.dll", "PySide6/Qt6OpenGL.dll", "PySide6/opengl32sw.dll",
            "_ssl.pyd", "_hashlib.pyd", "_hashlib.cp314-win_amd64.pyd",
            "VCRUNTIME140.dll", "PySide6/MSVCP140_1.dll",
        ):
            self.assertFalse(keep_qt_entry(filename), filename)
        self.assertTrue(keep_qt_entry("PIL/_imaging.cp314-win_amd64.pyd"))
        self.assertTrue(keep_qt_entry("python314.dll"))

    def test_disallow_openssl_import_even_if_present(self):
        class FakePE:
            def __init__(self, source, fast_load):
                self.DIRECTORY_ENTRY_IMPORT = [SimpleNamespace(dll=b"libcrypto-3.dll")]
            def parse_data_directories(self, directories):
                pass
            def close(self):
                pass
        fake = SimpleNamespace(PE=FakePE, DIRECTORY_ENTRY={
            "IMAGE_DIRECTORY_ENTRY_IMPORT": 1, "IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT": 13,
        })
        with patch.dict(sys.modules, {"pefile": fake}):
            with self.assertRaisesRegex(ValueError, "imports excluded native library"):
                check_imports([("module.pyd", "module.pyd", "BINARY"), ("libcrypto-3.dll", "libcrypto-3.dll", "BINARY")])

    def test_microsoft_runtime_import_remains_external(self):
        class FakePE:
            def __init__(self, source, fast_load):
                self.DIRECTORY_ENTRY_IMPORT = [SimpleNamespace(dll=b"VCRUNTIME140.dll")]
            def parse_data_directories(self, directories):
                pass
            def close(self):
                pass
        fake = SimpleNamespace(PE=FakePE, DIRECTORY_ENTRY={
            "IMAGE_DIRECTORY_ENTRY_IMPORT": 1, "IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT": 13,
        })
        with patch.dict(sys.modules, {"pefile": fake}):
            check_imports([("python314.dll", "python314.dll", "BINARY")])
