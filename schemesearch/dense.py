"""Meaning search on saved vectors (docs/decisions.md, 2027-01-01 (13)).

A vector is a list of 384 numbers that a model made from a text. Texts with a similar meaning have
vectors that point in a similar direction. This file compares vectors. It does not need the model:
that is only in embed.py. So CI can repeat every result from the saved vectors.
"""

import hashlib
import json
from pathlib import Path

import numpy as np

from schemesearch.ranking import rank

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"
LIST = "vectors.json"  # what each file of vectors was made from
DECIMALS = 6


class Dense:
    def __init__(self, doc_ids, vectors):
        """Row n of the vectors belongs to passage n, and passage n to the document doc_ids[n]."""
        if len(doc_ids) != len(vectors):
            raise ValueError(f"{len(doc_ids)} passages and {len(vectors)} vectors")
        self.doc_ids = list(doc_ids)
        self.vectors = np.asarray(vectors, dtype=np.float64)

    def scores(self, question):
        """The dot product of the question's vector with every passage, rounded to 6 decimals."""
        products = self.vectors @ np.asarray(question, dtype=np.float64)
        return dict(enumerate(products.round(DECIMALS).tolist()))

    def rank(self, question):
        """Every document is ranked: each one is near or far, none shares "nothing"."""
        return rank(self.doc_ids, self.scores(question))


# --- Saving and loading ---------------------------------------------------------------------------


def sha256_of_texts(texts):
    """One fingerprint for a list of texts in their order. Any change in any text changes it."""
    return hashlib.sha256(json.dumps(list(texts), ensure_ascii=False).encode("utf-8")).hexdigest()


def read_list(folder):
    path = Path(folder) / LIST
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(name, texts, vectors, made_with, folder=ARTIFACTS):
    """Write <name>.npy, and its line in the list. texts are exactly what the model has read."""
    vectors = np.asarray(vectors, dtype=np.float32)
    if vectors.ndim != 2 or len(vectors) != len(texts):
        raise ValueError(f"{len(texts)} texts and vectors of the shape {vectors.shape}")
    if not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5):
        raise ValueError("a vector does not have length 1")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.npy"
    np.save(path, vectors, allow_pickle=False)
    entries = read_list(folder)
    entries[name] = {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "rows": len(vectors),
        "numbers_per_row": vectors.shape[1],
        "sha256_of_texts": sha256_of_texts(texts),
        **made_with,
    }
    text = json.dumps(dict(sorted(entries.items())), indent=1) + "\n"
    (folder / LIST).write_text(text, encoding="utf-8")


def load(name, texts, folder=ARTIFACTS):
    """The saved vectors, but only if the file is unchanged and was made from these texts."""
    entry = read_list(folder).get(name)
    if entry is None:
        raise ValueError(f"there are no saved vectors with the name {name}")
    path = Path(folder) / entry["file"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"{path.name} is not the file that was saved")
    if sha256_of_texts(texts) != entry["sha256_of_texts"]:
        raise ValueError(f"{path.name} was made from other texts")
    return np.load(path, allow_pickle=False)
