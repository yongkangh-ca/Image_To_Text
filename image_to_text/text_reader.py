"""Reads the text in a picture with OCR (software that reads pictures).

It uses RapidOCR. Its models come with the package, so this works without
internet, and the picture never leaves this computer.
"""

import threading

from image_to_text import config
from image_to_text.text_layout import TextPiece, join_pieces

_ocr_engine = None
# Two requests at once must not load or use the engine at the same time
_ocr_lock = threading.Lock()


def load_ocr_engine():
    """Load the OCR models. The first call takes a moment, later calls are free."""
    global _ocr_engine
    with _ocr_lock:
        if _ocr_engine is None:
            # Loading this package is slow. Doing it here lets the window open first.
            from rapidocr import RapidOCR

            _ocr_engine = RapidOCR(
                params={
                    "Global.log_level": "error",
                    # RapidOCR shrinks to 2000 pixels by itself, which makes long
                    # screenshots impossible to read. picture_opener.py limits the size.
                    "Global.max_side_len": config.MAX_LONG_SIDE_PIXELS,
                }
            )
    return _ocr_engine


def read_text(picture_pixels):
    """Return all text in the picture, one line per row. No text gives ''."""
    ocr_engine = load_ocr_engine()
    # RapidOCR expects blue, green, red. It also needs a real copy, not a reversed view.
    ocr_pixels = picture_pixels[:, :, ::-1].copy()
    with _ocr_lock:
        ocr_result = ocr_engine(ocr_pixels)
    # RapidOCR gives None, not an empty list, when there is no text
    if ocr_result.boxes is None or ocr_result.txts is None:
        return ""
    return join_pieces(
        [
            _make_text_piece(text.strip(), corners)
            for corners, text in zip(ocr_result.boxes, ocr_result.txts)
            if text.strip()
        ]
    )


def _make_text_piece(text, corners):
    """The corners are four (x, y) points around the text."""
    x_positions = corners[:, 0]
    y_positions = corners[:, 1]
    return TextPiece(
        text=text,
        left=float(x_positions.min()),
        top=float(y_positions.min()),
        bottom=float(y_positions.max()),
    )
