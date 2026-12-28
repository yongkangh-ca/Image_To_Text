"""Checks the shortcut with the app icon, in a temporary folder instead of the Desktop."""

import subprocess
from pathlib import Path

from PIL import Image

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
ICON_FILE = PROJECT_FOLDER / "assets" / "image-to-text-white.ico"


def run_powershell(*arguments):
    command = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", *arguments]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def test_the_shortcut_starts_the_app_without_a_console_and_has_the_app_icon(tmp_path):
    script = PROJECT_FOLDER / "tools" / "create_shortcut.ps1"
    run_powershell("-File", str(script), "-ShortcutFolder", str(tmp_path))
    shortcut_path = tmp_path / "Image To Text.lnk"
    output = run_powershell(
        "-Command",
        f"$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut('{shortcut_path}');"
        "$shortcut.TargetPath; $shortcut.Arguments; $shortcut.IconLocation",
    )
    target_path, arguments, icon_location = output.splitlines()
    assert Path(target_path) == PROJECT_FOLDER / ".venv" / "Scripts" / "pythonw.exe"
    assert Path(target_path).exists()
    assert arguments == f'"{PROJECT_FOLDER / "app.py"}"'
    assert icon_location == f"{ICON_FILE},0"


def test_the_icon_has_small_and_big_sizes():
    with Image.open(ICON_FILE) as icon:
        assert {(16, 16), (32, 32), (256, 256)} <= icon.info["sizes"]
