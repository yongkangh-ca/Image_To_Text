"""Draws the app icon: the corners of a scan frame around the letter T.

Example: uv run python tools/make_icon.py assets/app.ico
"create_shortcut.ps1" in this folder uses the icon for the Desktop shortcut.
"""

import sys

from PIL import Image, ImageDraw

# Drawn big and made smaller later, because that gives smooth edges
CANVAS_SIZE = 1024
ICON_SIZES = [(size, size) for size in (16, 24, 32, 48, 64, 128, 256)]

TOP_COLOR = (124, 58, 237)
BOTTOM_COLOR = (31, 95, 214)
BACKGROUND_EDGE = 40
BACKGROUND_ROUNDNESS = 220

# The frame corners and the letter use the same thick line, so they stay clear at 16 pixels
LINE_WIDTH = 84
FRAME_EDGE = 210
FRAME_CORNER_LENGTH = 170
LETTER_LEFT = 360
LETTER_TOP = 385
LETTER_BOTTOM = 680


def _make_background():
    gradient = Image.new("RGB", (1, 2))
    gradient.putpixel((0, 0), TOP_COLOR)
    gradient.putpixel((0, 1), BOTTOM_COLOR)
    gradient = gradient.resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.BILINEAR)
    shape = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 0)
    far_edge = CANVAS_SIZE - BACKGROUND_EDGE
    ImageDraw.Draw(shape).rounded_rectangle(
        (BACKGROUND_EDGE, BACKGROUND_EDGE, far_edge, far_edge), BACKGROUND_ROUNDNESS, fill=255
    )
    background = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    background.paste(gradient, mask=shape)
    return background


def _draw_round_line(drawing, points):
    """Draw connected lines with round ends and round corners."""
    drawing.line(points, fill="white", width=LINE_WIDTH)
    radius = LINE_WIDTH // 2
    for x, y in points:
        drawing.ellipse((x - radius, y - radius, x + radius, y + radius), fill="white")


def make_icon():
    icon = _make_background()
    drawing = ImageDraw.Draw(icon)
    near = FRAME_EDGE
    far = CANVAS_SIZE - FRAME_EDGE
    # Each frame corner: its place, and the direction to the middle of the icon
    for x, x_direction in ((near, 1), (far, -1)):
        for y, y_direction in ((near, 1), (far, -1)):
            side_end = (x, y + y_direction * FRAME_CORNER_LENGTH)
            top_end = (x + x_direction * FRAME_CORNER_LENGTH, y)
            _draw_round_line(drawing, [side_end, (x, y), top_end])
    middle = CANVAS_SIZE // 2
    _draw_round_line(drawing, [(LETTER_LEFT, LETTER_TOP), (CANVAS_SIZE - LETTER_LEFT, LETTER_TOP)])
    _draw_round_line(drawing, [(middle, LETTER_TOP), (middle, LETTER_BOTTOM)])
    return icon


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Say where to save it. Example: tools/make_icon.py assets/app.ico")
    make_icon().save(sys.argv[1], format="ICO", sizes=ICON_SIZES)
    print(f"Saved the icon as {sys.argv[1]}")
