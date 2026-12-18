import ast
import string
import unittest
from pathlib import Path

from abracatabra.i18n import LANGUAGES, SPANISH, error_text, normalize_language, size_summary, translate
from abracatabra.sprites import MESSAGES


class TestLocalization(unittest.TestCase):
    def test_language_normalization(self):
        self.assertEqual(normalize_language("ES"), "es")
        self.assertEqual(normalize_language(" en "), "en")
        self.assertEqual(normalize_language(None), "en")
        self.assertEqual(normalize_language("fr"), "en")
        self.assertEqual(LANGUAGES, ("en", "es"))

    def test_size_summary(self):
        self.assertEqual(size_summary("en", 0), "Select at least one size")
        self.assertEqual(size_summary("en", 1), "1 size  ·  1 ICO file")
        self.assertEqual(size_summary("en", 6), "6 sizes  ·  1 ICO file")
        self.assertEqual(size_summary("es", 0), "Selecciona al menos un tamaño")
        self.assertEqual(size_summary("es", 1), "1 tamaño  ·  1 archivo ICO")
        self.assertEqual(size_summary("es", 6), "6 tamaños  ·  1 archivo ICO")

    def test_status_arguments_and_filename_safety(self):
        name = "icono ñ {test}.ico"
        self.assertEqual(translate("es", "Saved: {name}", name=name), f"Guardado: {name}")
        self.assertEqual(translate("en", "Saved: {name}", name=name), f"Saved: {name}")
        self.assertEqual(translate("es", "{side} × {side} px crop", side=90), "Recorte de 90 × 90 px")

    def test_placeholders_preserved(self):
        formatter = string.Formatter()
        for source, translated in SPANISH.items():
            original = sorted(name for _, name, _, _ in formatter.parse(source) if name is not None)
            replacement = sorted(name for _, name, _, _ in formatter.parse(translated) if name is not None)
            self.assertEqual(original, replacement, source)
            self.assertTrue(translated.strip())

    def test_mascot_messages(self):
        for state, source in MESSAGES.items():
            self.assertIn(source, SPANISH, state)
            self.assertEqual(translate("en", source), source)

    def test_error_translation_covers_engine_and_crop(self):
        root = Path(__file__).resolve().parents[1] / "abracatabra"
        for module in ("engine.py", "crop.py"):
            tree = ast.parse((root / module).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.args:
                    first = node.exc.args[0]
                    if isinstance(first, ast.Constant) and isinstance(first.value, str):
                        self.assertIn(first.value, SPANISH)
                        self.assertEqual(error_text("en", first.value), first.value)
        self.assertEqual(error_text("es", "Unknown OS error"), "Error inesperado.")
        self.assertEqual(error_text("en", "Unknown OS error"), "Unexpected error.")

    def test_ui_translation_keys(self):
        root = Path(__file__).resolve().parents[1] / "abracatabra"
        for filename in ("gui.py", "crop_dialog.py"):
            tree = ast.parse((root / filename).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                if isinstance(node.func, ast.Attribute) and node.func.attr == "text" and node.args:
                    first = node.args[0]
                elif isinstance(node.func, ast.Name) and node.func.id == "tr" and node.args:
                    first = node.args[0]
                elif isinstance(node.func, ast.Name) and node.func.id == "translate" and len(node.args) >= 2:
                    first = node.args[1]
                elif isinstance(node.func, ast.Attribute) and node.func.attr == "set_status" and node.args:
                    first = node.args[0]
                else:
                    continue
                candidates = [first]
                if isinstance(first, ast.IfExp):
                    candidates = [first.body, first.orelse]
                for part in candidates:
                    if isinstance(part, ast.Constant) and isinstance(part.value, str):
                        self.assertIn(part.value, SPANISH, f"{filename}: {part.value}")


if __name__ == "__main__":
    unittest.main()
