"""Puts the pieces of text that OCR found back into reading order.

OCR gives separate pieces. For example, each cell of a table is one piece.
Pieces at the same height belong to one row, so they become one line of text.
"""

from dataclasses import dataclass

# A piece joins a row when its middle is this close to the middle of the row's
# first piece, measured in heights of the smaller piece
SAME_ROW_SHARE = 0.5


@dataclass
class TextPiece:
    text: str
    left: float
    top: float
    bottom: float

    @property
    def middle(self):
        return (self.top + self.bottom) / 2

    @property
    def height(self):
        return self.bottom - self.top


def join_pieces(pieces):
    """Return the text of all pieces: rows from top to bottom, each from left to right."""
    rows = []
    for piece in sorted(pieces, key=lambda piece: piece.middle):
        if rows and _is_same_row(rows[-1][0], piece):
            rows[-1].append(piece)
        else:
            rows.append([piece])
    return "\n".join(_join_row(row) for row in rows)


def _is_same_row(first_piece, piece):
    smaller_height = min(first_piece.height, piece.height)
    return abs(piece.middle - first_piece.middle) < smaller_height * SAME_ROW_SHARE


def _join_row(row):
    return " ".join(piece.text for piece in sorted(row, key=lambda piece: piece.left))
