import copy
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import check  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOC = json.loads((ROOT / "models.json").read_text())


def _doc():
    return copy.deepcopy(DOC)


def test_the_published_file_is_valid():
    assert check.faults(DOC, (ROOT / "VERSION").read_text().strip()) == []


def test_version_must_match_the_repo():
    assert any("differs" in f for f in check.faults(_doc(), "9.99.9"))


def test_replacement_must_be_in_the_file():
    d = _doc()
    d["models"][6]["replacement"] = "gpt-9"
    assert any("not a openai model in the file" in f for f in check.faults(d))


def test_replacement_that_retires_first_is_refused():
    d = _doc()
    d["models"][6]["replacement"] = "gpt-5-mini"   # both end 2026-12-11
    assert any("retires first" in f for f in check.faults(d))


def test_replacement_needs_a_date():
    d = _doc()
    d["models"][0]["replacement"] = "gpt-4o"
    assert any("without retires_on" in f for f in check.faults(d))


def test_bad_price_date_and_function():
    d = _doc()
    d["models"][0]["price"]["as_of"] = "11/06/2026"
    d["models"][1]["retires_on"] = "soon"
    d["models"][2]["functions"] = ["text.dream"]
    assert len(check.faults(d)) == 3


def test_duplicate_and_unknown_key():
    d = _doc()
    d["models"].append(copy.deepcopy(d["models"][0]))
    d["models"][1]["notes"] = "x"
    found = check.faults(d)
    assert any("listed twice" in f for f in found) and any("unknown" in f for f in found)
