"""The small repairs that every text gets, from Wikipedia and from the official pages alike."""

import re
import unicodedata

# Characters that show nothing: soft hyphen, zero width space, direction marks, word joiner, BOM.
# The two "zero width joiners" are not here: Hindi letters need them.
INVISIBLE = re.compile("[\u00ad\u200b\u200e\u200f\u2060\ufeff]")
SPACES = re.compile(r"[^\S\n]+")  # any run of spaces, also the special ones, but not a new line


def tidy(text):
    """One way to write each letter, normal single spaces, no invisible characters."""
    text = SPACES.sub(" ", INVISIBLE.sub("", unicodedata.normalize("NFC", text)))
    return "\n".join(line.strip() for line in text.split("\n"))
