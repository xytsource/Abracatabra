from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from .crop import CropSelection
from .engine import SIZES, load_image, save_ico, square_preview
from .sprites import POSES


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    from PySide6.QtCore import QSettings
    from PySide6.QtWidgets import QApplication
    from .gui import ASSETS, STYLE, Window
    app = QApplication.instance() or QApplication(["Abracatabra"])
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE.replace("CHECK_PATH", (ASSETS / "check.svg").as_posix()))
    window = None
    try:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            settings = QSettings(str(base / "settings.ini"), QSettings.Format.IniFormat)
            window = Window(settings=settings)
            window.show()
            app.processEvents()
            require(not window.windowIcon().isNull(), "Application icon is missing.")
            require(all(not window.mascot_frames[name].isNull() for name in POSES), "Wizard assets are missing.")
            require(window.titlebar.language_switch.size().width() == 72, "Language switch size is incorrect.")
            require(not window.grab().isNull(), "Unable to render application window.")
            if getattr(sys, "frozen", False):
                import hashlib
                import importlib.util
                require(importlib.util.find_spec("_ssl") is None, "Unexpected frozen SSL module.")
                require(importlib.util.find_spec("_hashlib") is None, "Unexpected frozen OpenSSL hash module.")
                require(hashlib.sha256(b"abracatabra").digest_size == 32, "Hash fallback failed.")
            path = base / "sample ñ.png"
            image = Image.new("RGBA", (320, 180))
            ImageDraw.Draw(image).rectangle((100, 50, 219, 129), fill=(140, 66, 231, 180))
            image.save(path)
            source = load_image(path)
            for format_name in ("JPEG", "WEBP", "BMP"):
                fixture = base / f"sample.{format_name.lower()}"
                image.convert("RGB").save(fixture, format=format_name)
                require(load_image(fixture).size == (320, 180), f"Frozen decoder failed: {format_name}")
            original = square_preview(source, 256)
            window.loaded((source, str(path), original, {size: square_preview(source, size) for size in SIZES}))
            selection = CropSelection.centered(source.size).zoom_to(2)
            crop = selection.extract(source)
            window.crop_loaded((selection, crop, square_preview(crop, 256), {size: square_preview(crop, size) for size in SIZES}))
            window.set_language("es")
            require(window.convert.text() == "Convertir a ICO", "Spanish localization did not load.")
            require(window.output_image is crop, "Crop changed when switching language.")
            output = save_ico(window.output_image, base / "result.ico", window.selected_sizes())
            with Image.open(output) as ico:
                require(ico.ico.sizes() == {(size, size) for size in SIZES}, "Incorrect ICO sizes.")
                for size in SIZES:
                    require(
                        ico.ico.getimage((size, size)).convert("RGBA").tobytes() == square_preview(crop, size).tobytes(),
                        f"ICO pixels differ at {size} px."
                    )
            window.set_language("en")
            window.use_fit()
            require(window.output_image is source, "Fit did not restore original.")
            require(window.convert.text() == "Convert to ICO", "English localization did not load.")
            window.close()
            app.processEvents()
            window = None
        return 0
    except Exception as exc:
        if sys.stderr is not None:
            print(f"Self-test failed: {exc}", file=sys.stderr)
        return 1
    finally:
        if window is not None:
            window.close()
            app.processEvents()
