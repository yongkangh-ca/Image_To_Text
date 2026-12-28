# Image To Text

An app on your own computer that reads the text in a picture (OCR).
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
installs Python and the packages for you.

```
git clone https://github.com/yongkangh-ca/Image_To_Text.git
```

## Start

Double-click `Start Image To Text.bat`. The page opens at http://127.0.0.1:5105/.
Only the first start needs internet, to download the Python packages. The OCR models are
inside them. Keep the black window open while you use the app, and close it to stop.

For a Desktop shortcut with the app icon, double-click `Create desktop shortcut.bat` once.
Do it again if you move the folder.

## Use

1. Copy a picture, or take a screenshot with Win+Shift+S.
2. Press Ctrl+V on the page. You can also drop a picture or click **Open picture**.
3. Click **Recognize text**.
4. Correct the text if needed, then click **Copy all**.

## Limits

- Text at the same height becomes one line. So on a page with two columns, the columns get
  mixed. Cut out one column at a time.
- Handwriting and blurry pictures give more mistakes.
- Limits for file size and picture size are in `image_to_text/config.py`.

## Files

| Place | What it does |
|---|---|
| `app.py` | Starts the site and connects web addresses to the logic |
| `image_to_text/` | Opens the picture, reads it (OCR) and puts the lines in order |
| `templates/`, `static/` | The page |
| `tools/make_sample_picture.py` | Makes a sample picture: `uv run python tools/make_sample_picture.py sample.png` |
| `tools/take_screenshot.py` | Makes the picture above: `uv run python tools/take_screenshot.py docs/screenshot.png` |
| `tools/make_icon.py` | Draws the app icon: `uv run python tools/make_icon.py assets/app.ico` |
| `tools/create_shortcut.ps1` | Makes the Desktop shortcut; `Create desktop shortcut.bat` runs it |
| `tests/` | Automatic tests |

## Tests

Double-click `Run tests.bat`, or run `uv run python tests/run_tests.py`.
The browser tests use Microsoft Edge, which comes with Windows.

## Open source used

- [RapidOCR](https://github.com/RapidAI/RapidOCR) with the PP-OCR models from
  [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR): finds and reads the text.
- [ONNX Runtime](https://onnxruntime.ai/): runs the models.
- [Flask](https://flask.palletsprojects.com/) and [Pillow](https://python-pillow.github.io/):
  the local website, and opening pictures.

## License

[MIT](LICENSE)
