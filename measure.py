#!/usr/bin/env python3
"""Test the cloud models once for every HMC and write the results to `tests` of models.json.

  HMC=<checkout of labmk/HMC> OPENAI_API_KEY=… ANTHROPIC_API_KEY=… python3 measure.py [--prior FILE]

Per provider and function the cheapest model is tested first and the next one only when it fails, so
a stronger model costs money only where every cheaper one is not good enough. The jobs, the calls
and the grading are HMC's own (app/modeltest.py), so a model is tested the way HMC uses it.

A run tests what has no result: a new model, a new price that changes the order, a changed test, or a
pass older than FRESH_DAYS. With nothing to do it calls only the providers' model lists, which are
free. A run spends at most BUDGET; the next one continues.

--prior: a models.json whose results were paid for and not merged yet.
Output: models.json when results changed, `news.md` when a provider lists a model the file lacks. Exit 1
when a provider was not reached; the other one's results are written all the same."""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
KEYS = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}
BUDGET = 2.0        # USD per run, by the prices in the file
THINKING = 700      # output tokens assumed beside the answer, for the estimate before a call
SKIP = re.compile(r"HTTP (400|403|404)\b")     # this model is refused; anything else stops the provider's run


def estimate(mt, function: str, price: dict) -> float:
    """USD the test of one function is expected to cost."""
    return sum(price["in"] * (1200 if pic else len(prompt) / 3) + price["out"] * (len(json.dumps(want)) / 3 + THINKING)
               for prompt, want, pic in mt.EXAM[function]) * mt.REPEATS / 1e6


def ladder(mt, version, models: list[dict], provider: str, function: str, listed: list[str]) -> list[dict]:
    """The models to try, cheapest first and of two equal ones the newer version first. function: a key of
    HMC's EXAM, as `text.extract` or, for what some apps read, `text.extract@finance`."""
    able = [m for m in models if m["provider"] == provider and function.partition("@")[0] in m["functions"] and m["id"] in listed
            and m["price"] and m["price"]["currency"] == "USD" and not m["retires_on"]]
    def order(m):
        v = version(provider, m["id"])
        return estimate(mt, function, m["price"]), tuple(-n for n in v[1]) if v else (0, 0), m["id"]
    return sorted(able, key=order)


def fresh(mt, row: dict | None, function: str, today: datetime.date) -> bool:
    """A result of this test that still counts. A pass is what people use, so it is asked again; a fail stays."""
    return bool(row) and row["test"] == mt.exam_id(function) and (
        not mt.passed(row) or (today - datetime.date.fromisoformat(row["at"])).days < mt.FRESH_DAYS)


def walk(mt, version, models: list[dict], tests: list[dict], listed: dict, ask, today: datetime.date,
         budget: float = BUDGET) -> tuple[list[dict], float, list[str]]:
    """(the new `tests`, USD spent, log lines). listed: {provider: ids}, a provider that did not answer
    left out. ask(provider, model, function) -> modeltest.measure's answer."""
    have = {(t["provider"], t["id"], t["function"]): t for t in tests}
    spent, log, down = 0.0, [], set()
    for function in mt.EXAM:
        for provider in listed:
            path, done = [], False
            for m in ladder(mt, version, models, provider, function, listed[provider]):
                k = (provider, m["id"], function)
                if not fresh(mt, have.get(k), function, today):
                    if provider in down:
                        break
                    if spent + estimate(mt, function, m["price"]) > budget:
                        log.append(f"{m['id']} {function}: left for the next run, budget used")
                        break
                    r = ask(*k)
                    tin, tout = r.pop("tokens")
                    spent += (m["price"]["in"] * tin + m["price"]["out"] * tout) / 1e6
                    if "error" in r:
                        why = re.match(r"HTTP \d+", r["error"])        # the log is public and a provider's text names the account
                        log.append(f"{m['id']} {function}: not tested, {why[0] if why else 'no answer'}")
                        if SKIP.search(r["error"]):
                            continue
                        down.add(provider)
                        break
                    have[k] = {"provider": provider, "id": m["id"], "function": function, "test": mt.exam_id(function),
                               **r, "at": today.isoformat()}
                    log.append(f"{m['id']} {function}: {r['score']:.1%} right, {r['unusable']} unusable, "
                               f"{'passed' if mt.passed(r) else 'failed'}")
                path.append(k)
                if mt.passed(have[k]):
                    done = True
                    break
            if done:        # what is no longer on the way to the pass is not part of the answer
                for k in [k for k in have if k[0] == provider and k[2] == function and k not in path]:
                    del have[k]
    return sorted(have.values(), key=lambda t: (t["function"], t["provider"], t["id"])), spent, log


