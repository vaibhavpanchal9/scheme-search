"""Write the questions, one after the other (docs/decisions.md, 2027-01-01 (16)).

    python -m schemesearch.write_questions          write
    python -m schemesearch.write_questions check    check all saved questions once more

You write every question. This tool shows the scheme, hides it, asks, checks the wording and saves.
It writes no question and runs no search.
"""

import argparse
import shutil
import sys
import textwrap

from schemesearch.chunk import passages
from schemesearch.corpus import load
from schemesearch.folders import Folders
from schemesearch.questions import (
    DEV,
    HINDI_LETTERS,
    QUESTION_COLUMNS,
    SKIPPED_COLUMNS,
    TOTAL,
    add_row,
    copied,
    from_title,
    note,
    read_order,
    read_questions,
    read_rows,
    read_schemes,
    same_text,
    still_flagged,
)
from schemesearch.text import tidy, words

WORDS_SHOWN = 250
FEWEST_WORDS = 3
# Clear the screen and also what has scrolled away, so that the text cannot be read above.
CLEAR = "\033[2J\033[3J\033[H"


class Stop(Exception):
    """The writer wants to stop. Everything is saved already."""


class Terminal:
    def clear(self):
        print(CLEAR, end="", flush=True)

    def show(self, text=""):
        width = min(shutil.get_terminal_size().columns, 92)
        for line in text.split("\n"):
            print(textwrap.fill(line, width, break_long_words=False, break_on_hyphens=False))

    def ask(self, prompt):
        return input(prompt)


class Writer:
    def __init__(self, folders, screen):
        self.folders = folders
        self.screen = screen
        self.schemes = read_schemes(folders.schemes)
        self.documents = {d["doc_id"]: d for d in load(folders.data)}
        self.order = read_order(folders.order)
        unknown = [scheme for scheme in self.order if scheme not in self.schemes]
        if unknown:
            raise ValueError(f"order.md names schemes that schemes.tsv does not have: {unknown}")
        self.message = ""

    def written(self):
        return [q for part in ("dev", "test") for q in self.read(part)]

    def read(self, part):
        return read_questions(self.folders.part(part), self.schemes)

    def next_scheme(self, written):
        done = {q["scheme_id"] for q in written}
        done |= {row["scheme_id"] for row in read_rows(self.folders.skipped, SKIPPED_COLUMNS)}
        return next((scheme for scheme in self.order if scheme not in done), None)

    def run(self):
        """One scheme after the other, until the writer stops or the part is complete."""
        while True:
            written, dev_before = self.written(), len(self.read("dev"))
            if len(written) >= TOTAL:
                return f"All {TOTAL} questions are written."
            scheme = self.next_scheme(written)
            if scheme is None:
                return f"The list is at its end, with {len(written)} questions."
            # The first free number. So a question whose line was deleted is asked for again.
            used = {q["id"] for q in written}
            number = next(n for n in range(1, TOTAL + 1) if f"q{n:03}" not in used)
            self.one_scheme(scheme, number)
            if dev_before < DEV == len(self.read("dev")):
                return (
                    f"The {DEV} dev questions are written. They are frozen before any search runs "
                    f"on them.\nStart the tool again to go on with question {DEV + 1}."
                )

    def one_scheme(self, scheme, number):
        """From showing the scheme to a saved question or a saved skip."""
        ids = self.schemes[scheme]
        # The official page first: it says first what is given and to whom.
        documents = sorted(
            (self.documents[i] for i in ids), key=lambda d: d["source"] != "official"
        )
        language = "hinglish" if number % 3 == 0 else "en"
        draft = Draft(documents, self.written())
        while True:
            if not self.look(scheme, documents, number, language):
                return
            if self.write(draft, number, language):
                row = {
                    "id": f"q{number:03}",
                    "question": draft.question,
                    "lang": language,
                    "scheme_id": scheme,
                    "note": note(draft.kept, draft.reworded),
                }
                part = "dev" if number <= DEV else "test"
                add_row(self.folders.part(part), QUESTION_COLUMNS, row)
                self.message = f"Saved as question {number} in {part}.tsv."
                return

    def look(self, scheme, documents, number, language):
        """Show the scheme. True: the writer is ready to write. False: the scheme is skipped."""
        pages = [(d, page) for d in documents for page in passages(d["text"], WORDS_SHOWN)]
        shown = 1
        while True:
            self.screen.clear()
            if self.message:
                self.screen.show(self.message + "\n")
            self.screen.show(f"Question {number} of {TOTAL}, in {name(language)}\n")
            for document in documents:
                self.screen.show(f"{document['title']}\n{document['url']}")
            before = None
            for document, page in pages[:shown]:
                if document is not before and len(documents) > 1:
                    self.screen.show(f"\n--- {document['source']} ---")
                self.screen.show("\n" + page)
                before = document
            more = "   m = more text" if shown < len(pages) else ""
            self.screen.show(f"\nReturn = write the question{more}   s = skip   q = stop")
            answer = self.screen.ask("> ").strip().lower()
            if answer == "q":
                raise Stop
            if answer == "m":
                shown = min(shown + 1, len(pages))
            elif answer == "s":
                reason = tidy(self.screen.ask("Why? A few words (empty = do not skip): "))
                if words(reason):
                    row = {"scheme_id": scheme, "reason": " ".join(reason.split())}
                    add_row(self.folders.skipped, SKIPPED_COLUMNS, row)
                    self.message = "Skipped."
                    return False
            elif answer == "":
                self.message = ""
                return True

    def write(self, draft, number, language):
        """Ask for the question with the scheme hidden. False: the writer wants to look again."""
        while True:
            self.screen.clear()
            self.screen.show(f"Question {number} of {TOTAL}, in {name(language)}\n")
            self.screen.show(
                "Title and text are hidden. Ask as a person who does not know the scheme. "
                "Add one detail: who, how much, or for what.\n"
            )
            for line in draft.remarks():
                self.screen.show(line)
            keep = "   k = keep: ordinary words or places" if draft.can_keep() else ""
            save = "   Return = save it" if draft.is_fine() else ""
            self.screen.show(f"? = look again{save}{keep}   q = stop\n")
            answer = tidy(self.screen.ask("Your question: ")).strip()
            if answer == "?":
                return False
            if answer.lower() == "q":
                raise Stop
            if answer == "" and draft.is_fine():
                return True
            if answer.lower() == "k":
                if draft.can_keep():
                    draft.keep()
                    return True
            elif answer:
                draft.new_version(" ".join(answer.split()))


