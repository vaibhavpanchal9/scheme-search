"""Turn texts into vectors with the model (docs/decisions.md, 2027-01-01 (13)).

    python -m schemesearch.embed download    fetch the model once, into cache/model/
    python -m schemesearch.embed lengths     how many passages are longer than the model can read
    python -m schemesearch.embed passages    the vectors of all passages, for all four settings
    python -m schemesearch.embed dev         the vectors of the dev questions
    python -m schemesearch.embed test        the vectors of the test questions

"lengths" and "passages" are for the frozen documents, not before (log entry 13). "dev" and "test"
stop if the rules of the log are not met (guard.py, log entry 17).

This is the only file that needs the model and the packages of requirements-model.txt. They are
loaded inside the functions, so that the tests can import this file without them. After the download
the model is read from the folder, and the network is not used again.
"""

import argparse
import sys
from pathlib import Path

from schemesearch import guard
from schemesearch.chunk import cut
from schemesearch.corpus import load
from schemesearch.dense import ARTIFACTS, save
from schemesearch.folders import Folders
from schemesearch.questions import read_questions, read_schemes

MODEL = "intfloat/multilingual-e5-small"
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
FOLDER = Path(__file__).resolve().parent.parent / "cache" / "model"
FILES = (  # the weights once, the tokenizer, and the small settings files
    "model.safetensors",
    "config.json",
    "modules.json",
    "sentence_bert_config.json",
    "1_Pooling/config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
)
MOST_TOKENS = 512
BATCH = 32

SETTINGS = [(limit, with_title) for limit in (150, 300) for with_title in (False, True)]


def for_question(question):
    return f"query: {question}"


def for_passage(passage):
    """If the setting adds the title, passage.searched begins with it: it follows the prefix."""
    return f"passage: {passage.searched}"


def name_of(limit, with_title):
    """The name of the saved vectors of one setting, for example passages_150_title."""
    return f"passages_{limit}{'_title' if with_title else ''}"


def download():
    from huggingface_hub import snapshot_download

    # token=False: no account is used, also if this computer has one saved.
    snapshot_download(
        MODEL, revision=REVISION, allow_patterns=list(FILES), local_dir=FOLDER, token=False
    )


def load_model():
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(str(FOLDER), device="cpu", local_files_only=True)
    model.max_seq_length = MOST_TOKENS
    return model


def load_token_counter():
    """Counts tokens with the model's own tokenizer, the two marks at start and end included."""
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(FOLDER, local_files_only=True)
    return lambda text: len(tokenizer(text, truncation=False, verbose=False)["input_ids"])


def embed(model, texts):
    """One vector of length 1 for each text. The texts must have their prefix already."""
    wrong = [text for text in texts if not text.startswith(("query: ", "passage: "))]
    if wrong:
        raise ValueError(f"{len(wrong)} texts have no prefix, the first is {wrong[0][:40]!r}")
    return model.encode(
        list(texts), batch_size=BATCH, normalize_embeddings=True, convert_to_numpy=True
    )


def made_with():
    """What the list in artifacts/ says about how vectors were made."""
    from importlib.metadata import version

    packages = ("torch", "transformers", "sentence-transformers")
    return {"model": MODEL, "revision": REVISION, **{name: version(name) for name in packages}}


def save_passage_vectors(model, documents, folder=ARTIFACTS):
    """One file of vectors for each of the four settings."""
    for limit, with_title in SETTINGS:
        texts = [for_passage(p) for p in cut(documents, limit, with_title)]
        save(name_of(limit, with_title), texts, embed(model, texts), made_with(), folder)
        print(f"{name_of(limit, with_title):20} {len(texts):5} vectors", flush=True)


def save_question_vectors(part, folders, load_model=load_model):
    """The vectors of the dev or the test questions. The guard comes before anything is read."""
    guard.allow_dev(folders) if part == "dev" else guard.allow_test(folders)
    questions = read_questions(folders.part(part), read_schemes(folders.schemes))
    texts = [for_question(q["question"]) for q in questions]
    save(f"questions_{part}", texts, embed(load_model(), texts), made_with(), folders.artifacts)
    print(f"questions_{part}: {len(texts)} vectors")


def count_too_long(texts, count_tokens):
    """How many texts have more tokens than the model reads, and how long the longest one is."""
    lengths = [count_tokens(text) for text in texts]
    return sum(length > MOST_TOKENS for length in lengths), max(lengths)


def lengths(documents, count_tokens):
    """For each of the four settings: passages in all, passages that are too long, the longest."""
    rows = []
    for limit, with_title in SETTINGS:
        texts = [for_passage(p) for p in cut(documents, limit, with_title)]
        too_long, longest = count_too_long(texts, count_tokens)
        rows.append((name_of(limit, with_title), len(texts), too_long, longest))
    return rows


def main():
    parser = argparse.ArgumentParser(description="The model for meaning search.")
    parser.add_argument("step", choices=["download", "lengths", "passages", "dev", "test"])
    step = parser.parse_args().step
    if step == "download":
        download()
        for path in sorted(p for p in FOLDER.rglob("*") if p.is_file() and ".cache" not in p.parts):
            print(f"{path.stat().st_size:>12,} bytes  {path.relative_to(FOLDER)}")
    elif step == "lengths":
        for name, passages, too_long, longest in lengths(load(), load_token_counter()):
            print(f"{name:20} {passages:5} passages, {too_long:4} too long, longest {longest}")
    elif step == "passages":
        save_passage_vectors(load_model(), load())
    else:
        try:
            save_question_vectors(step, Folders())
        except guard.NotAllowed as rule:
            sys.exit(f"Nothing done: {rule}")


if __name__ == "__main__":
    main()
