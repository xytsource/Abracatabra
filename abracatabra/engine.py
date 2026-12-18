from __future__ import annotations

import io
from contextlib import suppress
import os
import stat
import struct
import tempfile
from pathlib import Path
from PIL import Image, ImageOps, UnidentifiedImageError

SIZES = (16, 32, 48, 64, 128, 256)
FORMATS = {"PNG", "JPEG", "WEBP", "BMP"}
MAX_PIXELS = 32_000_000
MAX_BYTES = 64 * 1024 * 1024


class ConversionError(ValueError):
    pass


def load_image(path: str | Path) -> Image.Image:
    path = Path(path)
    try:
        if not path.is_file():
            raise ConversionError("Unable to open this image.")
        with path.open("rb") as handle:
            file_info = os.fstat(handle.fileno())
            if not stat.S_ISREG(file_info.st_mode):
                raise ConversionError("Unable to open this image.")
            if file_info.st_size > MAX_BYTES:
                raise ConversionError("Image exceeds the 64 MB limit.")
            with Image.open(handle, formats=tuple(sorted(FORMATS))) as image:
                if image.width * image.height > MAX_PIXELS:
                    raise ConversionError("Image exceeds the 32 megapixel limit.")
                image.seek(0)
                return ImageOps.exif_transpose(image).convert("RGBA")
    except ConversionError:
        raise
    except (OSError, ValueError, SyntaxError, OverflowError, Image.DecompressionBombError, UnidentifiedImageError) as exc:
        raise ConversionError("Unable to open this image.") from exc


def square_preview(image: Image.Image, size: int) -> Image.Image:
    if size <= 0:
        raise ConversionError("Invalid image size.")
    source = image if image.mode == "RGBA" else image.convert("RGBA")
    scale = min(size / source.width, size / source.height)
    dimensions = (
        min(size, max(1, round(source.width * scale))),
        min(size, max(1, round(source.height * scale))),
    )
    resized = source.resize(dimensions, Image.Resampling.LANCZOS)
    result = Image.new("RGBA", (size, size))
    result.paste(resized, ((size - resized.width) // 2, (size - resized.height) // 2))
    return result


def normalize_sizes(sizes) -> tuple[int, ...]:
    try:
        chosen = tuple(sizes)
    except TypeError as exc:
        raise ConversionError("Select at least one supported ICO size.") from exc
    if not chosen or any(type(size) is not int or size not in SIZES for size in chosen):
        raise ConversionError("Select at least one supported ICO size.")
    return tuple(sorted(set(chosen)))


def ico_bytes(image: Image.Image, sizes=SIZES) -> bytes:
    chosen = normalize_sizes(sizes)
    entries = []
    payload = bytearray()
    offset = 6 + 16 * len(chosen)
    for size in chosen:
        buffer = io.BytesIO()
        square_preview(image, size).save(buffer, format="PNG")
        data = buffer.getvalue()
        dimension = size % 256
        entries.append(struct.pack("<BBBBHHII", dimension, dimension, 0, 0, 1, 32, len(data), offset))
        payload.extend(data)
        offset += len(data)
    return struct.pack("<HHH", 0, 1, len(chosen)) + b"".join(entries) + payload


def save_ico(image: Image.Image, target: str | Path, sizes=SIZES) -> Path:
    target = Path(target)
    if target.suffix.lower() != ".ico":
        target = target.with_suffix(".ico")
    raw = ico_bytes(image, sizes)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".abracatabra-", suffix=".tmp", delete=False) as handle:
            temp_path = Path(handle.name)
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, target)
        return target
    except OSError as exc:
        raise ConversionError("Unable to save the ICO file. Check the destination and permissions.") from exc
    finally:
        if temp_path is not None:
            with suppress(OSError):
                temp_path.unlink(missing_ok=True)
