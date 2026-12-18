import io
import unittest

from PIL import Image, ImageDraw

from abracatabra.crop import CropSelection
from abracatabra.engine import SIZES, ico_bytes, square_preview


class TestCrop(unittest.TestCase):
    def test_centered_landscape(self):
        crop = CropSelection.centered((1672, 941))
        left, top, right, bottom = crop.box()
        self.assertEqual((right - left, bottom - top), (941, 941))
        self.assertEqual(top, 0)
        self.assertLessEqual(abs((left + right) / 2 - 836), 0.5)

    def test_centered_portrait(self):
        crop = CropSelection.centered((100, 300))
        self.assertEqual(crop.box(), (0, 100, 100, 200))

    def test_square_default(self):
        crop = CropSelection.centered((256, 256))
        self.assertEqual(crop.box(), (0, 0, 256, 256))

    def test_horizontal_pan_clamps(self):
        crop = CropSelection.centered((1000, 500))
        self.assertEqual(crop.pan(100, 0).box(), (0, 0, 500, 500))
        self.assertEqual(crop.pan(-100, 0).box(), (500, 0, 1000, 500))

    def test_vertical_pan_clamps(self):
        crop = CropSelection.centered((500, 1000))
        self.assertEqual(crop.pan(0, 100).box(), (0, 0, 500, 500))
        self.assertEqual(crop.pan(0, -100).box(), (0, 500, 500, 1000))

    def test_centered_zoom(self):
        crop = CropSelection.centered((800, 400)).zoom_to(4)
        self.assertEqual(crop.box(), (350, 150, 450, 250))
        self.assertEqual(crop.side, 100)

    def test_cursor_anchored_zoom(self):
        crop = CropSelection.centered((1000, 1000))
        x, y = 0.25, 0.75
        before = (crop.box()[0] + x * crop.side, crop.box()[1] + y * crop.side)
        zoomed = crop.zoom_to(2, (x, y))
        after = (zoomed.box()[0] + x * zoomed.side, zoomed.box()[1] + y * zoomed.side)
        self.assertEqual(before, after)

    def test_zoom_limits(self):
        crop = CropSelection.centered((1672, 941))
        self.assertEqual(crop.zoom_to(1000).zoom, 16.0)
        self.assertEqual(crop.zoom_to(0).zoom, 1.0)
        self.assertEqual(crop.set_slider(100).zoom, 16.0)
        self.assertEqual(crop.set_slider(25).zoom, 2.0)

    def test_one_pixel_image(self):
        crop = CropSelection.centered((1, 300))
        self.assertEqual(crop.slider_maximum, 0)
        self.assertEqual(crop.zoom_to(16).side, 1)
        self.assertEqual(crop.pan(0, -1000).box(), (0, 299, 1, 300))

    def test_panning_after_zoom(self):
        crop = CropSelection.centered((200, 100)).zoom_to(2)
        self.assertEqual(crop.pan(-0.5, 0.5).box(), (100, 0, 150, 50))

    def test_repeated_pan_and_zoom_remain_inside_bounds(self):
        for size in ((1672, 941), (941, 1672), (300, 300), (1, 9), (3, 5)):
            crop = CropSelection.centered(size)
            for i in range(101):
                crop = crop.set_slider(i)
                crop = crop.pan((-1) ** i * 0.2, (-1) ** (i + 1) * 0.4)
                left, top, right, bottom = crop.box()
                self.assertGreaterEqual(left, 0)
                self.assertGreaterEqual(top, 0)
                self.assertLessEqual(right, size[0])
                self.assertLessEqual(bottom, size[1])
                self.assertEqual(right - left, bottom - top)
                self.assertGreater(right - left, 0)

    def test_crop_pixels_and_transparency(self):
        image = Image.new("RGBA", (120, 60), (0, 0, 0, 0))
        ImageDraw.Draw(image).rectangle((30, 15, 89, 44), fill=(180, 40, 160, 200))
        initial = image.tobytes()
        selection = CropSelection.centered(image.size).zoom_to(2)
        cropped = selection.extract(image)
        self.assertEqual(cropped.size, (30, 30))
        self.assertEqual(cropped.getpixel((0, 0)), (180, 40, 160, 200))
        self.assertEqual(image.tobytes(), initial)
        self.assertEqual(selection.draft(image).size, (448, 448))

    def test_export_matches_crop_preview_at_every_resolution(self):
        image = Image.new("RGBA", (320, 180), (15, 15, 15, 255))
        ImageDraw.Draw(image).ellipse((240, 60, 280, 100), fill=(220, 50, 90, 128))
        crop = CropSelection.centered(image.size).zoom_to(4).pan(-3, 0).extract(image)
        with Image.open(io.BytesIO(ico_bytes(crop, SIZES))) as ico:
            self.assertEqual(ico.ico.sizes(), {(size, size) for size in SIZES})
            for size in SIZES:
                self.assertEqual(ico.ico.getimage((size, size)).convert("RGBA").tobytes(), square_preview(crop, size).tobytes())

    def test_fit_unchanged(self):
        image = Image.new("RGBA", (120, 60), (40, 100, 200, 255))
        fit = square_preview(image, 64)
        crop = square_preview(CropSelection.centered(image.size).extract(image), 64)
        self.assertEqual(fit.getbbox(), (0, 16, 64, 48))
        self.assertEqual(crop.getbbox(), (0, 0, 64, 64))

    def test_invalid_source(self):
        selection = CropSelection.centered((120, 60))
        with self.assertRaises(ValueError):
            selection.extract(Image.new("RGBA", (60, 120)))
        with self.assertRaises(ValueError):
            CropSelection.centered((0, 120))


if __name__ == "__main__":
    unittest.main()
