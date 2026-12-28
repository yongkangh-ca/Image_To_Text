"""Saves the picture of the app window that README.md shows.

Close the app first. The tool opens its own copy outside the screen. Example:
uv run python tools/take_screenshot.py docs/screenshot.png
"""

import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from image_to_text.app_window import WINDOW_TITLE  # noqa: E402
from tools.app_window_control import open_controlled_app  # noqa: E402
from tools.make_sample_picture import FONT_PATH  # noqa: E402
from tools.window_picture import find_window, take_window_picture  # noqa: E402

RESULT_TIMEOUT_MS = 30_000

CARD_SIZE = (1000, 860)
CARD_COLOR = "#fff8ea"
TITLE_COLOR = "#a3441f"
TEXT_COLOR = "#33291f"
TITLE_SIZE = 64
TEXT_SIZE = 38
CARD_MARGIN = 70
PRICE_LEFT = 780
FIRST_ROW_TOP = 210
ROW_HEIGHT = 100

# A made-up cafe menu. The Chinese words mean the same as the English ones.
MENU_TITLE = "Harbour Cafe  \u6d77\u6e2f\u5496\u5561"
MENU_ROWS = [
    ("Black coffee  \u7f8e\u5f0f\u5496\u5561", "$3.50"),
    ("Green tea  \u7eff\u8336", "$3.00"),
    ("Blueberry muffin  \u84dd\u8393\u677e\u997c", "$4.25"),
    ("Tomato soup  \u756a\u8304\u6c64", "$6.75"),
]
MENU_NOTE = "Open every day, 8:00 - 17:00"


def make_menu_card():
    card = Image.new("RGB", CARD_SIZE, CARD_COLOR)
    drawing = ImageDraw.Draw(card)
    title_font = ImageFont.truetype(FONT_PATH, TITLE_SIZE)
    text_font = ImageFont.truetype(FONT_PATH, TEXT_SIZE)
    drawing.text((CARD_MARGIN, CARD_MARGIN), MENU_TITLE, font=title_font, fill=TITLE_COLOR)
    row_top = FIRST_ROW_TOP
    for dish, price in MENU_ROWS:
        drawing.text((CARD_MARGIN, row_top), dish, font=text_font, fill=TEXT_COLOR)
        drawing.text((PRICE_LEFT, row_top), price, font=text_font, fill=TEXT_COLOR)
        row_top += ROW_HEIGHT
    drawing.text((CARD_MARGIN, row_top + ROW_HEIGHT // 2), MENU_NOTE, font=text_font, fill=TITLE_COLOR)
    return card


def save_screenshot(output_path):
    """Open the menu card in the app, read it, and save a picture of the window."""
    file_in_memory = io.BytesIO()
    make_menu_card().save(file_in_memory, "PNG")
    menu_file = {"name": "menu.png", "mimeType": "image/png", "buffer": file_in_memory.getvalue()}
    with open_controlled_app() as page:
        page.set_input_files("#picture-file", menu_file)
        page.click("#recognize-button")
        page.wait_for_selector("#copy-button:enabled", timeout=RESULT_TIMEOUT_MS)
        take_window_picture(find_window(WINDOW_TITLE)).save(output_path)


def main():
    if len(sys.argv) != 2:
        sys.exit("Say where to save it. Example: tools/take_screenshot.py docs/screenshot.png")
    if find_window(WINDOW_TITLE):
        sys.exit("Image To Text is open. Close its window first, then try again.")
    save_screenshot(sys.argv[1])
    print(f"Saved the screenshot as {sys.argv[1]}")


if __name__ == "__main__":
    main()
