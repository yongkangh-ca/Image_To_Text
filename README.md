# Image To Text

A Windows app that reads the text in a picture (OCR).
Paste a picture, click one button, and copy the text. Pictures never leave the computer,
and it works without internet.

![The app with a cafe menu on the left and its text in English and Chinese on the right](docs/screenshot.png)

- Reads Chinese and English, also mixed in one line.
- Reads long phone screenshots completely.
- Keeps the rows of a table or a price list together.
- Lets you correct the text before you copy it.
- No account, no fees, no upload.

## Install

You need Windows, [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/getting-started/installation/), which
installs Python and the packages for you. The window needs the Microsoft Edge WebView2 Runtime,
which Windows 11 already has.

```
git clone https://github.com/yongkangh-ca/Image_To_Text.git
```

## Start

Double-click `Start Image To Text.bat`. The app opens in its own window. The first start takes
a few minutes and needs internet, to download the Python packages. The OCR models are inside
them, so later starts need no internet.

For a Desktop shortcut with the app icon, double-click `Create desktop shortcut.bat` after the
first start. Do it again if you move the folder.

## Use

1. Copy a picture, or take a screenshot with Win+Shift+S.
2. Press Ctrl+V in the app. You can also drop a picture or click **Open picture**.
3. Click **Recognize text**.
4. Correct the text if needed, then click **Copy all**.

## Limits

- Text at the same height becomes one line. So on a page with two columns, the columns get
  mixed. Cut out one column at a time.
- Handwriting and blurry pictures give more mistakes.
- The limit for the picture size is in `image_to_text/config.py`, for the file size in `ui/main.js`.

## Files

| Place | What it does |
|---|---|
| `app.py` | Starts the app |
| `image_to_text/app_window.py` | Makes the window |
| `image_to_text/` (the rest) | Opens the picture, reads it (OCR) and puts the lines in order |
| `ui/` | What the window shows |
| `tools/make_sample_picture.py` | Makes a sample picture: `uv run python tools/make_sample_picture.py sample.png` |
| `tools/take_screenshot.py` | Makes the picture above: `uv run python tools/take_screenshot.py docs/screenshot.png` |
| `tools/app_window_control.py` | Lets the tests and the screenshot tool use the real window |
| `tools/window_picture.py` | Takes a picture of one window, for the screenshot tool |
| `tools/make_icon.py` | Draws the app icon: `uv run python tools/make_icon.py assets/app.ico` |
| `tools/create_shortcut.ps1` | Makes the Desktop shortcut; `Create desktop shortcut.bat` runs it |
| `tests/` | Automatic tests |

## Tests

Double-click `Run tests.bat`, or run `uv run python tests/run_tests.py`.
The window tests open the real app outside the screen, so you do not see it.

## Open source used

- [RapidOCR](https://github.com/RapidAI/RapidOCR) with the PP-OCR models from
  [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR): finds and reads the text.
- [ONNX Runtime](https://onnxruntime.ai/): runs the models.
- [pywebview](https://pywebview.flowrl.com/) and [Pillow](https://python-pillow.github.io/):
  the window, and opening pictures.

## License

[MIT](LICENSE)
