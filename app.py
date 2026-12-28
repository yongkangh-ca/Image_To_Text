"""Starts Image To Text and connects web addresses to the logic.

Run it with "Start Image To Text.bat" or: uv run python app.py
The logic is in image_to_text/, the page in templates/ and static/.
"""

import socket
import threading
import webbrowser
from urllib.parse import urlsplit

from flask import Flask, jsonify, render_template, request

from image_to_text import config, text_reader
from image_to_text.errors import ImageToTextError
from image_to_text.picture_opener import open_picture

HTTP_BAD_REQUEST = 400
HTTP_FORBIDDEN = 403
HTTP_TOO_LARGE = 413
BYTES_PER_MEGABYTE = 1024 * 1024

# Gives the server time to start before the browser opens the page
BROWSER_DELAY_SECONDS = 1

app = Flask(__name__)
# Refuse other host names, so a bad website cannot pretend to be this one
app.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_MEGABYTES * BYTES_PER_MEGABYTE
# Always load the newest page files after an update of the program
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


@app.before_request
def refuse_other_websites():
    """Stop other websites from using this server."""
    origin = request.headers.get("Origin")
    if request.method == "POST" and origin and urlsplit(origin).netloc != request.host:
        return jsonify(error="This request came from another website."), HTTP_FORBIDDEN
    return None


@app.errorhandler(ImageToTextError)
def send_image_to_text_error(error):
    return jsonify(error=str(error)), HTTP_BAD_REQUEST


@app.errorhandler(HTTP_TOO_LARGE)
def send_too_large_error(_error):
    message = f"This file is too big. The limit is {config.MAX_UPLOAD_MEGABYTES} MB."
    return jsonify(error=message), HTTP_TOO_LARGE


@app.get("/")
def show_home_page():
    return render_template("index.html")


@app.post("/api/recognize")
def recognize_picture():
    """Read the text in the sent picture."""
    picture_file = request.files.get("picture")
    if picture_file is None:
        raise ImageToTextError("No picture was sent. Please paste a picture first.")
    picture_pixels = open_picture(picture_file.read())
    return jsonify(text=text_reader.read_text(picture_pixels))


def _is_already_running():
    with socket.socket() as connection:
        return connection.connect_ex((config.SERVER_HOST, config.SERVER_PORT)) == 0


def main():
    site_url = f"http://{config.SERVER_HOST}:{config.SERVER_PORT}/"
    if _is_already_running():
        print(f"Port {config.SERVER_PORT} is already in use, so the app is probably open.")
        print("If the page does not work, close the app's other window, then start again.")
        webbrowser.open(site_url)
        return
    print(f"Image To Text is running at {site_url}")
    print("Keep this window open. Close it to stop the app.")
    # Load the OCR models now, so the first picture does not have to wait for them
    threading.Thread(target=text_reader.load_ocr_engine, daemon=True).start()
    threading.Timer(BROWSER_DELAY_SECONDS, webbrowser.open, [site_url]).start()
    app.run(host=config.SERVER_HOST, port=config.SERVER_PORT)


if __name__ == "__main__":
    main()