class Draft:
    """A question that is not saved yet, and what the check says about it."""

    def __init__(self, documents, others):
        self.documents = documents
        self.others = others  # the saved questions
        self.question = ""
        self.problem = ""
        self.copied, self.from_title, self.kept = [], [], []
        self.reworded = False

    def new_version(self, question):
        was_flagged = bool(self.copied or self.from_title)
        self.question = question
        self.reworded = self.reworded or was_flagged
        self.copied = copied(question, self.documents)
        self.from_title = from_title(question, self.documents)
        self.problem = ""
        if HINDI_LETTERS.search(question):
            self.problem = "Please use Latin letters only."
        elif len(words(question)) < FEWEST_WORDS:
            self.problem = "This is too short for a question."
        elif double := same_text(question, self.others):
            self.problem = f"Question {int(double[1:])} has the same text already."

    def is_fine(self):
        return bool(self.question) and not (self.problem or self.copied or self.from_title)

    def can_keep(self):
        """A word of the title may stay if it is an ordinary one. Copied words may not."""
        return bool(self.from_title) and not (self.problem or self.copied)

    def keep(self):
        self.kept = self.from_title

    def remarks(self):
        if not self.question:
            return
        yield f"Your version: {self.question}\n"
        if self.problem:
            yield self.problem
        for piece in self.copied:
            yield f'Copied from the document: "{piece}". Please say it in your own words.'
        if self.from_title:
            yield (
                f"In the title: {', '.join(self.from_title)}. The scheme's name or short form must "
                "go. An ordinary word or a place may stay."
            )
        if self.is_fine():
            yield "Nothing is flagged."
        yield ""


def check(writer):
    """Check every saved question again. Returns how many are still flagged."""
    flagged, before = 0, []
    for part in ("dev", "test"):
        rows = writer.read(part)
        for row in rows:
            documents = [writer.documents[i] for i in writer.schemes[row["scheme_id"]]]
            pieces, title = still_flagged(row, documents)
            double = same_text(row["question"], before)
            before.append(row)
            if pieces or title or double:
                flagged += 1
                print(f"{row['id']}: {row['question']}")
                print(f"      copied: {pieces or 'nothing'}, in the title: {title or 'nothing'}")
                if double:
                    print(f"      the same text as {double}")
        kept = sum("kept:" in row["note"] for row in rows)
        reworded = sum("reworded" in row["note"] for row in rows)
        either = sum("kept:" in row["note"] or "reworded" in row["note"] for row in rows)
        print(
            f"{part}: {len(rows)} questions, {either} were flagged while writing: "
            f"{reworded} reworded, {kept} kept a word of the title (some did both)"
        )
    print(f"{flagged} questions are still flagged")
    return flagged


def name(language):
    return {"en": "ENGLISH", "hinglish": "HINGLISH"}[language]


def main():
    parser = argparse.ArgumentParser(description="Write the questions. No search runs here.")
    parser.add_argument("step", nargs="?", choices=["write", "check"], default="write")
    step = parser.parse_args().step
    try:
        import readline  # noqa: F401  the arrow keys work, and "up" brings the last version back
    except ImportError:
        pass
    folders, screen = Folders(), Terminal()
    for needed in (folders.order, folders.schemes):
        if not needed.exists():
            sys.exit(f"{needed.relative_to(folders.root)} is not there yet. It comes in stage 1b.")
    writer = Writer(folders, screen)
    if step == "check":
        sys.exit(1 if check(writer) else 0)
    try:
        end = writer.run()
    except (Stop, KeyboardInterrupt, EOFError):
        end = f"Stopped. {len(writer.written())} questions are saved. Start again to go on."
    screen.clear()
    screen.show(end)


if __name__ == "__main__":
    main()
