"""Makes a sample picture with text, to try the app or to test it.

Example: uv run python tools/make_sample_picture.py sample.png
The tests use the functions here too, so they know the right answers.
"""

import sys

from PIL import Image, ImageDraw, ImageFont

# Microsoft YaHei comes with Windows and has English and Chinese letters
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
FONT_SIZE = 36
LINE_HEIGHT = 90
MARGIN = 40
# As wide as a normal phone screenshot
PICTURE_WIDTH = 1080

# The Chinese sentence means "The weather is nice today"
CHINESE_LINE = "\u4eca\u5929\u5929\u6c14\u5f88\u597d"
SAMPLE_LINES = ["Hello from Image To Text", CHINESE_LINE, "Total: $19.99"]


def make_picture(lines):
    """Return a white picture with one row of black text for each line."""
    picture = Image.new("RGB", (PICTURE_WIDTH, LINE_HEIGHT * len(lines) + MARGIN), "white")
    drawing = ImageDraw.Draw(picture)
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    for line_index, line in enumerate(lines):
        drawing.text((MARGIN, MARGIN // 2 + line_index * LINE_HEIGHT), line, font=font, fill="black")
    return picture


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Say where to save it. Example: tools/make_sample_picture.py sample.png")
    make_picture(SAMPLE_LINES).save(sys.argv[1])
    print(f"Saved the sample picture as {sys.argv[1]}")
