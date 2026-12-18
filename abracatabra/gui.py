from __future__ import annotations

import io
import sys
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QEvent, QObject, QRunnable, QSettings, Qt, QThreadPool, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QPushButton,
    QSizePolicy, QVBoxLayout, QWidget, QMessageBox
)

from .crop import CropSelection
from .crop_dialog import CropDialog
from .engine import SIZES, load_image, save_ico, square_preview
from .sprites import MESSAGES, POSES, pose
from .i18n import error_text, normalize_language, size_summary, translate

ASSETS = Path(__file__).parent / "assets"
BG = "#101015"
PANEL = "#16151D"
BORDER = "#35313F"
TEXT = "#F3F0F7"
MUTED = "#B4AABB"
PURPLE = "#8C42E7"
STYLE = """
QWidget { color: #F3F0F7; font-family: 'Segoe UI'; font-size: 13px; }
QWidget#window { background: #100F15; border: 1px solid #403849; border-radius: 8px; }
QFrame#panel { background: #16151D; border: 1px solid #35313F; border-radius: 9px; }
QFrame#titlebar { background: #111116; border-bottom: 1px solid #8C42E7; }
QFrame#statusbar { background: #111116; border-top: 1px solid #35313F; }
QLabel#heading { font-size: 20px; font-weight: 600; }
QLabel#brand { font-size: 23px; font-weight: 600; }
QLabel#muted { color: #B4AABB; }
QLabel#summary { color: #B8ADCA; font-size: 12px; font-weight: 500; }
QLabel#spell { color: #D9C1FF; font-size: 13px; font-weight: 600; }
QFrame#mascotCard { background: #1C1826; border-radius: 8px; border: 1px solid #3F324E; }
QLabel#filename { color: #B4AABB; font-size: 12px; }
QLabel#dimensions { color: #E0D8E8; font-size: 13px; font-weight: 600; }
QLabel#dropTitle { font-size: 19px; font-weight: 700; }
QFrame#drop { background: #191622; border: 2px dashed #AD73F0; border-radius: 12px; }
QFrame#drop[active="true"] { background: #2A1940; border: 2px solid #D5B4FF; }
QPushButton { background: #24202D; border: 1px solid #41364E; border-radius: 6px; padding: 7px 12px; }
QPushButton:hover { background: #332644; border-color: #AD73F0; }
QPushButton:pressed { background: #4C2875; }
QPushButton:disabled { color: #77717D; background: #201D27; border-color: #302B39; }
QPushButton#primary { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9147E8, stop:1 #7330D1); border: 1px solid #A365F0; font-size: 18px; font-weight: 700; padding: 12px; }
QPushButton#primary:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #AA63F5, stop:1 #8842E4); }
QPushButton#primary:pressed { background: #7133C2; }
QPushButton#primary:disabled { background: #38264D; color: #9786AC; border-color: #453553; }
QPushButton#browse { color: #C6A0FF; font-size: 15px; font-weight: 600; background: transparent; border: none; padding: 3px 10px; }
QPushButton#browse:hover { color: white; text-decoration: underline; }
QPushButton#caption { border: none; border-radius: 4px; background: transparent; font-size: 20px; padding: 0; }
QPushButton#caption:hover { background: #302739; }
QPushButton#close:hover { background: #A12A43; }
QPushButton#close { border: none; border-radius: 4px; background: transparent; font-size: 20px; padding: 0; }
QCheckBox { spacing: 9px; font-weight: 600; }
QCheckBox::indicator { width: 19px; height: 19px; border-radius: 4px; border: 1px solid #64586F; background: #23202C; }
QCheckBox::indicator:checked { background: #8C42E7; border-color: #B985FA; image: url("CHECK_PATH"); }
QCheckBox::indicator:disabled { background: #26222C; border-color: #383140; }
QFrame#separator { background: #35313F; }
QFrame#languageSwitch { background: #1A1721; border: 1px solid #40334F; border-radius: 6px; }
QPushButton#language { background: transparent; color: #BAAFC9; border: none; border-radius: 4px; padding: 0; font-size: 11px; font-weight: 600; }
QPushButton#language:hover { background: #31263F; color: #FFFFFF; }
QPushButton#language:checked { background: #7137C1; color: #FFFFFF; }
QDialog#cropDialog { background: #16151D; border: 1px solid #7243A3; }
QPushButton#mode { min-height: 22px; padding: 3px 14px; font-size: 12px; }
QPushButton#mode:checked { background: #4A276E; color: #F3E8FF; border-color: #B985FA; }
QPushButton#mode:disabled { background: #211D29; color: #77717D; border-color: #34303D; }
QPushButton#cropApply { background: #8136D8; color: #FFFFFF; border-color: #A365F0; font-weight: 600; }
QPushButton#cropApply:hover { background: #984BF1; }
QSlider::groove:horizontal { height: 5px; background: #37313F; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #8C42E7; border-radius: 2px; }
QSlider::handle:horizontal { width: 15px; height: 15px; background: #CDAAFF; border: 1px solid #A365F0; border-radius: 7px; margin: -6px 0; }
"""


