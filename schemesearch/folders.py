"""Where the files are. The tests use the same names inside a folder of their own."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Folders:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.data = self.root / "data"
        self.questions = self.root / "questions"
        self.artifacts = self.root / "artifacts"
        self.results = self.root / "results"
        self.schemes = self.data / "schemes.tsv"
        self.order = self.questions / "order.md"
        self.skipped = self.questions / "skipped.tsv"

    def part(self, name):
        """The question file of "dev" or "test"."""
        return self.questions / f"{name}.tsv"
