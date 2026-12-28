# Notes for working on this project

- Local Flask site. `app.py` has the web addresses, `image_to_text/` the logic,
  `templates/` and `static/` the page (plain JavaScript modules, no build step).
- The path of a picture: `picture_opener` turns the file into pixels, `text_reader` runs OCR,
  `text_layout` puts the pieces in reading order.
- RapidOCR normally shrinks the long side to 2000 pixels. Then nothing in a long phone
  screenshot can be read, so `text_reader` raises that limit. Do not remove it.
- Pictures stay in memory only. Do not write them to disk or send them to another service.
- Python and packages are managed with **uv**: `uv run ...`, `uv add ...`, never `pip`.
- Every change must pass all tests: `uv run python tests/run_tests.py`.
  New tests go in `tests/test_*.py`. Test files run at the same time, so they must not
  depend on each other. Browser tests use the installed Microsoft Edge.
- `tools/make_sample_picture.py` makes the pictures that the tests use.
- `tools/take_screenshot.py` makes `docs/screenshot.png` for the README. Run it again when the
  page looks different.
- Windows cannot give a `.bat` file an icon, so `tools/create_shortcut.ps1` makes a shortcut
  that has one. `tools/make_icon.py` draws `assets/app.ico`.
- The hook in `.githooks/` runs the tests before a commit
  (`git config core.hooksPath .githooks`).
- Scratch work goes in `draft/` (git-ignored); reusable scripts go in `tools/`.
