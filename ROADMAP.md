# Roadmap

What changed, when, and why. Newest first.

---

### 2026-12-28 10:45 · Add an app icon and a Desktop shortcut

- **What:** `assets/app.ico`, drawn by `tools/make_icon.py`, and
  `Create desktop shortcut.bat`, which runs `tools/create_shortcut.ps1`.
- **Why:** The user wanted an icon on the start file. Windows cannot give a `.bat` file its
  own icon, so a shortcut with the icon opens it instead.

### 2026-12-28 10:42 · Add the MIT license

- **What:** The file `LICENSE`, and a line about it in `README.md`.
- **Why:** The repository is public, but without a license nobody else may use the code.
  The user chose MIT, the same as in LAN_Share and llama-studio.

### 2026-12-28 10:42 · Add the first version of Image To Text

- **What:** A local website that reads the text in a pasted picture (OCR), with a Recognize
  button, a text field for corrections and a Copy button. The logic is in `image_to_text/`,
  the page in `templates/` and `static/`, the tests in `tests/`. The README has a screenshot,
  made by `tools/take_screenshot.py`.
- **Why:** The user wanted offline OCR: paste a picture, click a button, get the text.
  RapidOCR's own size limit is raised, because it made long phone screenshots unreadable.
  Left out for now: separating the columns of a page, and languages other than Chinese and
  English.
