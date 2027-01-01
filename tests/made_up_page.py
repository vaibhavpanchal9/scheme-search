"""The made-up files of the page: index.json, test.json and dev.json in web/made-up/ (log entry 20).

    python tests/made_up_page.py

Every scheme, every question and every number here is invented. The files are made by the real scripts,
from a made-up project in a temporary folder. So they have the format of the real ones.
"""

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from schemesearch import dense, evaluate, web_index  # noqa: E402
from schemesearch.chunk import cut, name_of  # noqa: E402
from schemesearch.corpus import load  # noqa: E402
from schemesearch.embed import for_passage, for_question  # noqa: E402
from schemesearch.folders import Folders  # noqa: E402
from schemesearch.questions import QUESTION_COLUMNS, SCHEME_COLUMNS  # noqa: E402

FOLDER = ROOT / "web" / "made-up"
SETTING = (150, False)
NUMBERS = 12  # a made-up vector has so many numbers
SEED = 7

# For each scheme its article, its official page, or both, and one question. Every third one is in
# Hinglish. Long lines are allowed in this file: these are texts.
SCHEMES = {
    "blue-kite": {
        "title": "Blue Kite Sewing Board",
        "article": """The Blue Kite Sewing Board lends sewing machines to widows who want to earn money at \
home. It was set up by the invented state of Marlow in 1998. A machine is lent for two years, and no \
fee is charged. After two years the borrower may buy it for a tenth of its price.
The Board also runs short courses in cutting and stitching. In its first year 412 machines were lent. A \
report of 2006 praised the repair service and criticised the long waiting list in the coastal districts.""",
        "official": """Details
The Blue Kite Sewing Board lends a sewing machine for two years to widows who want to earn at home.
Benefits
A sewing machine, free of charge, for two years. A course of ten days in cutting and stitching. Repairs \
at no cost.
Eligibility
The applicant is a widow. She is between 18 and 60 years old. The income of the family is below Rs. \
1,20,000 a year.
Documents Required
Proof of age, proof of income, and the death certificate of the husband.""",
        "question": "My husband has died and I want to stitch clothes from my house, can I borrow "
        "the equipment?",
    },
    "hill-pupils": {
        "title": "Hill Pupils Travel Mission",
        "article": """The Hill Pupils Travel Mission pays for the way to school in high villages. Pupils \
in villages above 2,000 metres get a free bus pass and two sets of school clothes each year. Where no bus \
can go, the mission pays a family of the village to walk with the children.
The mission was started after a winter in which a third of the pupils missed more than a month of school.""",
        "question": "We live high up in the mountains and the class is far away, who pays the daily "
        "ride for my daughter?",
    },
    "harbour-net": {
        "title": "Harbour Net Renewal Yojana",
        "article": """Harbour Net Renewal Yojana is a scheme of the invented state of Marlow for people \
who fish from small boats. Owners of a registered boat get a new fishing net every second year. The boat \
must be shorter than ten metres.
Old nets are collected at the harbour and made into ropes. The scheme began in 2011 in three harbours and \
now covers the whole coast.""",
        "official": """Details
Owners of a registered boat shorter than ten metres get a new fishing net every second year.
Benefits
One net, or Rs. 6,000 for a net of the owner's choice. The old net is taken back and recycled.
Eligibility
The boat is registered at a harbour of the state. The owner goes to sea on at least 90 days a year.""",
        "question": "samundar me jaane wale chhote boat ke maalik ko naya jaal kab milta hai?",
    },
    "lantern": {
        "title": "Lantern Night School Programme",
        "article": """The Lantern Night School Programme teaches adults to read, to write and to count. \
Classes are held after work, from seven to nine in the evening, in the rooms of the village school. The \
name comes from the lanterns that the first pupils brought with them.
A course takes eight months. Whoever passes the final test gets a certificate that counts as the fifth \
class. Teachers are paid for each evening. In 2019 the programme had 1,340 classes and about 26,000 \
pupils, and two of three were women.""",
        "official": """Details
Free evening classes for adults who have never been to school or who left it early.
Benefits
Classes on five evenings a week for eight months. Books and a lamp are free. A certificate after the test.
Eligibility
Everyone above the age of 18 who has not passed the fifth class.""",
        "question": "i work all day and never learnt reading, is there something for grown ups after "
        "seven o'clock",
    },
    "second-roof": {
        "title": "Second Roof Repair Grant",
        "official": """Details
The grant helps families to repair a roof that was damaged by a storm or by heavy rain.
Benefits
Up to Rs. 35,000 for sheets, tiles and wood. Half of the money is paid before the work starts. The other \
half is paid after a visit by the engineer of the block.
Eligibility
The family owns the house and lives in it. The damage is not older than six months. No member of the \
family has received a grant for a house in the last five years.
Application Process
Offline
The form is given to the office of the block, with two photos of the damage.""",
        "question": "the storm took the sheets off my house last month, how much money will i get to "
        "fix it",
    },
    "clear-well": {
        "title": "Clear Well Water Scheme",
        "article": """The Clear Well Water Scheme tests the water of village wells twice a year, before \
and after the rains. A well with too much salt, iron or arsenic is closed and marked with red paint. The \
village then gets a deeper well or a filter within ninety days.
Volunteers are trained to take the samples. The results are written on a board beside each well. A study \
found that stomach illness fell by a fifth in villages that took part.""",
        "question": "hamare kuen ka paani peene layak hai ya nahi, kaun check karta hai?",
    },
    "grey-shawl": {
        "title": "Grey Shawl Pension",
        "article": """The Grey Shawl Pension is a monthly payment for old people who have no income and no \
children to support them. It is Rs. 1,500 a month from the age of 65, and Rs. 2,000 from the age of 80. \
The money goes to a bank account or is brought to the house by the postman.
The name comes from the shawl that every new member gets in the first winter.""",
        "official": """Details
A monthly pension for old people without income and without support from a family.
Benefits
Rs. 1,500 a month from 65 years. Rs. 2,000 a month from 80 years. A warm shawl in the first winter.
Eligibility
The applicant is 65 years old or older and has lived in the state for ten years. The applicant gets no \
other pension.""",
        "question": "my neighbour is 82, has no children and no money, what pension can she get?",
    },
    "seedling": {
        "title": "Seedling Exchange Yojana",
        "article": """Under the Seedling Exchange Yojana a farmer brings seeds of an old local variety and \
gets young fruit trees for them. One kilogram of seeds is worth twenty trees. The seeds are kept in a seed \
bank, so that the old varieties are not lost.
The yojana is run by the farm college of the invented district of Orrin. Mango, guava and lemon are the \
trees that are asked for most.""",
        "question": "can i get mango plants for my field if i give old seeds from my grandfather",
    },
    "street-cart": {
        "title": "Street Cart Credit Plan",
        "official": """Details
Small loans for people who sell food, vegetables or clothes from a cart in the street.
Benefits
A first loan of up to Rs. 10,000 without security. After it is paid back in time, a second loan of up to \
Rs. 25,000. The interest is four per cent a year.
Eligibility
The seller has a card or a letter from the town. The cart is the main income of the family.
Application Process
Online
The form is filled in at the town's website. Help is given at the market office on Mondays.""",
        "question": "mujhe sabzi ka thela lagana hai, bina guarantee ke kitna udhaar milega?",
    },
    "first-steps": {
        "title": "First Steps Nursery Meals",
        "article": """First Steps Nursery Meals gives a warm meal at noon to children between three and six \
years who go to a village nursery. The meal has rice or bread, lentils, and an egg or a banana. It was \
started because many small children came to the nursery without breakfast.
Each nursery has a cook from the village. The menu hangs on the door, and parents may taste the food.""",
        "official": """Details
A warm meal at noon for children in village nurseries.
Benefits
One meal on each day that the nursery is open. Milk on three days a week.
Eligibility
Children between three and six years who are on the list of a nursery.""",
        "question": "does my four year old get lunch where she plays in the morning",
    },
    "solar-pump": {
        "title": "Solar Pump Lending Circle",
        "official": """Details
Groups of five to ten farmers share a water pump that runs on sunlight.
Benefits
The pump is lent for three seasons. The group pays Rs. 900 a season for the care of the pump. After three \
seasons the group may keep it for half of its price.
Eligibility
Each member farms less than two hectares. The fields lie close to one well or one canal.
Documents Required
A list of the members, a map of the fields, and a letter of the village council.""",
        "question": "diesel is too costly for watering our small fields, can a few of us share "
        "something that runs on the sun?",
    },
    "book-bus": {
        "title": "Village Book Bus",
        "article": """The Village Book Bus is a library on wheels. Four buses visit 260 villages of the \
invented district of Orrin, each village on every second Thursday. Readers may borrow three books, and \
nothing has to be paid. The buses also carry newspapers, school books and a small printer.
The idea came from a teacher who first brought books to her pupils by bicycle.""",
        "question": "hamare gaon me library nahi hai, kitabein ghar le jaane ke liye kya milta hai?",
    },
}