def pixmap(image: Image.Image) -> QPixmap:
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    result = QPixmap()
    result.loadFromData(buffer.getvalue(), "PNG")
    return result


def label(text="", name=None):
    result = QLabel(text)
    result.setTextFormat(Qt.TextFormat.PlainText)
    if name:
        result.setObjectName(name)
    return result


class ElidedLabel(QLabel):
    def __init__(self, text="", name=None):
        super().__init__()
        self.full_text = ""
        self.setTextFormat(Qt.TextFormat.PlainText)
        if name:
            self.setObjectName(name)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setText(text)

    def setText(self, text):
        self.full_text = text
        self.setToolTip(text)
        self.update_text()

    def update_text(self):
        available = max(0, self.contentsRect().width() - 4)
        super().setText(self.fontMetrics().elidedText(self.full_text, Qt.TextElideMode.ElideMiddle, available))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_text()


def separator():
    result = QFrame()
    result.setObjectName("separator")
    result.setFixedHeight(1)
    return result


class CheckerPreview(QWidget):
    def __init__(self, size, parent=None):
        super().__init__(parent)
        self.logical_size = size
        self.image = QPixmap()
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(24, 24)

    def set_image(self, image):
        self.image = pixmap(image) if image is not None else QPixmap()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        side = min(self.width(), self.height(), self.logical_size)
        left = (self.width() - side) // 2
        top = (self.height() - side) // 2
        cell = max(4, min(12, side // 8))
        for y in range(0, side, cell):
            for x in range(0, side, cell):
                color = "#DDDAE1" if (x // cell + y // cell) % 2 == 0 else "#A8A4AE"
                painter.fillRect(left + x, top + y, min(cell, side - x), min(cell, side - y), QColor(color))
        if not self.image.isNull():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, side < self.image.width())
            painter.drawPixmap(left, top, side, side, self.image)


class DropArea(QFrame):
    chosen = Signal()
    dropped = Signal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("drop")
        self.setAcceptDrops(True)
        self.setProperty("active", False)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(122)
        layout = QVBoxLayout(self)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow = label("⇧")
        arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow.setStyleSheet("color: #B985FA; font-size: 43px; font-weight: 700;")
        layout.addWidget(arrow)
        self.heading = label("Drop image here", "dropTitle")
        self.heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.heading)
        self.browse = QPushButton("Browse")
        self.browse.setObjectName("browse")
        self.browse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse.clicked.connect(self.chosen.emit)
        layout.addWidget(self.browse, alignment=Qt.AlignmentFlag.AlignCenter)

    def retranslate(self, language):
        self.heading.setText(translate(language, "Drop image here"))
        self.browse.setText(translate(language, "Browse"))

    def highlight(self, value):
        self.setProperty("active", value)
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls()
        if self.isEnabled() and len(urls) == 1 and urls[0].isLocalFile():
            self.highlight(True)
            event.acceptProposedAction()

    def dragLeaveEvent(self, event):
        self.highlight(False)

    def dropEvent(self, event):
        self.highlight(False)
        urls = event.mimeData().urls()
        if self.isEnabled() and len(urls) == 1 and urls[0].isLocalFile():
            event.acceptProposedAction()
            self.dropped.emit(urls[0].toLocalFile())


class JobSignals(QObject):
    result = Signal(object)
    error = Signal(str)


class Job(QRunnable):
    def __init__(self, function):
        super().__init__()
        self.function = function
        self.signals = JobSignals()

    @Slot()
    def run(self):
        try:
            value = self.function()
        except Exception as exc:
            self.signals.error.emit(str(exc) or "Unexpected error.")
        else:
            self.signals.result.emit(value)


class TitleBar(QFrame):
    def __init__(self, window):
        super().__init__()
        self.setObjectName("titlebar")
        self.setFixedHeight(57)
        self.host = window
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 0, 10, 0)
        image = QLabel()
        image.setPixmap(QPixmap(str(ASSETS / "icon.png")).scaled(33, 33, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation))
        image.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        title = label("Abracatabra", "brand")
        title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(image)
        layout.addWidget(title)
        layout.addStretch()
        self.language_switch = QFrame()
        self.language_switch.setObjectName("languageSwitch")
        self.language_switch.setFixedSize(72, 32)
        self.language_switch.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        group = QHBoxLayout(self.language_switch)
        group.setContentsMargins(4, 3, 4, 3)
        group.setSpacing(2)
        self.language_buttons = {}
        for code, title in (("en", "English"), ("es", "Español")):
            language_button = QPushButton(code.upper())
            language_button.setObjectName("language")
            language_button.setCheckable(True)
            language_button.setFixedSize(30, 24)
            language_button.setToolTip(title)
            language_button.setAccessibleName(title)
            language_button.setCursor(Qt.CursorShape.PointingHandCursor)
            language_button.clicked.connect(lambda _checked=False, code=code: self.host.set_language(code))
            group.addWidget(language_button, 0, Qt.AlignmentFlag.AlignVCenter)
            self.language_buttons[code] = language_button
        layout.addWidget(self.language_switch, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addSpacing(4)
        self.window_buttons = {}
        for glyph, name, tip, callback in [
            ("−", "caption", "Minimize", window.showMinimized),
            ("×", "close", "Close", window.close)
        ]:
            button = QPushButton(glyph)
            button.setObjectName(name)
            button.setFixedSize(38, 34)
            button.clicked.connect(callback)
            layout.addWidget(button, 0, Qt.AlignmentFlag.AlignVCenter)
            self.window_buttons[tip] = button

    def retranslate(self, language):
        for code, button in self.language_buttons.items():
            button.setChecked(code == language)
        for key, button in self.window_buttons.items():
            text = translate(language, key)
            button.setToolTip(text)
            button.setAccessibleName(text)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.host.windowHandle():
            self.host.windowHandle().startSystemMove()
            event.accept()


class Window(QWidget):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else QSettings("XYTSOURCE", "Abracatabra")
        self.language = normalize_language(self.settings.value("language", "en"))
        self.filename_key = "No image selected"
        self.status_key = "Ready"
        self.status_values = {}
        self.status_error_detail = None
        self.setObjectName("window")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowMinimizeButtonHint | Qt.WindowType.WindowSystemMenuHint)
        self.setWindowTitle("Abracatabra")
        self.setWindowIcon(QIcon(str(ASSETS / "icon.ico")))
        self.setMinimumSize(710, 590)
        self.resize(880, 660)
        self.setMouseTracking(True)
        self.source = None
        self.source_path = None
        self.output_image = None
        self.fit_images = None
        self.crop_selection = None
        self.crop_active = False
        self.state = "idle"
        self.frame = 0
        self.mascot_frames = {name: QPixmap(str(ASSETS / "wizard" / f"{name}.png")) for name in POSES}
        self.last_pose = None
        self.busy = False
        self.job = None
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self.previews = {}
        self.checkboxes = {}
        root = QVBoxLayout(self)
        root.setContentsMargins(5, 5, 5, 5)
        root.setSpacing(0)
        self.titlebar = TitleBar(self)
        root.addWidget(self.titlebar)
        body = QHBoxLayout()
        body.setContentsMargins(13, 14, 13, 14)
        body.setSpacing(14)
        body.addWidget(self.build_input(), 1)
        body.addWidget(self.build_output(), 1)
        root.addLayout(body, 1)
        status = QFrame()
        status.setObjectName("statusbar")
        status.setFixedHeight(36)
        footer = QHBoxLayout(status)
        footer.setContentsMargins(15, 0, 15, 0)
        self.status = ElidedLabel("Ready")
        footer.addWidget(self.status, 1)
        footer.addWidget(label("@xytsource", "muted"))
        root.addWidget(status)
        self.timer = QTimer(self)
        self.timer.setInterval(120)
        self.timer.timeout.connect(self.animate)
        self.timer.start()
        self.animate()
        self.retranslate()
        QApplication.instance().installEventFilter(self)

    def build_input(self):
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(8)
        self.drop = DropArea()
        self.drop.setMinimumHeight(108)
        self.drop.chosen.connect(self.browse)
        self.drop.dropped.connect(self.import_image)
        layout.addWidget(self.drop, 2)
        layout.addWidget(separator())
        self.original = CheckerPreview(225)
        self.original.setMinimumSize(110, 100)
        layout.addWidget(self.original, 3)
        self.filename = ElidedLabel("No image selected", "filename")
        self.filename.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.filename)
        options = QHBoxLayout()
        options.setSpacing(6)
        self.dimensions = ElidedLabel("", "dimensions")
        self.dimensions.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        options.addWidget(self.dimensions, 1)
        self.fit_button = QPushButton("Fit")
        self.fit_button.setObjectName("mode")
        self.fit_button.setCheckable(True)
        self.fit_button.setToolTip("Fit the entire image with transparent padding")
        self.fit_button.clicked.connect(self.use_fit)
        options.addWidget(self.fit_button)
        self.crop_button = QPushButton("Crop")
        self.crop_button.setObjectName("mode")
        self.crop_button.setCheckable(True)
        self.crop_button.setToolTip("Select a square area by moving and zooming the image")
        self.crop_button.clicked.connect(self.open_crop)
        options.addWidget(self.crop_button)
        layout.addLayout(options)
        mascot_card = QFrame()
        mascot_card.setObjectName("mascotCard")
        mascot_card.setFixedHeight(120)
        mascots = QHBoxLayout(mascot_card)
        mascots.setContentsMargins(4, 0, 14, 0)
        mascots.setSpacing(8)
        self.mascot = QLabel()
        self.mascot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mascot.setFixedSize(118, 118)
        self.mascot.setAccessibleName("Wizard cat")
        mascots.addWidget(self.mascot)
        self.spell = label(MESSAGES["idle"], "spell")
        self.spell.setWordWrap(True)
        self.spell.setMinimumWidth(0)
        self.spell.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        mascots.addWidget(self.spell, 1)
        layout.addWidget(mascot_card)
        return panel

    def build_output(self):
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(5)
        self.output_heading = label("ICO preview", "heading")
        layout.addWidget(self.output_heading)
        layout.addWidget(separator())
        for size in SIZES:
            row = QHBoxLayout()
            row.setSpacing(12)
            checkbox = QCheckBox(f"{size} px")
            checkbox.setChecked(True)
            checkbox.setFixedWidth(106)
            checkbox.stateChanged.connect(self.refresh_controls)
            self.checkboxes[size] = checkbox
            preview = CheckerPreview({16: 16, 32: 28, 48: 38, 64: 46, 128: 60, 256: 80}[size])
            preview.setMinimumHeight(26 if size < 64 else 35)
            preview.setMaximumHeight({16: 32, 32: 40, 48: 45, 64: 52, 128: 68, 256: 86}[size])
            row.addWidget(checkbox)
            row.addStretch(1)
            preview.setFixedWidth(88)
            row.addWidget(preview)
            row.addStretch(2)
            self.previews[size] = preview
            layout.addLayout(row, 1 if size < 128 else 2)
            layout.addWidget(separator())
        self.convert = QPushButton("Convert to ICO")
        self.convert.setObjectName("primary")
        self.convert.setMinimumHeight(50)
        self.convert.setCursor(Qt.CursorShape.PointingHandCursor)
        self.convert.clicked.connect(self.export_image)
        layout.addSpacing(5)
        layout.addWidget(self.convert)
        self.summary = label("6 sizes  ·  1 ICO file", "summary")
        self.summary.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.summary)
        return panel

    def text(self, source, **values):
        return translate(self.language, source, **values)

    def set_language(self, language):
        self.language = normalize_language(language)
        self.settings.setValue("language", self.language)
        self.settings.sync()
        self.retranslate()

    def retranslate(self):
        self.titlebar.retranslate(self.language)
        self.drop.retranslate(self.language)
        self.fit_button.setText(self.text("Fit"))
        self.fit_button.setToolTip(self.text("Fit the entire image with transparent padding"))
        self.crop_button.setText(self.text("Crop"))
        self.crop_button.setToolTip(self.text("Select a square area by moving and zooming the image"))
        self.mascot.setAccessibleName(self.text("Wizard cat"))
        self.output_heading.setText(self.text("ICO preview"))
        self.spell.setText(self.text(MESSAGES.get(self.state, MESSAGES["idle"])))
        self.sync_input_labels()
        self.render_status()
        self.refresh_controls()

    def sync_input_labels(self):
        if self.source is None:
            self.filename.setText(self.text(self.filename_key))
            self.dimensions.setText("")
            self.dimensions.setToolTip("")
            return
        if self.source_path is not None:
            self.filename.setText(Path(self.source_path).name)
        if self.crop_active and self.crop_selection is not None:
            self.dimensions.setText(self.text("{side} × {side} px crop", side=self.crop_selection.side))
            self.dimensions.setToolTip(self.text("Original: {width} × {height} px", width=self.source.width, height=self.source.height))
        else:
            self.dimensions.setText(f"{self.source.width} × {self.source.height} px")
            self.dimensions.setToolTip(self.text("Original image dimensions"))

    def render_status(self):
        if self.status_error_detail is not None:
            message = error_text(self.language, self.status_error_detail)
            self.status.setText(message)
            self.status.setToolTip(message + ("\n" + self.status_error_detail if message != self.status_error_detail else ""))
        else:
            self.status.setText(self.text(self.status_key, **self.status_values))

    def set_status(self, message, state, *, error_detail=None, **values):
        self.status_key = message
        self.status_values = values
        self.status_error_detail = error_detail
        self.render_status()
        self.state = state
        self.frame = 0
        self.spell.setText(self.text(MESSAGES.get(state, MESSAGES["idle"])))
        self.animate()

    def animate(self):
        current_pose = pose(self.state, self.frame)
        ratio = self.mascot.devicePixelRatioF()
        marker = (current_pose, ratio)
        if marker != self.last_pose:
            size = round(118 * ratio)
            sprite = self.mascot_frames[current_pose].scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            sprite.setDevicePixelRatio(ratio)
            self.mascot.setPixmap(sprite)
            self.last_pose = marker
        self.frame += 1
        if self.state in ("loaded", "success", "error") and self.frame >= 32:
            self.state = "idle"
            self.frame = 0
            self.spell.setText(self.text(MESSAGES["idle"]))

    def selected_sizes(self):
        return tuple(size for size, checkbox in self.checkboxes.items() if checkbox.isChecked())

    def refresh_controls(self, *_):
        if not hasattr(self, "convert"):
            return
        self.drop.setEnabled(not self.busy)
        for checkbox in self.checkboxes.values():
            checkbox.setEnabled(not self.busy)
        chosen = len(self.selected_sizes())
        self.convert.setEnabled(not self.busy and self.source is not None and bool(chosen))
        if hasattr(self, "summary"):
            self.summary.setText(size_summary(self.language, chosen))
        self.convert.setText(self.text("Casting spell…" if self.busy and self.state == "cast" else "Convert to ICO"))
        editable = not self.busy and self.source is not None
        self.fit_button.setEnabled(editable)
        self.crop_button.setEnabled(editable)
        self.fit_button.setChecked(self.source is not None and not self.crop_active)
        self.crop_button.setChecked(self.source is not None and self.crop_active)

    def browse(self):
        path, _ = QFileDialog.getOpenFileName(self, self.text("Choose an image"), "", self.text("Images (*.png *.jpg *.jpeg *.webp *.bmp);;All files (*)"))
        if path:
            self.import_image(path)

    def launch(self, function, success):
        self.busy = True
        self.refresh_controls()
        self.job = Job(function)
        self.job.signals.result.connect(success, Qt.ConnectionType.QueuedConnection)
        self.job.signals.error.connect(self.failed, Qt.ConnectionType.QueuedConnection)
        self.pool.start(self.job)

    @Slot(str)
    def import_image(self, path):
        if self.busy:
            return
        self.source = None
        self.source_path = None
        self.output_image = None
        self.fit_images = None
        self.crop_selection = None
        self.crop_active = False
        self.original.set_image(None)
        for preview in self.previews.values():
            preview.set_image(None)
        self.filename_key = "Loading image…"
        self.sync_input_labels()
        self.set_status("Loading image…", "loading")

        def prepare():
            image = load_image(path)
            return image, path, square_preview(image, 256), {size: square_preview(image, size) for size in SIZES}

        self.launch(prepare, self.loaded)

    def show_previews(self, original, previews):
        self.original.set_image(original)
        for size, image in previews.items():
            self.previews[size].set_image(image)

    @Slot(object)
    def loaded(self, result):
        self.source, self.source_path, original, previews = result
        self.output_image = self.source
        self.fit_images = (original, previews)
        self.crop_selection = CropSelection.centered(self.source.size)
        self.crop_active = False
        self.filename_key = "No image selected"
        self.sync_input_labels()
        self.show_previews(original, previews)
        self.busy = False
        self.refresh_controls()
        self.set_status("Image loaded", "loaded")

    def use_fit(self):
        if self.busy or self.source is None:
            self.refresh_controls()
            return
        self.output_image = self.source
        self.crop_active = False
        self.show_previews(*self.fit_images)
        self.sync_input_labels()
        self.refresh_controls()
        self.set_status("Fit: full image preserved", "loaded")

    def open_crop(self):
        if self.busy or self.source is None:
            self.refresh_controls()
            return
        dialog = CropDialog(self.source, self.crop_selection, self, language=self.language)
        accepted = dialog.exec() == CropDialog.DialogCode.Accepted
        selection = dialog.selection
        dialog.deleteLater()
        if not accepted:
            self.refresh_controls()
            return
        source = self.source

        def prepare_crop():
            cropped = selection.extract(source)
            return selection, cropped, square_preview(cropped, 256), {size: square_preview(cropped, size) for size in SIZES}

        self.set_status("Preparing crop…", "loading")
        self.launch(prepare_crop, self.crop_loaded)

    @Slot(object)
    def crop_loaded(self, result):
        selection, cropped, original, previews = result
        self.crop_selection = selection
        self.crop_active = True
        self.output_image = cropped
        self.show_previews(original, previews)
        self.sync_input_labels()
        self.busy = False
        self.refresh_controls()
        self.set_status("Crop applied", "loaded")

    @Slot(str)
    def failed(self, message):
        self.busy = False
        if self.source is None:
            self.output_image = None
            self.fit_images = None
            self.filename_key = "No image selected"
            self.sync_input_labels()
        self.refresh_controls()
        self.set_status("Unexpected error.", "error", error_detail=message)

    def export_image(self):
        if self.busy or self.source is None or not self.selected_sizes():
            return
        target, _ = QFileDialog.getSaveFileName(
            self, self.text("Save ICO"), str(Path(self.source_path).with_suffix(".ico")),
            self.text("Windows icon (*.ico)"), options=QFileDialog.Option.DontConfirmOverwrite
        )
        if not target:
            return
        try:
            target = Path(target)
            if target.suffix.lower() != ".ico":
                target = target.with_suffix(".ico")
            if target.resolve() == Path(self.source_path).resolve():
                self.set_status("Choose a different output file.", "error")
                return
            if target.exists() and not self.confirm_replace(target.name):
                return
        except (OSError, ValueError):
            self.set_status("Unable to save the ICO file. Check the destination and permissions.", "error")
            return
        image = self.output_image
        sizes = self.selected_sizes()
        self.set_status("Casting a spell…", "cast")
        self.busy = True
        self.refresh_controls()
        QTimer.singleShot(600, lambda: self.launch(lambda: save_ico(image, target, sizes), self.exported))

    @Slot(object)
    def exported(self, path):
        self.busy = False
        self.refresh_controls()
        self.set_status("Saved: {name}", "success", name=path.name)

    def confirm_replace(self, name):
        dialog = QMessageBox(self)
        dialog.setIcon(QMessageBox.Icon.Question)
        dialog.setWindowTitle(self.text("Replace file?"))
        dialog.setTextFormat(Qt.TextFormat.PlainText)
        dialog.setText(self.text("Replace {name}?", name=name))
        yes = dialog.addButton(self.text("Yes"), QMessageBox.ButtonRole.YesRole)
        no = dialog.addButton(self.text("No"), QMessageBox.ButtonRole.NoRole)
        dialog.setDefaultButton(no)
        dialog.setEscapeButton(no)
        dialog.exec()
        return dialog.clickedButton() == yes

    def edges(self, point):
        edge = Qt.Edge(0)
        if point.x() <= 5:
            edge |= Qt.Edge.LeftEdge
        elif point.x() >= self.width() - 6:
            edge |= Qt.Edge.RightEdge
        if point.y() <= 5:
            edge |= Qt.Edge.TopEdge
        elif point.y() >= self.height() - 6:
            edge |= Qt.Edge.BottomEdge
        return edge

    def eventFilter(self, watched, event):
        if isinstance(watched, QWidget) and watched.window() is self:
            if event.type() in (QEvent.Type.MouseMove, QEvent.Type.MouseButtonPress):
                position = self.mapFromGlobal(event.globalPosition().toPoint())
                edge = self.edges(position)
                if edge:
                    horizontal = bool(edge & (Qt.Edge.LeftEdge | Qt.Edge.RightEdge))
                    vertical = bool(edge & (Qt.Edge.TopEdge | Qt.Edge.BottomEdge))
                    if horizontal and vertical:
                        cursor = Qt.CursorShape.SizeFDiagCursor if edge in (Qt.Edge.TopEdge | Qt.Edge.LeftEdge, Qt.Edge.BottomEdge | Qt.Edge.RightEdge) else Qt.CursorShape.SizeBDiagCursor
                    else:
                        cursor = Qt.CursorShape.SizeHorCursor if horizontal else Qt.CursorShape.SizeVerCursor
                    self.setCursor(cursor)
                    if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton and self.windowHandle():
                        if self.windowHandle().startSystemResize(edge):
                            return True
                else:
                    self.unsetCursor()
        return super().eventFilter(watched, event)

    def closeEvent(self, event):
        if self.busy:
            self.status_key = "Please wait until the current task finishes."
            self.status_values = {}
            self.status_error_detail = None
            self.render_status()
            event.ignore()
            return
        QApplication.instance().removeEventFilter(self)
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Abracatabra")
    app.setOrganizationName("XYTSOURCE")
    app.setWindowIcon(QIcon(str(ASSETS / "icon.ico")))
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE.replace("CHECK_PATH", (ASSETS / "check.svg").as_posix()))
    window = Window()
    window.show()
    return app.exec()
