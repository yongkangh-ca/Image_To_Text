"""The functions that the page (ui/python_calls.js) can call in Python."""

import base64

from image_to_text import text_reader
from image_to_text.errors import ImageToTextError
from image_to_text.picture_opener import open_picture


class PageBridge:
    def recognize_picture(self, base64_picture):
        """Return {"text": ...}, or {"error": ...} with a message for the user.

        The page can only send text to Python, so the picture file comes as
        base64 (a way to write any file as letters and numbers).
        """
        try:
            picture_pixels = open_picture(base64.b64decode(base64_picture))
        except ImageToTextError as problem:
            return {"error": str(problem)}
        return {"text": text_reader.read_text(picture_pixels)}
