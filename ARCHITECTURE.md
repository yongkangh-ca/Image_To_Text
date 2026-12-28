# Architecture

How the program is built, for people who change it. How to use it is in [README.md](README.md).

## The parts

| Place | Job |
|---|---|
| `app.py` | The start file. It only calls `app_window.py` |
| `image_to_text/app_window.py` | Makes the window and colors its title bar |
| `image_to_text/page_bridge.py` | The functions that the page can call in Python |
| `image_to_text/picture_opener.py` | Turns a file into pixels: checks, turns and shrinks it |
| `image_to_text/text_reader.py` | Runs the OCR engine (software that reads pictures) |
| `image_to_text/text_layout.py` | Puts the pieces of text in reading order |
| `image_to_text/config.py`, `errors.py` | Size limits, and the error whose message the user sees |
| `ui/index.html`, `ui/style.css` | What the window shows, and its look |
| `ui/main.js` | Paste, drop, buttons and messages |
| `ui/python_calls.js` | The only file of the page that calls Python |
| `assets/` | The app icon |
| `tools/` | Helper scripts, listed in the README |
| `tests/` | Automatic tests |

## What happens on a click

```
Ctrl+V            ui/main.js            shows the picture
click Recognize   ui/python_calls.js    sends the file as base64 text
                  page_bridge.py        receives it
                  picture_opener.py     file -> pixels
                  text_reader.py        pixels -> pieces of text with their places
                  text_layout.py        pieces -> lines from top to bottom
                  page_bridge.py        returns {"text": ...} or {"error": ...}
                  ui/main.js            shows the text or the message
```

## Decisions

- **A window, not a website.** pywebview shows the page inside a normal Windows window, so there
  is no browser and no console window.
- **Pictures stay in memory.** Nothing is written to disk or sent to the internet.
- **Long screenshots.** RapidOCR normally shrinks the long side to 2000 pixels, which makes long
  phone screenshots unreadable. `text_reader.py` raises that limit, and `picture_opener.py`
  limits the size instead.
- **OCR loads in the background**, so the window opens at once.
- **An old answer never replaces a newer picture.** `main.js` checks that the picture is still
  the same when Python answers.
- **The look is black and white.** The picture lies on a light gray desk, its text goes onto a
  white sheet, and black bars at the top and the bottom frame both. Yellow means "highlighter
  pen" and is only for marks. The user does not want green, a mostly black window, or anything
  flashy. Some colors are written in `ui/style.css`, `app_window.py` and `tools/make_icon.py`.
  Change them together; a test checks this.
