"""Checks that the title bar, the page and the icon use the same desk color."""

import re
from pathlib import Path

from image_to_text import app_window
from tools import make_icon

STYLE_FILE = Path(__file__).resolve().parent.parent / "ui" / "style.css"


def test_the_desk_color_is_the_same_everywhere():
    desk_color = re.search(r"--desk: (#\w{6});", STYLE_FILE.read_text(encoding="utf-8")).group(1)
    red, green, blue = bytes.fromhex(desk_color[1:])
    assert app_window.WINDOW_BACKGROUND_COLOR == desk_color
    assert make_icon.DESK_COLOR == desk_color
    # Windows wants the order blue, green, red
    assert app_window.TITLE_BAR_COLOR == (blue << 16) + (green << 8) + red
