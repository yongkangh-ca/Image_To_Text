"""Draws the app icon: a page with a letter that is marked with a highlighter pen.

Example: uv run python tools/make_icon.py assets/app.ico
"create_shortcut.ps1" in this folder uses the icon for the Desktop shortcut.
"""

import sys

from PIL import Image, ImageDraw

# Drawn big and made smaller later, because that gives smooth edges
CANVAS_SIZE = 1024
ICON_SIZES = [(size, size) for size in (16, 24, 32, 48, 64, 128, 256)]

# The same colors as in ui/style.css
DESK_COLOR = "#0f4a52"
SHADOW_COLOR = "#0a363d"
PAPER_COLOR = "#ffffff"
FOLD_COLOR = "#c9dcdb"
MARKER_COLOR = "#ffe04a"
LETTER_COLOR = "#10292d"

DESK_BOX = (32, 32, 992, 992)
DESK_ROUNDNESS = 210
PAPER_SHAPE = [(222, 150), (640, 150), (802, 312), (802, 874), (222, 874)]
FOLD_SHAPE = [(640, 150), (802, 312), (640, 312)]
SHADOW_SHIFT = 48
# A little uneven and wider than the page, like a stroke made by hand
MARKER_SHAPE = [(140, 512), (880, 488), (892, 716), (148, 740)]
# The letter T: the top bar and the stem
LETTER_BOXES = [(330, 400, 694, 508), (456, 400, 568, 790)]


def make_icon():
    icon = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    drawing = ImageDraw.Draw(icon)
    drawing.rounded_rectangle(DESK_BOX, DESK_ROUNDNESS, fill=DESK_COLOR)
    paper_shadow = [(x + SHADOW_SHIFT, y + SHADOW_SHIFT) for x, y in PAPER_SHAPE]
    drawing.polygon(paper_shadow, fill=SHADOW_COLOR)
    drawing.polygon(PAPER_SHAPE, fill=PAPER_COLOR)
    drawing.polygon(FOLD_SHAPE, fill=FOLD_COLOR)
    drawing.polygon(MARKER_SHAPE, fill=MARKER_COLOR)
    for letter_box in LETTER_BOXES:
        drawing.rectangle(letter_box, fill=LETTER_COLOR)
    return icon


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Say where to save it. Example: tools/make_icon.py assets/app.ico")
    make_icon().save(sys.argv[1], format="ICO", sizes=ICON_SIZES)
    print(f"Saved the icon as {sys.argv[1]}")
