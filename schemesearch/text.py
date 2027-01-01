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
# The comma in 6,000 and in 1,00,000, but not the one in 17,18 or 2019,2020. ASCII means that \d is
# 0 to 9 only, as in JavaScript.
NUMBER_COMMA = re.compile(r"(\d),(?=(?:\d{2,3},)*\d{3}(?!\d))", re.ASCII)
WORD = re.compile("[a-z0-9]+")


def words(text):
    """The words of a text: runs of a-z and 0-9, without accents, in small letters.

    A comma inside a number is dropped: 6,000 is the word 6000 (log entries 11 and 12). The search
    in the browser takes the same steps in the same order.
    """
    plain = ACCENTS.sub("", unicodedata.normalize("NFD", text))
    return WORD.findall(NUMBER_COMMA.sub(r"\1", plain).lower())
