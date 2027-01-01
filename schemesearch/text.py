"""The small repairs that every text gets, and how a text becomes words for the keyword search."""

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


ACCENTS = re.compile("[\u0300-\u036f]")
WORD = re.compile("[a-z0-9]+")


def words(text):
    """The words of a text: no accents, small letters, runs of a-z and 0-9 (log entry 11, choice 1).

    The browser's search does the same three steps: normalize("NFD"), toLowerCase(), one pattern.
    """
    letters_and_accents = unicodedata.normalize("NFD", text)
    return WORD.findall(ACCENTS.sub("", letters_and_accents).lower())
