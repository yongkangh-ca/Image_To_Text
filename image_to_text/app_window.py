"""Makes the window of the app.

pywebview shows the page in ui/ inside a normal Windows window. The page calls
Python through page_bridge.py, so no browser is needed.
"""

import ctypes
import threading
from pathlib import Path

import webview

from image_to_text import text_reader
from image_to_text.page_bridge import PageBridge

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
PAGE_FILE = PROJECT_FOLDER / "ui" / "index.html"
ICON_FILE = PROJECT_FOLDER / "assets" / "image-to-text-white.ico"

WINDOW_TITLE = "Image To Text"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 720
WINDOW_MIN_SIZE = (640, 480)
# The same as --desk in ui/style.css, so the window does not flash while loading
WINDOW_BACKGROUND_COLOR = "#efefef"
# Windows groups taskbar buttons by this name. Without our own name, the app
# would share Python's taskbar button and show Python's icon.
WINDOWS_APP_ID = "ImageToText.App"

# Numbers of two settings in DWM (the part of Windows that draws window frames)
DWM_TITLE_BAR_COLOR = 35
DWM_TITLE_TEXT_COLOR = 36
# Windows wants 0x00BBGGRR: blue, green, red, the reverse of HTML
TITLE_BAR_COLOR = 0x00111111  # --bar in ui/style.css
TITLE_TEXT_COLOR = 0x00FFFFFF  # --bar-text in ui/style.css


def run_app(**window_settings):
    """Open the window and wait until it is closed. Tests use the settings to place it."""
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(WINDOWS_APP_ID)
    window = webview.create_window(
        WINDOW_TITLE,
        url=str(PAGE_FILE),
        js_api=PageBridge(),
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        min_size=WINDOW_MIN_SIZE,
        background_color=WINDOW_BACKGROUND_COLOR,
        **window_settings,
    )
    window.events.shown += lambda: _color_title_bar(window)
    # Load the OCR models now, so the first picture does not have to wait for them
    threading.Thread(target=text_reader.load_ocr_engine, daemon=True).start()
    webview.start(icon=str(ICON_FILE))


def _color_title_bar(window):
    """Make the title bar black, like the bar with the buttons. Windows 10 ignores this, which is fine."""
    window_handle = ctypes.c_void_p(window.native.Handle.ToInt64())
    for setting, color in (
        (DWM_TITLE_BAR_COLOR, TITLE_BAR_COLOR),
        (DWM_TITLE_TEXT_COLOR, TITLE_TEXT_COLOR),
    ):
        color_value = ctypes.c_int(color)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            window_handle, setting, ctypes.byref(color_value), ctypes.sizeof(color_value)
        )
