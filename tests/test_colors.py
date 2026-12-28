"""Checks that the title bar, the page and the icon use the same colors."""

import re
from pathlib import Path

from image_to_text import app_window
from tools import make_icon

STYLE_FILE = Path(__file__).resolve().parent.parent / "ui" / "style.css"


def read_style_color(pattern):
    return re.search(pattern, STYLE_FILE.read_text(encoding="utf-8")).group(1)


def test_the_black_is_the_same_in_the_page_the_title_bar_and_the_icon():
    bar_color = read_style_color(r"--bar: (#\w{6});")
    red, green, blue = bytes.fromhex(bar_color[1:])
    assert make_icon.LETTER_COLOR == bar_color
    # Windows wants the order blue, green, red
    assert app_window.TITLE_BAR_COLOR == (blue << 16) + (green << 8) + red


def test_the_window_starts_in_the_color_of_the_desk():
    assert app_window.WINDOW_BACKGROUND_COLOR == read_style_color(r"--desk: light-dark\((#\w{6})")


def test_the_marker_is_the_same_in_the_page_and_the_icon():
    assert make_icon.MARKER_COLOR == read_style_color(r"--marker: (#\w{6});")
