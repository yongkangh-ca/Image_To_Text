"""Checks reading pictures, through the same web address that the page uses."""

import io
import socket

import pytest
from conftest import save_as_bytes
from PIL import Image

from image_to_text import config
from image_to_text.picture_opener import open_picture
from image_to_text.text_layout import TextPiece, join_pieces
from tools.make_sample_picture import CHINESE_LINE, SAMPLE_LINES, make_picture

# In the EXIF part of a photo, tag 274 says how to turn it. 6 means: a quarter turn right.
EXIF_ORIENTATION_TAG = 274
TURN_RIGHT = 6
LONG_SCREENSHOT_LINE_COUNT = 60


def send_picture(client, file_bytes):
    return client.post("/api/recognize", data={"picture": (io.BytesIO(file_bytes), "test.png")})


def read_lines(client, file_bytes):
    answer = send_picture(client, file_bytes)
    assert answer.status_code == 200, answer.get_json()
    return answer.get_json()["text"].split("\n")


def without_spaces(lines):
    """Spaces between Chinese and English are a matter of taste, so do not compare them."""
    return [line.replace(" ", "") for line in lines]


def test_english_chinese_and_numbers_are_read_in_order(client, sample_file):
    assert read_lines(client, sample_file) == SAMPLE_LINES


def test_a_long_phone_screenshot_is_read_completely(client):
    lines = [f"{CHINESE_LINE} message {number}" for number in range(LONG_SCREENSHOT_LINE_COUNT)]
    found_lines = read_lines(client, save_as_bytes(make_picture(lines)))
    assert without_spaces(found_lines) == without_spaces(lines)


def test_dark_text_on_a_see_through_background_is_read(client):
    picture = make_picture(["See through"]).convert("L")
    see_through_picture = Image.new("RGBA", picture.size, (0, 0, 0, 0))
    # White becomes fully see-through, black stays
    see_through_picture.putalpha(picture.point(lambda brightness: 255 - brightness))
    assert read_lines(client, save_as_bytes(see_through_picture)) == ["See through"]


def test_a_sideways_phone_photo_is_turned_first(client):
    sideways_picture = make_picture(SAMPLE_LINES).rotate(90, expand=True)
    exif = Image.Exif()
    exif[EXIF_ORIENTATION_TAG] = TURN_RIGHT
    file_bytes = save_as_bytes(sideways_picture, "JPEG", exif=exif, quality=95)
    assert read_lines(client, file_bytes) == SAMPLE_LINES


def test_reading_works_without_internet(client, sample_file, monkeypatch):
    def refuse_connection(*_arguments):
        raise AssertionError("The program tried to use the network.")

    monkeypatch.setattr(socket.socket, "connect", refuse_connection)
    # Forget the loaded engine, because loading it must work offline too
    monkeypatch.setattr("image_to_text.text_reader._ocr_engine", None)
    assert read_lines(client, sample_file) == SAMPLE_LINES


def test_a_picture_without_text_gives_empty_text(client):
    answer = send_picture(client, save_as_bytes(Image.new("RGB", (400, 300), "white")))
    assert answer.status_code == 200
    assert answer.get_json()["text"] == ""


def test_a_file_that_is_not_a_picture_gives_a_clear_message(client):
    answer = send_picture(client, b"not a picture")
    assert answer.status_code == 400
    assert "could not be opened as a picture" in answer.get_json()["error"]


def test_a_missing_picture_gives_a_clear_message(client):
    answer = client.post("/api/recognize")
    assert answer.status_code == 400
    assert "paste a picture" in answer.get_json()["error"]


def test_a_huge_picture_is_refused(client):
    huge_picture = Image.new("1", (10_000, 7_000))
    answer = send_picture(client, save_as_bytes(huge_picture))
    assert answer.status_code == 400
    assert "70 megapixels" in answer.get_json()["error"]


def test_a_very_big_picture_is_made_smaller_to_save_memory():
    pixels = open_picture(save_as_bytes(Image.new("L", (2_900, 20_000), "white")))
    height, width = pixels.shape[:2]
    # Rounding to whole pixels can go a tiny bit over the limit
    assert height * width / 1_000_000 <= config.MAX_MEGAPIXELS_TO_READ * 1.001
    assert height / width == pytest.approx(20_000 / 2_900, rel=0.01)


@pytest.mark.parametrize("headers", [{"Origin": "http://bad.example"}, {"Host": "bad.example"}])
def test_other_websites_are_refused(client, headers):
    assert client.post("/api/recognize", headers=headers).status_code in (400, 403)


def test_pieces_at_the_same_height_become_one_line():
    pieces = [
        TextPiece("Price", left=300, top=12, bottom=32),
        TextPiece("Tea", left=10, top=60, bottom=80),
        TextPiece("Name", left=10, top=10, bottom=30),
        TextPiece("$3", left=300, top=58, bottom=78),
    ]
    assert join_pieces(pieces) == "Name Price\nTea $3"
