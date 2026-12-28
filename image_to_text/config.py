"""Limits for the size of pictures. The limit for the file size is in ui/main.js."""

MAX_PICTURE_MEGAPIXELS = 60

# Bigger pictures are made smaller before reading. This saves time and memory.
# The short side counts, because a long phone screenshot is tall but its letters are small:
# making it smaller by its long side would make the letters too small to read.
MAX_SHORT_SIDE_PIXELS = 2000
MAX_LONG_SIDE_PIXELS = 20000
# Reading 22 megapixels needs about 3 GB of memory
MAX_MEGAPIXELS_TO_READ = 22
