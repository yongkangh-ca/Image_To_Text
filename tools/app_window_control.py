"""Opens the real app window outside the screen and controls it with Playwright.

The tests and tools/take_screenshot.py use it. Example:
    with open_controlled_app() as page:
        page.click("#recognize-button")
It never touches a copy of the app that the user has open.
"""

import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
# The "!!" matters: Playwright would call the function if it got the function itself
IS_PYTHON_READY = "!!window.pywebview?.api?.recognize_picture"
START_TIMEOUT_SECONDS = 30
RETRY_SECONDS = 0.2
# Far to the left of the screen, so the window does not disturb the user
OUTSIDE_THE_SCREEN = -10000


def _find_free_port():
    with socket.socket() as free_socket:
        free_socket.bind(("127.0.0.1", 0))
        return free_socket.getsockname()[1]


def _connect(playwright, app_process, control_port):
    deadline = time.monotonic() + START_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        if app_process.poll() is not None:
            raise RuntimeError("The app closed while starting. Run app.py to see why.")
        try:
            browser = playwright.chromium.connect_over_cdp(f"http://127.0.0.1:{control_port}")
            page = browser.contexts[0].pages[0]
            page.wait_for_function(IS_PYTHON_READY)
            return page
        except (PlaywrightError, IndexError):
            # The window is not ready yet
            time.sleep(RETRY_SECONDS)
    raise RuntimeError("The app window did not open in time.")


@contextmanager
def open_controlled_app():
    """Give the page inside the window, and close the app afterwards."""
    control_port = _find_free_port()
    app_process = subprocess.Popen([sys.executable, __file__, str(control_port)], cwd=PROJECT_FOLDER)
    with sync_playwright() as playwright:
        # Close the app before Playwright, which could wait forever for an open page
        try:
            yield _connect(playwright, app_process, control_port)
        finally:
            _stop_app(app_process)


def _stop_app(app_process):
    # Python in .venv starts a second process, so stop the whole tree
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(app_process.pid)], capture_output=True)


def _run_app_outside_the_screen(control_port):
    sys.path.insert(0, str(PROJECT_FOLDER))
    import webview

    from image_to_text.app_window import run_app

    webview.settings["REMOTE_DEBUGGING_PORT"] = control_port
    run_app(x=OUTSIDE_THE_SCREEN, y=0, focus=False)


if __name__ == "__main__":
    _run_app_outside_the_screen(int(sys.argv[1]))
