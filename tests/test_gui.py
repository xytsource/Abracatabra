import os
import tempfile
import time
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    import PySide6
except ImportError:
    QT_AVAILABLE = False
else:
    QT_AVAILABLE = True
    from PySide6.QtCore import QEvent, QSettings, Qt
    from PySide6.QtWidgets import QApplication
    from abracatabra.crop import CropSelection
    from abracatabra.crop_dialog import CropDialog
    from abracatabra.engine import SIZES, square_preview
    from abracatabra.gui import Window


@unittest.skipUnless(QT_AVAILABLE, "PySide6 is not installed")
class TestGUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.settings_dir = tempfile.TemporaryDirectory()
        self.settings_path = Path(self.settings_dir.name) / "settings.ini"
        self.settings = QSettings(str(self.settings_path), QSettings.Format.IniFormat)
        self.window = Window(settings=self.settings)
        self.window.show()
        self.app.processEvents()

    def tearDown(self):
        self.window.pool.waitForDone(5000)
        self.app.processEvents()
        self.window.close()
        self.app.processEvents()
        self.settings.sync()
        self.settings_dir.cleanup()

    def test_initial_state(self):
        self.assertFalse(self.window.convert.isEnabled())
        self.assertEqual(self.window.selected_sizes(), (16, 32, 48, 64, 128, 256))
        self.assertEqual(self.window.summary.text(), "6 sizes  ·  1 ICO file")
        self.assertFalse(self.window.fit_button.isEnabled())
        self.assertFalse(self.window.crop_button.isEnabled())
        self.assertTrue(self.window.windowFlags() & Qt.WindowType.FramelessWindowHint)

    def test_load_and_selection(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.png"
            Image.new("RGBA", (100, 50), (10, 20, 30, 128)).save(path)
            self.window.import_image(str(path))
            deadline = time.monotonic() + 6
            while self.window.busy and time.monotonic() < deadline:
                self.app.processEvents()
                time.sleep(0.01)
            self.assertFalse(self.window.busy)
            self.assertTrue(self.window.convert.isEnabled())
            self.assertEqual(self.window.dimensions.full_text, "100 × 50 px")
            self.assertTrue(self.window.fit_button.isChecked())
            self.assertTrue(self.window.crop_button.isEnabled())
            for checkbox in self.window.checkboxes.values():
                checkbox.setChecked(False)
            self.assertFalse(self.window.convert.isEnabled())
            self.assertEqual(self.window.summary.text(), "Select at least one size")
            self.window.checkboxes[32].setChecked(True)
            self.assertTrue(self.window.convert.isEnabled())
            self.assertEqual(self.window.summary.text(), "1 size  ·  1 ICO file")

    def test_resize(self):
        self.window.resize(780, 590)
        self.app.processEvents()
        self.assertEqual(self.window.width(), 780)
        self.assertEqual(self.window.height(), 590)
        self.assertTrue(self.window.convert.isVisible())

    def test_crop_dialog_and_fit_switch(self):
        from PIL import Image
        image = Image.new("RGBA", (320, 180), (20, 40, 80, 255))
        selection = CropSelection.centered(image.size)
        dialog = CropDialog(image, selection, self.window)
        dialog.show()
        self.app.processEvents()
        dialog.slider.setValue(50)
        self.assertEqual(dialog.selection.zoom, 4)
        self.assertEqual(dialog.selection.side, 45)
        dialog.pan(-0.5, 0.5)
        selected = dialog.selection
        dialog.reset()
        self.assertEqual(dialog.selection, selection)
        dialog.reject()
        dialog.deleteLater()
        self.window.source = image
        self.window.output_image = image
        fit = square_preview(image, 256), {size: square_preview(image, size) for size in SIZES}
        self.window.fit_images = fit
        cropped = selected.extract(image)
        self.window.crop_loaded((selected, cropped, square_preview(cropped, 256), {size: square_preview(cropped, size) for size in SIZES}))
        self.assertTrue(self.window.crop_active)
        self.assertTrue(self.window.crop_button.isChecked())
        self.assertEqual(self.window.output_image.size, (45, 45))
        self.window.use_fit()
        self.assertFalse(self.window.crop_active)
        self.assertTrue(self.window.fit_button.isChecked())
        self.assertIs(self.window.output_image, image)
        self.assertEqual(self.window.crop_selection, selected)

    def test_language_switch_preserves_conversion_state(self):
        from PIL import Image
        source = Image.new("RGBA", (320, 180), (20, 40, 90, 255))
        self.window.loaded((source, "original.png", square_preview(source, 256), {size: square_preview(source, size) for size in SIZES}))
        selection = CropSelection.centered(source.size).zoom_to(2)
        cropped = selection.extract(source)
        self.window.crop_loaded((selection, cropped, square_preview(cropped, 256), {size: square_preview(cropped, size) for size in SIZES}))
        self.window.checkboxes[16].setChecked(False)
        selected = self.window.selected_sizes()
        self.window.titlebar.language_buttons["es"].click()
        self.assertEqual(self.window.language, "es")
        self.assertEqual(self.window.titlebar.language_buttons["es"].isChecked(), True)
        self.assertEqual(self.window.convert.text(), "Convertir a ICO")
        self.assertEqual(self.window.crop_button.text(), "Recortar")
        self.assertEqual(self.window.output_heading.text(), "Vista previa ICO")
        self.assertEqual(self.window.summary.text(), "5 tamaños  ·  1 archivo ICO")
        self.assertEqual(self.window.status.full_text, "Recorte aplicado")
        self.assertEqual(self.window.dimensions.full_text, "Recorte de 90 × 90 px")
        self.assertEqual(self.window.filename.full_text, "original.png")
        self.assertEqual(self.window.selected_sizes(), selected)
        self.assertIs(self.window.output_image, cropped)
        self.assertEqual(self.window.crop_selection, selection)
        self.window.set_status("Saved: {name}", "success", name="original.ico")
        self.assertEqual(self.window.status.full_text, "Guardado: original.ico")
        self.window.titlebar.language_buttons["en"].click()
        self.assertEqual(self.window.status.full_text, "Saved: original.ico")
        self.assertEqual(self.window.summary.text(), "5 sizes  ·  1 ICO file")
        self.assertIs(self.window.output_image, cropped)

    def test_language_persistence_and_crop_dialog(self):
        from PIL import Image
        self.window.set_language("es")
        self.settings.sync()
        other_settings = QSettings(str(self.settings_path), QSettings.Format.IniFormat)
        second = Window(settings=other_settings)
        try:
            self.assertEqual(second.language, "es")
            self.assertEqual(second.convert.text(), "Convertir a ICO")
            self.assertEqual(second.drop.heading.text(), "Arrastra tu imagen")
            self.assertEqual(second.status.full_text, "Listo")
            image = Image.new("RGBA", (320, 180))
            dialog = CropDialog(image, CropSelection.centered(image.size), second, language="es")
            try:
                self.assertEqual(dialog.windowTitle(), "Recortar imagen")
                self.assertEqual(dialog.slider.accessibleName(), "Zoom del recorte")
            finally:
                dialog.reject()
                dialog.deleteLater()
        finally:
            second.close()
            second.deleteLater()
            self.app.processEvents()

    def test_language_switch_titlebar_alignment(self):
        for width in (710, 880, 1200):
            self.window.resize(width, 660)
            self.app.processEvents()
            bar = self.window.titlebar
            switch = bar.language_switch
            self.assertEqual((switch.width(), switch.height()), (72, 32))
            self.assertLessEqual(abs(switch.geometry().center().y() - bar.rect().center().y()), 2)
            self.assertGreater(switch.geometry().top(), 2)
            self.assertLess(switch.geometry().bottom(), bar.height() - 3)
            for button in bar.window_buttons.values():
                self.assertLessEqual(abs(button.geometry().center().y() - switch.geometry().center().y()), 2)
                self.assertGreater(button.geometry().left(), switch.geometry().right())
            for button in bar.language_buttons.values():
                self.assertTrue(switch.rect().contains(button.geometry()))

    def test_existing_output_confirmation(self):
        from unittest.mock import patch
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "source.png"
            target = Path(directory) / "existing.ico"
            source = Image.new("RGBA", (100, 50), (10, 20, 30, 128))
            source.save(source_path)
            target.write_bytes(b"keep until confirmed")
            self.window.loaded((source, str(source_path), square_preview(source, 256), {size: square_preview(source, size) for size in SIZES}))
            with patch("abracatabra.gui.QFileDialog.getSaveFileName", return_value=(str(target), "")):
                with patch.object(self.window, "confirm_replace", return_value=False) as confirm:
                    self.window.export_image()
                    confirm.assert_called_once_with(target.name)
                    self.assertEqual(target.read_bytes(), b"keep until confirmed")
                    self.assertFalse(self.window.busy)
                with patch.object(self.window, "confirm_replace", return_value=True):
                    self.window.export_image()
                    deadline = time.monotonic() + 6
                    while self.window.busy and time.monotonic() < deadline:
                        self.app.processEvents()
                        time.sleep(0.01)
                    self.assertFalse(self.window.busy)
                    with Image.open(target) as ico:
                        self.assertEqual(ico.ico.sizes(), {(n, n) for n in SIZES})

    def test_modal_editor_isolated_from_parent_resize_filter(self):
        from PIL import Image
        image = Image.new("RGBA", (320, 180))
        dialog = CropDialog(image, CropSelection.centered(image.size), self.window)
        try:
            dialog.show()
            self.app.processEvents()
            self.assertIs(dialog.canvas.window(), dialog)
            event = QEvent(QEvent.Type.MouseMove)
            self.assertFalse(self.window.eventFilter(dialog.canvas, event))
        finally:
            dialog.reject()
            dialog.deleteLater()
