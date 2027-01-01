"""The parser for the saved official pages, on a small made-up page.

No test needs a real saved page: those stay out of git (docs/decisions.md, 2027-01-01 (4)). The
made-up page is built like the three pilot pages: the logo in the first h1, small windows with
headings, the title twice, an id for each part, and sentences cut into many spans.
"""

import quopri

import pytest

from schemesearch import parse_official as po

URL = "https://www.myscheme.gov.in/schemes/made-up"

HTML = """<!DOCTYPE html><html lang="en"><head><title>Umbrella Help</title>
<style>.a { color: red }</style></head><body><div id="__next">
<h3>Are you sure you want to sign out?</h3>
<h1><button><img alt="logo"></button></h1>
<ul><li><span>Details</span></li><li><span>Benefits</span></li></ul>
<div id="scrollDiv"><h3>You need to sign in</h3>
<h3>Ministry of Rain</h3><h1 title="Umbrella Help">Umbrella Help (A&amp;B)</h1>
<div id="details"><div><h3>Details</h3><div><span><span>The scheme gives </span><strong>one
 umbrella</strong><span>.</span></span></div><div><span>\ufeff</span></div></div></div>
<div id="benefits"><div><h3>Benefits</h3><div>\u20b9\u00a0500<br>once a year</div>
<table><tr><th>Age</th><th>Money</th></tr><tr><td>60</td><td>\u20b9500</td></tr></table></div></div>
<div id="eligibility"><div><h3>Eligibility</h3><ul><li>Farmers.</li><li>Age <em>60</em>+.</li></ul>
<button>Check Eligibility</button></div></div>
<div id="faqs"><div><h3>Frequently Asked Questions</h3>
<p>Who pays?</p><div>The state.</div></div></div>
<div id="sources"><h3>Sources And References</h3><a>Guidelines</a></div>
<div id="feedback"><h3>Ok</h3><span>Was this helpful?</span></div>
</div><h1>Umbrella Help (A&amp;B)</h1><script>var x = "not text";</script></div></body></html>"""


def saved_page(html=HTML, url=URL, date="Thu, 31 Dec 2026 20:00:00 +0000"):
    """A file as Chrome's "Webpage, Single File" writes it, with a chat window as a second page."""

    def part(address, text):
        head = "Content-Type: text/html\r\nContent-Transfer-Encoding: quoted-printable\r\n"
        body = quopri.encodestring(text.encode("utf-8")).decode("ascii")
        return f"------cut\r\n{head}Content-Location: {address}\r\n\r\n{body}\r\n"

    top = (
        f"From: <Saved by Blink>\r\nSnapshot-Content-Location: {url}\r\nSubject: Umbrella\r\n"
        f"Date: {date}\r\nMIME-Version: 1.0\r\n"
        'Content-Type: multipart/related; type="text/html"; boundary="----cut"\r\n\r\n'
    )
    chat = part("https://chat.example/window", "<h1>Chat</h1><div id='details'>Ask me</div>")
    return (top + chat + part(url, html) + "------cut--\r\n").encode("utf-8")


def test_it_reads_every_part_and_nothing_else():
    document = po.parse(saved_page())
    assert document["title"] == "Umbrella Help (A&B)"
    assert document["text"] == (
        "Details\nThe scheme gives one umbrella.\n\n"
        "Benefits\n\u20b9 500\nonce a year\nAge Money\n60 \u20b9500\n\n"
        "Eligibility\nFarmers.\nAge 60+.\n\n"
        "Frequently Asked Questions\nWho pays?\nThe state."
    )
    assert po.problems(document) == [] and document["unknown"] == []


def test_small_windows_inside_a_part_are_left_out():
    # On one page of the site they stand there, hidden (log entry 25).
    window = """<div class="fixed hidden"><h3>You need to sign in</h3><button>Ok</button></div>
<div class="fixed hidden"><h3><div><span>Already started.</span><span>Visit <a>this</a></span></div>
</h3></div><h3>Apply Now</h3><div><button>Go</button></div>"""
    html = HTML.replace("<p>Who pays?</p>", f"<p>Who pays?</p>{window}")
    assert html != HTML
    assert po.parse(saved_page(html)) == po.parse(saved_page())


def test_it_keeps_the_address_and_the_indian_date_of_saving():
    document = po.parse(saved_page())
    assert document["url"] == URL
    assert document["saved_on"] == "2027-01-01"  # 20:00 in London is half past one the next day


def test_a_part_that_had_not_loaded_is_a_problem():
    after_heading = HTML.index("<h3>Benefits</h3>") + len("<h3>Benefits</h3>")
    html = HTML[:after_heading] + HTML[HTML.index("</table>") + len("</table>") :]
    assert po.problems(po.parse(saved_page(html))) == ["the part 'benefits' is missing or empty"]


def test_a_part_with_a_new_name_is_reported_and_not_lost_in_silence():
    html = HTML.replace('<div id="sources">', '<div id="contact-office"><h3>Office</h3></div><div>')
    assert po.parse(saved_page(html))["unknown"] == ["contact-office"]


def test_a_page_that_is_no_scheme_is_a_problem():
    document = po.parse(saved_page(url="https://www.myscheme.gov.in/search"))
    assert po.problems(document) == [
        "the address is not that of a scheme: https://www.myscheme.gov.in/search"
    ]


def test_a_file_that_chrome_did_not_save_as_a_single_file_is_refused():
    with pytest.raises(ValueError, match="Single File"):
        po.parse(HTML.encode("utf-8"))


@pytest.mark.parametrize(
    ("name", "fits"),
    [
        ("agriculture_1_pm-kisan.mhtml", True),
        ("health_1_Medical-Assistance-(APB_OCWWB).mhtml", True),
        ("agriculture_pm-kisan.mhtml", False),
        ("agriculture_1_pm-kisan.html", False),
        ("PM-KISAN.mhtml", False),
    ],
)
def test_the_name_needs_category_and_position(name, fits):
    assert bool(po.FILE_NAME.fullmatch(name)) is fits


def test_the_check_of_a_folder_counts_problems_and_names_a_scheme_saved_twice(tmp_path, capsys):
    (tmp_path / "rain_1_umbrella.mhtml").write_bytes(saved_page())
    (tmp_path / "sun_2_umbrella.mhtml").write_bytes(saved_page())
    (tmp_path / "rain_2_other.html").write_text("x")
    (tmp_path / ".DS_Store").write_text("x")
    assert po.check(tmp_path) == 1
    out = capsys.readouterr().out
    assert "the same scheme as rain_1_umbrella.mhtml" in out
    assert "3 files, 1 different schemes, 1 with a problem" in out
