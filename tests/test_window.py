"""Uses the real app window like a person. The window opens outside the screen."""

import base64
import random
import re

import pytest
from conftest import save_as_bytes
from PIL import Image
from playwright.sync_api import expect

from tools.app_window_control import IS_PYTHON_READY, open_controlled_app
from tools.make_sample_picture import SAMPLE_LINES

SAMPLE_TEXT = "\n".join(SAMPLE_LINES)
# The first picture has to wait until the OCR models are loaded
FIRST_RESULT_TIMEOUT_MS = 30_000

# A made-up paste event, so tests never touch the user's real clipboard
PASTE_SCRIPT = """({ selector, base64Picture, text }) => {
    const clipboard = new DataTransfer();
    if (base64Picture) {
        const bytes = Uint8Array.from(atob(base64Picture), (letter) => letter.charCodeAt(0));
        clipboard.items.add(new File([bytes], "image.png", { type: "image/png" }));
    }
    if (text) clipboard.setData("text/plain", text);
    const paste = new ClipboardEvent("paste", {
        clipboardData: clipboard, bubbles: true, cancelable: true,
    });
    document.querySelector(selector).dispatchEvent(paste);
    return paste.defaultPrevented;
}"""


@pytest.fixture(scope="module")
def app_page():
    """One window for all tests, because starting it is slow."""
    with open_controlled_app() as page:
        yield page


@pytest.fixture
def page(app_page):
    # A fresh page for each test, so tests cannot disturb each other
    app_page.reload()
    app_page.wait_for_function(IS_PYTHON_READY)
    page_errors = []

    def remember_error(error):
        page_errors.append(str(error))

    app_page.on("pageerror", remember_error)
    yield app_page
    app_page.remove_listener("pageerror", remember_error)
    assert page_errors == []


def paste(page, picture=None, text=None, selector="body"):
    """Paste, and return whether the page handled it instead of the browser."""
    base64_picture = base64.b64encode(picture).decode() if picture else None
    return page.evaluate(
        PASTE_SCRIPT, {"selector": selector, "base64Picture": base64_picture, "text": text}
    )


def test_a_pasted_picture_is_read_after_a_click_on_recognize(page, sample_file):
    expect(page.locator("#recognize-button")).to_be_disabled()
    paste(page, sample_file)
    expect(page.locator("#picture")).to_be_visible()
    expect(page.locator("#recognized-text")).to_have_value("")
    page.click("#recognize-button")
    expect(page.locator("#recognized-text")).to_have_value(
        SAMPLE_TEXT, timeout=FIRST_RESULT_TIMEOUT_MS
    )
    expect(page.locator("#message")).to_have_text("Found 3 lines of text.")
    expect(page.locator("#recognize-button")).to_be_enabled()


def test_copy_all_copies_the_corrected_text(page):
    # Replace the real clipboard function, so the user's clipboard stays as it is
    page.evaluate(
        "navigator.clipboard.writeText = async (text) => { window.copiedText = text; }"
    )
    page.fill("#recognized-text", "corrected")
    page.click("#copy-button")
    expect(page.locator("#message")).to_contain_text("Copied")
    assert page.evaluate("window.copiedText") == "corrected"


def test_a_new_picture_removes_the_old_text(page, sample_file):
    page.fill("#recognized-text", "old text")
    paste(page, sample_file)
    expect(page.locator("#recognized-text")).to_have_value("")
    expect(page.locator("#copy-button")).to_be_disabled()


def test_a_late_answer_for_an_old_picture_is_ignored(page, sample_file):
    # Replace the call to Python with one that answers when the test says so
    page.evaluate(
        """() => {
            window.pywebview.api.recognize_picture = () =>
                new Promise((resolve) => { window.answerNow = resolve; });
        }"""
    )
    paste(page, sample_file)
    page.click("#recognize-button")
    page.wait_for_function("!!window.answerNow")
    expect(page.locator("#picture-frame")).to_have_class(re.compile("is-reading"))
    paste(page, sample_file)
    expect(page.locator("#picture-frame")).not_to_have_class(re.compile("is-reading"))
    page.evaluate("window.answerNow({ text: 'text of the old picture' })")
    # Give the page time to show a wrong result, if there is one
    page.evaluate("new Promise((resolve) => setTimeout(resolve, 100))")
    expect(page.locator("#recognized-text")).to_have_value("")
    expect(page.locator("#recognize-button")).to_be_enabled()


def test_a_broken_picture_shows_the_message_from_python(page):
    paste(page, b"not a picture")
    page.click("#recognize-button")
    expect(page.locator("#message")).to_contain_text("could not be opened as a picture")


def test_the_window_may_write_to_the_clipboard(page):
    permission = page.evaluate(
        "navigator.permissions.query({ name: 'clipboard-write' }).then((answer) => answer.state)"
    )
    assert permission == "granted"


def test_a_big_picture_file_reaches_python(page):
    # Random colors cannot be packed small, so this file has about 17 MB
    noise = Image.frombytes("RGB", (2400, 2400), random.Random(1).randbytes(2400 * 2400 * 3))
    paste(page, save_as_bytes(noise))
    page.click("#recognize-button")
    expect(page.locator("#message")).to_contain_text("ound", timeout=FIRST_RESULT_TIMEOUT_MS)
    expect(page.locator("#recognize-button")).to_be_enabled()


def test_pasting_without_a_picture_explains_what_to_do(page):
    paste(page, text="only words")
    expect(page.locator("#message")).to_contain_text("no picture on the clipboard")


def test_words_can_be_pasted_into_the_text_field(page, sample_file):
    was_handled_by_page = paste(page, sample_file, text="words", selector="#recognized-text")
    assert not was_handled_by_page
    expect(page.locator("#picture")).to_be_hidden()


def test_everything_fits_in_the_smallest_window(page, sample_file):
    page.set_viewport_size({"width": 620, "height": 440})
    paste(page, sample_file)
    for button in ("#recognize-button", "#copy-button"):
        expect(page.locator(button)).to_be_in_viewport(ratio=1)
    is_page_too_big = page.evaluate(
        """document.documentElement.scrollWidth > innerWidth
            || document.documentElement.scrollHeight > innerHeight"""
    )
    page.set_viewport_size({"width": 1084, "height": 680})
    assert not is_page_too_big


def test_a_picture_file_can_be_opened(page, sample_file):
    page.set_input_files(
        "#picture-file", {"name": "a.png", "mimeType": "image/png", "buffer": sample_file}
    )
    expect(page.locator("#picture")).to_be_visible()
    expect(page.locator("#recognize-button")).to_be_enabled()
