from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log2

from PIL import Image

MAX_ZOOM = 16.0


def clamp(value, lower, upper):
    return max(lower, min(upper, value))


@dataclass(frozen=True)
class CropSelection:
    width: int
    height: int
    center_x: float
    center_y: float
    zoom: float = 1.0

    def __post_init__(self):
        if self.width < 1 or self.height < 1:
            raise ValueError("Invalid source dimensions.")
        if not all(isfinite(v) for v in (self.center_x, self.center_y, self.zoom)):
            raise ValueError("Invalid crop coordinates.")
        zoom = clamp(self.zoom, 1.0, min(MAX_ZOOM, float(self.width), float(self.height)))
        side = max(1, round(min(self.width, self.height) / zoom))
        object.__setattr__(self, "zoom", zoom)
        object.__setattr__(self, "center_x", clamp(self.center_x, side / 2, self.width - side / 2))
        object.__setattr__(self, "center_y", clamp(self.center_y, side / 2, self.height - side / 2))

    @classmethod
    def centered(cls, size):
        width, height = size
        return cls(width, height, width / 2, height / 2)

    @property
    def side(self):
        return max(1, round(min(self.width, self.height) / self.zoom))

    @property
    def slider_maximum(self):
        return min(100, max(0, int(log2(min(self.width, self.height)) * 25)))

    @property
    def slider_value(self):
        return round(log2(self.zoom) * 25)

    def box(self):
        side = self.side
        left = clamp(round(self.center_x - side / 2), 0, self.width - side)
        top = clamp(round(self.center_y - side / 2), 0, self.height - side)
        return left, top, left + side, top + side

    def pan(self, fraction_x, fraction_y):
        return CropSelection(
            self.width,
            self.height,
            self.center_x - fraction_x * self.side,
            self.center_y - fraction_y * self.side,
            self.zoom,
        )

    def zoom_to(self, zoom, anchor=(0.5, 0.5)):
        zoom = clamp(zoom, 1.0, min(MAX_ZOOM, float(self.width), float(self.height)))
        ax = clamp(anchor[0], 0.0, 1.0) - 0.5
        ay = clamp(anchor[1], 0.0, 1.0) - 0.5
        new_side = max(1, round(min(self.width, self.height) / zoom))
        return CropSelection(
            self.width,
            self.height,
            self.center_x + ax * (self.side - new_side),
            self.center_y + ay * (self.side - new_side),
            zoom,
        )

    def set_slider(self, value, anchor=(0.5, 0.5)):
        return self.zoom_to(2.0 ** (clamp(value, 0, self.slider_maximum) / 25), anchor)

    def extract(self, image: Image.Image) -> Image.Image:
        if image.size != (self.width, self.height):
            raise ValueError("Crop dimensions do not match the source image.")
        return image.crop(self.box())

    def draft(self, image: Image.Image, size=448) -> Image.Image:
        if image.size != (self.width, self.height):
            raise ValueError("Crop dimensions do not match the source image.")
        if size < 1:
            raise ValueError("Invalid preview size.")
        return image.resize((size, size), Image.Resampling.BILINEAR, box=self.box())
