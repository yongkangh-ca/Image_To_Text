"""Turns a file from the page into pixels that text_reader.py can read.

Pictures stay in memory only. They are never written to disk.
"""

import io
import math

import numpy as np
from PIL import Image, ImageOps

from image_to_text import config
from image_to_text.errors import ImageToTextError

PIXELS_PER_MEGAPIXEL = 1_000_000


def open_picture(file_bytes):
    """Return the picture as height x width x 3 numbers (red, green, blue)."""
    try:
        picture = Image.open(io.BytesIO(file_bytes))
        _refuse_huge_picture(picture)
        # Phones save photos sideways, with a note (EXIF) on how to turn them
        picture = ImageOps.exif_transpose(picture)
        picture = _put_on_white(picture)
        return np.array(_shrink_big_picture(picture))
    except ImageToTextError:
        raise
    except Exception as problem:
        # Pillow raises many error types for broken or unknown files
        raise ImageToTextError(
            "This file could not be opened as a picture. Please use a JPG, PNG, WebP or BMP file."
        ) from problem


def _refuse_huge_picture(picture):
    megapixels = picture.width * picture.height / PIXELS_PER_MEGAPIXEL
    if megapixels > config.MAX_PICTURE_MEGAPIXELS:
        raise ImageToTextError(
            f"This picture has {megapixels:.0f} megapixels. The limit is "
            f"{config.MAX_PICTURE_MEGAPIXELS}. Please cut out the part with the text first."
        )


def _put_on_white(picture):
    """Replace see-through parts with white, or dark text on them could turn invisible."""
    has_transparency = "A" in picture.getbands() or "transparency" in picture.info
    if not has_transparency:
        return picture.convert("RGB")
    see_through_picture = picture.convert("RGBA")
    white = Image.new("RGBA", picture.size, "white")
    return Image.alpha_composite(white, see_through_picture).convert("RGB")


def _shrink_big_picture(picture):
    max_pixel_count = config.MAX_MEGAPIXELS_TO_READ * PIXELS_PER_MEGAPIXEL
    scale = min(
        1,
        config.MAX_SHORT_SIDE_PIXELS / min(picture.size),
        config.MAX_LONG_SIDE_PIXELS / max(picture.size),
        # The area shrinks with the square of the scale
        math.sqrt(max_pixel_count / (picture.width * picture.height)),
    )
    if scale == 1:
        return picture
    new_size = (max(1, round(picture.width * scale)), max(1, round(picture.height * scale)))
    return picture.resize(new_size, Image.Resampling.LANCZOS)
