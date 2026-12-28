"""Settings that several files share. Change limits and the port here."""

import os

SERVER_HOST = "127.0.0.1"
SERVER_PORT = int(os.environ.get("IMAGE_TO_TEXT_PORT", "5105"))

MAX_UPLOAD_MEGABYTES = 40
MAX_PICTURE_MEGAPIXELS = 60

# Bigger pictures are made smaller before reading. This saves time and memory.
# The short side counts, because a long phone screenshot is tall but its letters are small:
# making it smaller by its long side would make the letters too small to read.
MAX_SHORT_SIDE_PIXELS = 2000
MAX_LONG_SIDE_PIXELS = 20000
# Reading 22 megapixels needs about 3 GB of memory
MAX_MEGAPIXELS_TO_READ = 22