def merge(tests: list[dict], prior: list[dict]) -> list[dict]:
    """`tests` with the newer rows of `prior`."""
    have = {(t["provider"], t["id"], t["function"]): t for t in tests}
    for t in prior:
        k = (t["provider"], t["id"], t["function"])
        if k not in have or have[k]["at"] < t["at"]:
            have[k] = t
    return list(have.values())


def dump(doc: dict) -> str:
    """models.json in the layout a person edits: three lines a model, one line a result."""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    def price(p):
        return "null" if p is None else ('{"in": %.2f, "out": %.2f' % (p["in"], p["out"]) if all(round(p[k], 2) == p[k] for k in ("in", "out"))
                                         else '{"in": %s, "out": %s' % (j(p["in"]), j(p["out"]))) + f', "currency": {j(p["currency"])}, "as_of": {j(p["as_of"])}}}'
    models = ",\n".join(
        f'    {{"provider": {j(m["provider"])}, "id": {j(m["id"])}, "functions": {j(m["functions"])},\n     "price": {price(m["price"])},\n'
        f'     "released": {j(m["released"])}, "retires_on": {j(m["retires_on"])}, "replacement": {j(m["replacement"])}}}' for m in doc["models"])
    tests = ",\n".join("    " + j(t) for t in doc.get("tests", []))
    return (f'{{\n  "schema": {j(doc["schema"])},\n  "version": {j(doc["version"])},\n  "models": [\n{models}\n  ]'
            + (f',\n  "tests": [\n{tests}\n  ]' if tests else "") + "\n}\n")


def bump(version: str) -> str:
    x, y, z = (int(n) for n in version.split("."))
    y, z = (y, z + 1) if z < 9 else (y + 1, 0)
    return f"{x + y // 100}.{y % 100:02d}.{z}"


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--prior", type=pathlib.Path)
    prior = a.parse_args().prior
    sys.path.insert(0, os.environ["HMC"])
    from app import web  # noqa: F401  (first: it imports HMC's modules in the order their cycle needs)
    from app import modelnew, modelreview, models as hmc, modeltest as mt

    doc = json.loads((HERE / "models.json").read_text())
    keys = {p: os.environ.get(name) for p, name in KEYS.items()}
    for p in (p for p, k in keys.items() if not k):
        print(f"{p}: no key in {KEYS[p]}, not tested")
    lists = {p: modelreview.LISTS[p](k) for p, k in keys.items() if k}
    for p in (p for p, ids in lists.items() if ids is None):
        print(f"{p}: the key was refused or the provider did not answer")
    listed = {p: ids for p, ids in lists.items() if ids is not None}
    if not listed:
        print("no provider to test with")
        return 1

    before, pics = doc.get("tests", []), mt._pictures()
    start = merge(before, json.loads(prior.read_text()).get("tests", []) if prior and prior.is_file() else [])
    today = datetime.datetime.now(datetime.timezone.utc).date()
    tests, spent, log = walk(mt, modelnew.parse, doc["models"], start, listed,
                             lambda p, m, f: mt.measure(None, hmc._row(p, m), keys[p], f, pics), today)
    print("\n".join(log) or "nothing to test")
    print(f"about {spent:.2f} USD spent")
    if tests != before:
        version = bump(doc["version"])
        (HERE / "models.json").write_text(dump({**doc, "version": version, "tests": tests}))
        (HERE / "VERSION").write_text(version + "\n")
        log_md = HERE / "CHANGELOG.md"
        log_md.write_text(log_md.read_text().replace("# Changelog\n", f"# Changelog\n\n## {version}\n\n- Model test results of {today}.\n", 1))

    news = []
    for p, ids in listed.items():
        known = {m["id"]: m["functions"] for m in doc["models"] if m["provider"] == p}
        news += [f"- `{p}/{m}`: {', '.join(f'`{f}`' for f in fns)}" for m, fns in modelnew.newer(p, ids, known)]
    if news:
        (HERE / "news.md").write_text("The providers list these models and `models.json` has no price for them, so they are not tested. "
                                      "Add each with its price from the provider's price page.\n\n" + "\n".join(news) + "\n")
        print("new models:", *news, sep="\n")
    return 0 if len(listed) == len(KEYS) else 1


if __name__ == "__main__":
    sys.exit(main())
