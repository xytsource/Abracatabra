from __future__ import annotations

from PIL import Image

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QSlider, QVBoxLayout, QWidget
)

from .crop import CropSelection
from .i18n import translate


class CropCanvas(QWidget):
    panned = Signal(float, float)
    zoomed = Signal(int, float, float)

    def __init__(self, parent=None, language="en"):
        super().__init__(parent)
        self.image = QPixmap()
        self.last_position = None
        self.setMinimumSize(170, 170)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(translate(language, "Square crop. Drag to reposition; scroll to zoom."))

    def viewport(self):
        side = max(1, min(self.width(), self.height()) - 8)
        return QRect((self.width() - side) // 2, (self.height() - side) // 2, side, side)

    def set_image(self, image):
        rgba = image if image.mode == "RGBA" else image.convert("RGBA")
        pixels = rgba.tobytes()
        qimage = QImage(pixels, rgba.width, rgba.height, rgba.width * 4, QImage.Format.Format_RGBA8888)
        self.image = QPixmap.fromImage(qimage.copy())
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        rect = self.viewport()
        painter.save()
        painter.setClipRect(rect)
        cell = 12
        for y in range(rect.top(), rect.bottom() + 1, cell):
            for x in range(rect.left(), rect.right() + 1, cell):
                light = ((x - rect.left()) // cell + (y - rect.top()) // cell) % 2 == 0
                painter.fillRect(x, y, cell, cell, QColor("#DDD9E1" if light else "#A39EAB"))
        if not self.image.isNull():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            painter.drawPixmap(rect, self.image, self.image.rect())
        painter.restore()
        painter.setPen(QPen(QColor("#BC86FF"), 2))
        painter.drawRect(rect.adjusted(0, 0, -1, -1))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.viewport().contains(event.position().toPoint()):
            self.last_position = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.setFocus()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.last_position is not None and event.buttons() & Qt.MouseButton.LeftButton:
            delta = event.position() - self.last_position
            self.last_position = event.position()
            side = self.viewport().width()
            self.panned.emit(delta.x() / side, delta.y() / side)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.last_position is not None and event.button() == Qt.MouseButton.LeftButton:
            self.last_position = None
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        rect = self.viewport()
        point = event.position()
        if not rect.contains(point.toPoint()):
            event.ignore()
            return
        delta = event.angleDelta().y()
        if not delta:
            delta = event.pixelDelta().y()
        if delta:
            steps = max(1, round(abs(delta) / 120 * 5))
            self.zoomed.emit(steps if delta > 0 else -steps, (point.x() - rect.left()) / rect.width(), (point.y() - rect.top()) / rect.height())
            event.accept()
            return
        event.ignore()

    def keyPressEvent(self, event):
        directions = {
            Qt.Key.Key_Left: (0.02, 0.0),
            Qt.Key.Key_Right: (-0.02, 0.0),
            Qt.Key.Key_Up: (0.0, 0.02),
            Qt.Key.Key_Down: (0.0, -0.02),
        }
        if event.key() in directions:
            self.panned.emit(*directions[event.key()])
            event.accept()
            return
        super().keyPressEvent(event)


class CropDialog(QDialog):
    def __init__(self, image: Image.Image, selection: CropSelection, parent=None, language="en"):
        super().__init__(parent)
        def tr(source):
            return translate(language, source)
        self.setObjectName("cropDialog")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setWindowTitle(tr("Crop image"))
        self.setModal(True)
        self.setMinimumSize(350, 400)
        screen = parent.screen() if parent is not None else self.screen()
        if screen is not None:
            available = screen.availableGeometry()
            self.resize(max(350, min(500, available.width() - 24)), max(400, min(590, available.height() - 24)))
        else:
            self.resize(500, 590)
        self.image = image
        self.selection = selection
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)
        title = QHBoxLayout()
        heading = QLabel(tr("Crop image"))
        heading.setObjectName("heading")
        title.addWidget(heading)
        title.addStretch()
        close = QPushButton("×")
        close.setObjectName("close")
        close.setFixedSize(32, 30)
        close.setAccessibleName(tr("Close crop editor"))
        close.clicked.connect(self.reject)
        title.addWidget(close)
        layout.addLayout(title)
        self.canvas = CropCanvas(self, language)
        self.canvas.panned.connect(self.pan)
        self.canvas.zoomed.connect(self.wheel_zoom)
        layout.addWidget(self.canvas, 1)
        hint = QLabel(tr("Drag to position · Scroll to zoom"))
        hint.setObjectName("muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)
        zoom_row = QHBoxLayout()
        zoom_row.addWidget(QLabel(tr("Zoom")))
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setAccessibleName(tr("Crop zoom"))
        self.slider.setRange(0, selection.slider_maximum)
        self.slider.setValue(selection.slider_value)
        self.slider.setEnabled(selection.slider_maximum > 0)
        self.slider.valueChanged.connect(self.slider_zoom)
        zoom_row.addWidget(self.slider, 1)
        self.zoom_label = QLabel("")
        self.zoom_label.setMinimumWidth(56)
        self.zoom_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        zoom_row.addWidget(self.zoom_label)
        layout.addLayout(zoom_row)
        self.crop_info = QLabel("")
        self.crop_info.setObjectName("summary")
        self.crop_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.crop_info)
        divider = QFrame()
        divider.setObjectName("separator")
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        controls = QHBoxLayout()
        reset = QPushButton(tr("Reset"))
        reset.clicked.connect(self.reset)
        controls.addWidget(reset)
        controls.addStretch()
        cancel = QPushButton(tr("Cancel"))
        cancel.clicked.connect(self.reject)
        controls.addWidget(cancel)
        apply = QPushButton(tr("Apply crop"))
        apply.setObjectName("cropApply")
        apply.setDefault(True)
        apply.clicked.connect(self.accept)
        controls.addWidget(apply)
        layout.addLayout(controls)
        self.render_timer = QTimer(self)
        self.render_timer.setSingleShot(True)
        self.render_timer.setInterval(25)
        self.render_timer.timeout.connect(self.render)
        self.finished.connect(self.render_timer.stop)
        self.render()

    def move_dialog(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.windowHandle():
            self.windowHandle().startSystemMove()

    def mousePressEvent(self, event):
        if event.position().y() <= 50 and self.childAt(event.position().toPoint()) is not self.canvas:
            self.move_dialog(event)
        super().mousePressEvent(event)

    def update_selection(self, selection):
        self.selection = selection
        self.zoom_label.setText(f"{round(selection.zoom * 100)}%")
        self.crop_info.setText(f"{selection.side} × {selection.side} px · 1:1")
        if not self.render_timer.isActive():
            self.render_timer.start()

    def render(self):
        self.zoom_label.setText(f"{round(self.selection.zoom * 100)}%")
        self.crop_info.setText(f"{self.selection.side} × {self.selection.side} px · 1:1")
        self.canvas.set_image(self.selection.draft(self.image))

    def pan(self, dx, dy):
        self.update_selection(self.selection.pan(dx, dy))

    def slider_zoom(self, value):
        self.update_selection(self.selection.set_slider(value))

    def wheel_zoom(self, steps, x, y):
        value = max(0, min(self.slider.maximum(), self.slider.value() + steps))
        self.slider.blockSignals(True)
        self.slider.setValue(value)
        self.slider.blockSignals(False)
        self.update_selection(self.selection.set_slider(value, (x, y)))

    def reset(self):
        self.slider.blockSignals(True)
        self.slider.setValue(0)
        self.slider.blockSignals(False)
        self.update_selection(CropSelection.centered(self.image.size))
