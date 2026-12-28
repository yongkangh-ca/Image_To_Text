"""Uses the page like a person, in the Microsoft Edge that comes with Windows."""

import base64

import pytest
from playwright.sync_api import expect, sync_playwright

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
def browser():
    """One browser for all tests, because starting it is slow."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        yield browser
        browser.close()


@pytest.fixture
def page(browser, site_url):
    # Each new page has its own empty profile, so tests cannot disturb each other
    page = browser.new_page(viewport={"width": 1300, "height": 800})
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.goto(site_url, wait_until="networkidle")
    yield page
    page.close()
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
    waiting_requests = []
    page.route("**/api/recognize", lambda route: waiting_requests.append(route))
    paste(page, sample_file)
    with page.expect_request("**/api/recognize"):
        page.click("#recognize-button")
    paste(page, sample_file)
    with page.expect_response("**/api/recognize"):
        waiting_requests[0].fulfill(json={"text": "text of the old picture"})
    # One more turn of the page's work, so a wrong result would be visible now
    page.evaluate("new Promise((resolve) => setTimeout(resolve, 100))")
    expect(page.locator("#recognized-text")).to_have_value("")
    expect(page.locator("#recognize-button")).to_be_enabled()


def test_pasting_without_a_picture_explains_what_to_do(page):
    paste(page, text="only words")
    expect(page.locator("#message")).to_contain_text("no picture on the clipboard")


def test_words_can_be_pasted_into_the_text_field(page, sample_file):
    was_handled_by_page = paste(page, sample_file, text="words", selector="#recognized-text")
    assert not was_handled_by_page
    expect(page.locator("#picture")).to_be_hidden()


def test_a_picture_file_can_be_opened(page, sample_file):
    page.set_input_files(
        "#picture-file", {"name": "a.png", "mimeType": "image/png", "buffer": sample_file}
    )
    expect(page.locator("#picture")).to_be_visible()
    expect(page.locator("#recognize-button")).to_be_enabled()
