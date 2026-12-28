# Roadmap

What changed, when, and why. Newest first.

---

### 2026-12-28 11:13 · Change the look to black and white

- **What:** A light gray desk and a white sheet between black bars, white main button, and
  yellow only for highlighter marks (`ui/style.css`). A new icon: a black T on white with a
  yellow stroke. The icon file is now `assets/image-to-text-white.ico`, and
  `tools/create_shortcut.ps1` tells the Desktop to draw the shortcut again.
- **Why:** The user does not like green, and an all black version was too dark: they wanted
  black together with white, and nothing flashy. The icon file has a new name because Windows
  remembers icons by file name and kept showing the old one.

### 2026-12-28 10:57 · Give the app a new look and icon

- **What:** The window is now a dark teal desk for the picture and a white sheet for the text,
  with highlighter yellow for the main button (`ui/index.html`, `ui/style.css`). The title bar
  has the desk color, a marker line moves over the picture while the app reads, and the sheet
  is dark when Windows is in dark mode. `tools/make_icon.py` draws a new icon in the same
  style. `ARCHITECTURE.md` now explains how the program is built.
- **Why:** The user wanted a nicer layout, icon and overall look. The heading "Image To Text"
  inside the window is gone on purpose, because the title bar already says it.

### 2026-12-28 10:54 · Open the app in its own window

- **What:** The app is now a Windows app made with pywebview (`image_to_text/app_window.py`).
  The Flask website is gone, and the page moved to `ui/`. The shortcut starts the app without
  a black console window. The tests use the real window, outside the screen.
- **Why:** The user did not want a website in the browser, but a window of its own like the
  Video Downloader. Lost on purpose: opening the page in a normal browser.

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
