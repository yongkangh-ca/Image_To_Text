"""Shared test setup: a sample picture with known text."""

import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.make_sample_picture import SAMPLE_LINES, make_picture  # noqa: E402


def save_as_bytes(picture, file_type="PNG", **save_options):
    file_in_memory = io.BytesIO()
    picture.save(file_in_memory, file_type, **save_options)
    return file_in_memory.getvalue()


@pytest.fixture(scope="session")
def sample_file():
    return save_as_bytes(make_picture(SAMPLE_LINES))
