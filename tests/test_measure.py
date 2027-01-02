"""measure.py: cheapest first, a stronger model only when every cheaper one failed, and nothing asked twice.
`Mt` stands in for HMC's app/modeltest.py."""
import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import check  # noqa: E402
import measure  # noqa: E402

DAY = datetime.date(2031, 1, 1)


class Mt:
    EXAM = {"text.ask": [("question " * 50, {"answer": 1}, None)]}
    REPEATS, FRESH_DAYS, exam = 2, 90, "a"

    def exam_id(self, p):
        return self.exam

    def passed(self, r):
        return r["score"] >= 0.95 and not r["unusable"]


def _model(mid, pin, provider="openai", **kw):
    return {"provider": provider, "id": mid, "functions": ["text.ask"], "released": None, "retires_on": None, "replacement": None,
            "price": {"in": pin, "out": pin * 5, "currency": "USD", "as_of": "2031-01-01"}, **kw}


MODELS = [_model("top", 4.0), _model("mid", 1.0), _model("small", 0.1)]


def _version(provider, mid):
    return ("line", (int(mid[1:]), 0)) if mid[0] == "v" else None


def _walk(good, tests=(), models=MODELS, day=DAY, mt=None, budget=2.0, fail=None, listed=None):
    asked = []

    def ask(provider, mid, function):
        asked.append(mid)
        if fail and mid in fail:
            return {"error": fail[mid], "tokens": (0, 0)}
        return {"score": 1.0 if mid in good else 0.5, "jobs": 2, "unusable": 0, "tokens_in": 400, "tokens_out": 100, "seconds": 1.0,
                "tokens": (800, 200)}
    listed = listed or {"openai": [m["id"] for m in models]}
    out, spent, log = measure.walk(mt or Mt(), _version, models, list(tests), listed, ask, day, budget)
    return asked, out, spent, log


def test_it_climbs_only_past_a_failure():
    assert _walk({"small", "mid", "top"})[0] == ["small"]
    asked, out, spent, _ = _walk({"top"})
    assert asked == ["small", "mid", "top"] and len(out) == 3 and spent > 0


def test_nothing_new_asks_nothing_and_a_pass_is_asked_again_after_90_days():
    out = _walk({"mid"})[1]
    assert _walk({"mid"}, out)[0] == [] and _walk({"mid"}, out)[2] == 0
    later = DAY + datetime.timedelta(days=90)
    assert _walk({"mid"}, out, day=later)[0] == ["mid"]                 # the failed one is not
    assert _walk({"top"}, out, day=later)[0] == ["mid", "top"]          # it got worse: on to the next
    other = Mt()
    other.exam = "b"
    assert _walk({"mid"}, out, mt=other)[0] == ["small", "mid"]


def test_a_cheaper_or_newer_model_is_tested_and_takes_over():
    out = _walk({"mid"})[1]
    asked, now, _, _ = _walk({"mid", "new"}, out, [*MODELS, _model("new", 0.5)])
    assert asked == ["new"] and {t["id"] for t in now} == {"small", "new"}
    lines = [_model("v1", 1.0), _model("v2", 1.0)]
    old = _walk({"v1"}, models=lines[:1])[1]
    assert _walk({"v1", "v2"}, old, lines)[0] == ["v2"]
    asked, now, _, _ = _walk({"v1"}, old, lines)
    assert asked == ["v2"] and {t["id"] for t in now} == {"v1", "v2"}   # the newer one failed: the older stays


def test_a_model_out_of_reach_is_left_out():
    ends, bare = _model("ends", 0.01, retires_on="2031-02-01"), _model("bare", 0.01, price=None)
    assert _walk({"small", "ends", "bare"}, models=[*MODELS, ends, bare])[0] == ["small"]
    assert _walk({"small", "mid"}, listed={"openai": ["mid", "top"]})[0] == ["mid"]


def test_a_refused_model_is_skipped_and_an_outage_never_climbs():
    assert _walk({"mid"}, fail={"small": "HTTP 404: gone"})[0] == ["small", "mid"]
    asked, out, _, log = _walk({"mid"}, fail={"small": "HTTP 529: overloaded, account acme"})
    assert asked == ["small"] and out == [] and "acme" not in " ".join(log) and "HTTP 529" in log[0]
    held = _walk({"small"})[1]
    later = DAY + datetime.timedelta(days=90)
    assert _walk({"small"}, held, day=later, fail={"small": "timed out"})[1] == held        # the old result stays


def test_the_budget_stops_the_climb():
    asked, out, _, log = _walk({"top"}, budget=measure.estimate(Mt(), "text.ask", MODELS[1]["price"]) * 1.2)
    assert asked == ["small", "mid"] and "budget" in log[-1]
    assert _walk({"top"}, out)[0] == ["top"]                            # the next run goes on from there


def test_the_written_file_keeps_its_layout_and_is_valid():
    text = (ROOT / "models.json").read_text()
    doc = json.loads(text)
    assert measure.dump(doc) == text
    m = doc["models"][0]
    row = {"provider": m["provider"], "id": m["id"], "function": m["functions"][0], "test": "a", "score": 1.0, "jobs": 2, "unusable": 0,
           "tokens_in": 1.5, "tokens_out": 2, "seconds": 0.5, "at": "2031-01-01"}
    new = json.loads(measure.dump({**doc, "tests": [row]}))
    assert new == {**doc, "tests": [row]} and check.faults(new) == []
    for bad in ({**row, "score": 2}, {**row, "id": "gpt-none"}, {**row, "at": "soon"}, {**row, "note": "x"}):
        assert len(check.faults({**doc, "tests": [bad]})) == 1
    assert len(check.faults({**doc, "tests": [row, row]})) == 1


def test_a_second_kind_of_a_function_has_its_own_climb_and_row():
    class Two(Mt):
        EXAM = {"text.ask": Mt.EXAM["text.ask"], "text.ask@finance": Mt.EXAM["text.ask"]}
    asked, out, _, _ = _walk({"mid"}, mt=Two())
    assert asked == ["small", "mid"] * 2 and {t["function"] for t in out} == set(Two.EXAM)
    doc = json.loads((ROOT / "models.json").read_text())
    m = doc["models"][0]
    row = {"provider": m["provider"], "id": m["id"], "function": m["functions"][0] + "@finance", "test": "a", "score": 1.0, "jobs": 2,
           "unusable": 0, "tokens_in": 1, "tokens_out": 2, "seconds": 0.5, "at": "2031-01-01"}
    assert check.faults({**doc, "tests": [row]}) == []
    assert len(check.faults({**doc, "tests": [{**row, "function": "ocr@finance"}, {**row, "function": "text.ask@a@b"}]})) == 2


def test_prior_results_and_the_version():
    a, b = {"provider": "p", "id": "m", "function": "f", "at": "2031-01-01"}, {"provider": "p", "id": "m", "function": "f", "at": "2031-01-02"}
    assert measure.merge([a], [b]) == [b] and measure.merge([b], [a]) == [b] and measure.merge([], [a]) == [a]
    assert [measure.bump(v) for v in ("0.02.5", "0.02.9", "0.99.9")] == ["0.02.6", "0.03.0", "1.00.0"]
