# Notes for working on this project

- Read `ARCHITECTURE.md` first: the parts, how they work together, and the decisions that must
  not be broken. Update it when files are added, moved or deleted.
- Windows app, not a website: the user wants its own window, like the Video Downloader.
- Pictures stay in memory only. Do not write them to disk or send them to another service.
- Python and packages are managed with **uv**: `uv run ...`, `uv add ...`, never `pip`.
- Every change must pass all tests: `uv run python tests/run_tests.py`.
  New tests go in `tests/test_*.py`. Test files run at the same time, so they must not
  depend on each other. `tests/test_window.py` uses the real window, outside the screen
  (`tools/app_window_control.py`). In Playwright calls, never let an expression end in a
  function: Playwright would call it.
- `tools/make_sample_picture.py` makes the pictures that the tests use.
- `tools/take_screenshot.py` makes `docs/screenshot.png` for the README. Run it again when the
  page looks different.
- Windows cannot give a `.bat` file an icon, so `tools/create_shortcut.ps1` makes a shortcut
  that has one. `tools/make_icon.py` draws `assets/image-to-text-white.ico`.
  Windows remembers icons by file name: when the picture changes, also change the file name,
  or the Desktop keeps showing the old one.
- The hook in `.githooks/` runs the tests before a commit
  (`git config core.hooksPath .githooks`).
- Scratch work goes in `draft/` (git-ignored); reusable scripts go in `tools/`.