# The questions of dev. In the real project they belong to other schemes than those of the test.
DEV_QUESTIONS = (
    ("grey-shawl", "my grandmother is 70 and has nothing to live on, is there money every month?"),
    ("first-steps", "who gives food to toddlers in the village at lunch time"),
    ("solar-pump", "khet me paani dene ke liye dhoop se chalne wali machine milegi kya?"),
    ("lantern", "can my father learn to write his name after work"),
    ("second-roof", "heavy rain broke the tiles of our house, will someone pay for new ones?"),
)


def files(root):
    """A project like the real one, in a folder of its own."""
    folders = Folders(root)
    for folder in (folders.data, folders.questions):
        folder.mkdir(parents=True)
    articles, pages, pairs, questions = [], [], [], []
    for number, (scheme, made_up) in enumerate(SCHEMES.items(), start=1):
        title = made_up["title"]
        if "article" in made_up:
            doc_id, name = f"wiki-{number}", title.replace(" ", "_")
            url = f"https://example.org/wiki/{name}"
            document = {"doc_id": doc_id, "source": "wikipedia", "title": title, "url": url}
            articles.append({**document, "revision_id": 1000 + number, "text": made_up["article"]})
            pairs.append((scheme, doc_id))
        if "official" in made_up:
            doc_id, url = f"official-{scheme}", f"https://example.org/schemes/{scheme}"
            document = {"doc_id": doc_id, "source": "official", "title": title, "url": url}
            pages.append({**document, "saved_on": "2027-01-01", "text": made_up["official"]})
            pairs.append((scheme, doc_id))
        language = "hinglish" if number % 3 == 0 else "en"
        questions.append((f"q{30 + number:03}", made_up["question"], language, scheme, ""))
    dev = [
        (f"q{number:03}", question, "hinglish" if number % 3 == 0 else "en", scheme, "")
        for number, (scheme, question) in enumerate(DEV_QUESTIONS, start=1)
    ]
    for name, rows in (("wiki.jsonl", articles), ("official.jsonl", pages)):
        text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        (folders.data / name).write_text(text, encoding="utf-8")
    for path, columns, rows in (
        (folders.schemes, SCHEME_COLUMNS, pairs),
        (folders.part("test"), QUESTION_COLUMNS, questions),
        (folders.part("dev"), QUESTION_COLUMNS, dev),
    ):
        text = "".join("\t".join(row) + "\n" for row in [columns, *rows])
        path.write_text(text, encoding="utf-8")
    add_vectors(folders, dict((doc_id, scheme) for scheme, doc_id in pairs), questions, dev)
    return folders


