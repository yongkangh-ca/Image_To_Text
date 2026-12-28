"""Shared test setup: a sample picture with known text, and a running copy of the site."""

import io
import sys
import threading
from pathlib import Path

import pytest
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app  # noqa: E402
from tools.make_sample_picture import SAMPLE_LINES, make_picture  # noqa: E402

ANY_FREE_PORT = 0


def save_as_bytes(picture, file_type="PNG", **save_options):
    file_in_memory = io.BytesIO()
    picture.save(file_in_memory, file_type, **save_options)
    return file_in_memory.getvalue()


@pytest.fixture(scope="session")
def sample_file():
    return save_as_bytes(make_picture(SAMPLE_LINES))


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def site_url():
    """The address of a real running copy of the site, for browser tests."""
    server = make_server("127.0.0.1", ANY_FREE_PORT, app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
