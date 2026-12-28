"""Draws the app icon: a black letter on white, marked with a highlighter pen.

Example: uv run python tools/make_icon.py assets/image-to-text-white.ico
"create_shortcut.ps1" in this folder uses the icon for the Desktop shortcut.
"""

import sys

from PIL import Image, ImageDraw

# Drawn big and made smaller later, because that gives smooth edges
CANVAS_SIZE = 1024
ICON_SIZES = [(size, size) for size in (16, 24, 32, 48, 64, 128, 256)]

TILE_COLOR = "#ffffff"
# Keeps the white tile visible on a white background
TILE_EDGE_COLOR = "#cfcfcf"
# The same colors as in ui/style.css
MARKER_COLOR = "#ffe04a"
LETTER_COLOR = "#111111"

TILE_BOX = (32, 32, 992, 992)
TILE_ROUNDNESS = 210
TILE_EDGE_WIDTH = 20
# A little uneven, like a stroke made by hand
MARKER_SHAPE = [(130, 560), (888, 528), (900, 744), (140, 776)]
# The letter T: the top bar and the stem
LETTER_BOXES = [(256, 230, 768, 382), (432, 230, 592, 816)]


def make_icon():
    icon = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    drawing = ImageDraw.Draw(icon)
    drawing.rounded_rectangle(
        TILE_BOX, TILE_ROUNDNESS, fill=TILE_COLOR, outline=TILE_EDGE_COLOR, width=TILE_EDGE_WIDTH
    )
    drawing.polygon(MARKER_SHAPE, fill=MARKER_COLOR)
    for letter_box in LETTER_BOXES:
        drawing.rectangle(letter_box, fill=LETTER_COLOR)
    return icon


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Say where to save it. Example: tools/make_icon.py assets/image-to-text-white.ico")
    make_icon().save(sys.argv[1], format="ICO", sizes=ICON_SIZES)
    print(f"Saved the icon as {sys.argv[1]}")
