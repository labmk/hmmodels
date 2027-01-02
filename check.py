#!/usr/bin/env python3
"""Validate models.json against schema hm-models/1 (README.md). Exit 1 with one line per fault.

Run by CI on every push; HMC reads the same file by URL, so a fault caught here is one HMC never
has to refuse.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import re
import sys

SCHEMA = "hm-models/1"
FUNCTIONS = {"text.extract", "text.label", "text.ask", "vision.describe", "vision.extract",
             "embed.text", "embed.image", "ocr"}
CURRENCIES = {"USD", "EUR"}
TEST_KEYS = {"provider", "id", "function", "test", "score", "jobs", "unusable", "tokens_in", "tokens_out", "seconds", "at"}
KEYS = {"provider", "id", "functions", "price", "released", "retires_on", "replacement"}
KIND = re.compile(r"[a-z.]+(@[a-z]+)?")      # a function, and what the test reads when that is not documents
ID = re.compile(r"^[a-z0-9][a-z0-9._:-]*$")


def _date(v) -> bool:
    try:
        datetime.date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def faults(doc: dict, version: str | None = None) -> list[str]:
    out = []
    if doc.get("schema") != SCHEMA:
        out.append(f"schema is {doc.get('schema')!r}, not {SCHEMA!r}")
    if not re.fullmatch(r"\d+\.\d\d\.\d+", str(doc.get("version", ""))):
        out.append("version is not x.yy.z")
    elif version is not None and doc["version"] != version:
        out.append(f"version {doc['version']} differs from VERSION {version}")
    models = doc.get("models")
    if not isinstance(models, list) or not models:
        return out + ["models is not a non-empty list"]
    seen = {}
    for i, m in enumerate(models):
        at = f"models[{i}]"
        if not isinstance(m, dict):
            out.append(f"{at} is not an object")
            continue
        at = f"{m.get('provider')}/{m.get('id')}"
        if set(m) != KEYS:
            out.append(f"{at}: keys {sorted(set(m) ^ KEYS)} missing or unknown")
        if not ID.match(str(m.get("provider", ""))) or not ID.match(str(m.get("id", ""))):
            out.append(f"{at}: provider and id are lower-case names")
        key = (m.get("provider"), m.get("id"))
        if key in seen:
            out.append(f"{at}: listed twice")
        seen[key] = m
        fn = m.get("functions")
        if not isinstance(fn, list) or not fn or not set(fn) <= FUNCTIONS:
            out.append(f"{at}: functions must be a non-empty subset of {sorted(FUNCTIONS)}")
        p = m.get("price")
        if p is not None:
            ok = (isinstance(p, dict) and set(p) == {"in", "out", "currency", "as_of"}
                  and all(isinstance(p.get(k), (int, float)) and p[k] >= 0 for k in ("in", "out"))
                  and p.get("currency") in CURRENCIES and _date(p.get("as_of")))
            if not ok:
                out.append(f"{at}: price is null or {{in, out (per million tokens), currency, as_of}}")
        for k in ("released", "retires_on"):
            if m.get(k) is not None and not _date(m.get(k)):
                out.append(f"{at}: {k} is null or YYYY-MM-DD")
        if m.get("replacement") is not None and not m.get("retires_on"):
            out.append(f"{at}: a replacement without retires_on")
    for (prov, mid), m in seen.items():
        rep = m.get("replacement")
        if rep is None:
            continue
        t = seen.get((prov, rep))
        if t is None:
            out.append(f"{prov}/{mid}: replacement {rep} is not a {prov} model in the file")
        elif rep == mid:
            out.append(f"{prov}/{mid}: replaces itself")
        elif t.get("retires_on") and t["retires_on"] <= m["retires_on"]:
            out.append(f"{prov}/{mid}: replacement {rep} retires first")
    return out + _test_faults(doc.get("tests", []), seen)


def _test_faults(tests, models: dict) -> list[str]:
    """`tests`, the results measure.py writes."""
    if not isinstance(tests, list):
        return ["tests is not a list"]
    out, seen = [], set()
    number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0
    for i, t in enumerate(tests):
        if not isinstance(t, dict) or set(t) != TEST_KEYS:
            out.append(f"tests[{i}]: keys missing or unknown")
            continue
        key = (t["provider"], t["id"], t["function"])
        at = "test of " + "/".join(map(str, key))
        m = models.get(key[:2])
        if not m or not KIND.fullmatch(str(t["function"])) or t["function"].partition("@")[0] not in m["functions"]:
            out.append(f"{at}: no such model and function in the file")
        if key in seen:
            out.append(f"{at}: listed twice")
        seen.add(key)
        if not all(number(t[k]) for k in ("score", "jobs", "unusable", "tokens_in", "tokens_out", "seconds")) \
                or t["score"] > 1 or t["jobs"] < 1 or t["unusable"] > t["jobs"]:
            out.append(f"{at}: a figure is out of range")
        if not isinstance(t["test"], str) or not t["test"] or not _date(t["at"]):
            out.append(f"{at}: test is a name and at is YYYY-MM-DD")
    return out


def main() -> int:
    here = pathlib.Path(__file__).resolve().parent
    doc = json.loads((here / "models.json").read_text())
    found = faults(doc, (here / "VERSION").read_text().strip())
    for f in found:
        print(f)
    print(f"{len(doc.get('models') or [])} models, {len(found)} faults")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