def add_vectors(folders, scheme_of, questions, dev):
    """Each scheme gets a random direction. Its passages and its question lie somewhere near it."""
    random = np.random.default_rng(SEED)
    meaning = {scheme: random.normal(size=NUMBERS) for scheme in SCHEMES}

    def near(scheme, distance):
        vector = meaning[scheme] + distance * random.normal(size=NUMBERS)
        return vector / np.linalg.norm(vector)

    passages = cut(load(folders.data), *SETTING)
    texts = [for_passage(p) for p in passages]
    vectors = [near(scheme_of[p.doc_id], 0.5) for p in passages]
    dense.save(name_of(*SETTING), texts, vectors, {}, folders.artifacts)
    for part, rows in (("test", questions), ("dev", dev)):
        texts = [for_question(question) for _, question, *_ in rows]
        vectors = [near(scheme, 1.1) for _, _, _, scheme, _ in rows]
        dense.save(f"questions_{part}", texts, vectors, {}, folders.artifacts)


def make():
    """The files of the page, as the real scripts make them, with the mark that they are made up."""
    with tempfile.TemporaryDirectory() as folder:
        folders = files(Path(folder) / "project")
        contents = {
            "index.json": web_index.build(load(folders.data), *SETTING),
            "test.json": evaluate.evaluate(folders, "test", SETTING),
            "dev.json": evaluate.evaluate(folders, "dev", SETTING),
        }
    return {name: {"made_up": True, **content} for name, content in contents.items()}


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, content in make().items():
        (FOLDER / name).write_text(evaluate.as_text(content), encoding="utf-8")
        print(f"web/made-up/{name}")
