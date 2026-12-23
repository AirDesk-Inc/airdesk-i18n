#!/usr/bin/env python3
"""Check the website translations in web/. Python 3.8+ standard library only.

  python tools/web.py check            check every language
  python tools/web.py check fr de      check only these languages

web/en.json is the source. Every other file must have the same keys, keep the
{placeholders}, and must not add links, addresses or markup.
"""
import json
import re
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
SOURCE = "en"
# This guidance is translated outside this repository for these languages.
OMITTED = {"ko": {"support-api-errors"}, "ja": {"support-api-errors"}}
CODE_RE = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]+)*$")
PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z][a-zA-Z0-9_]*)\}")
ADDRESS_RE = re.compile(
    r"(?:https?://|www\.)[!-~]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
    r"|\b(?:[a-z0-9-]+\.)+(?:com|net|org|io|kr|app|dev|me|ly|co|xyz|top|site|shop|ru|cn)\b", re.I | re.A)
MARKUP_RE = re.compile(r"</?[a-z!][^>]*>", re.I)
# Grammar prefixes these languages attach to an address ("ku-support@..." is "to support@...").
PREFIXES = {"sn": ("dze",), "xh": ("ku-", "be-", "no-"), "zu": ("ku-", "be-", "ne-")}
HIDDEN_RE = re.compile("[\u202a-\u202e\u2066-\u2069\u0000-\u0008]")


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def load(code):
    return json.loads((WEB / f"{code}.json").read_text(encoding="utf-8"), object_pairs_hook=unique)


def addresses(text):
    return {item.rstrip(".,;:)-").lower() for item in ADDRESS_RE.findall(text)}


def new_addresses(source, value, code):
    known = addresses(source)
    known |= {prefix + item for prefix in PREFIXES.get(code, ()) for item in known}
    return sorted(addresses(value) - known)


def compare(source, value, at, problems):
    if type(source) is not type(value):
        problems.append(f"{at}: expected {type(source).__name__}")
    elif isinstance(source, dict):
        for key in source.keys() - value.keys():
            problems.append(f"{at}/{key}: missing")
        for key in value.keys() - source.keys():
            problems.append(f"{at}/{key}: unknown key")
        for key in source.keys() & value.keys():
            compare(source[key], value[key], f"{at}/{key}", problems)
    elif isinstance(source, list):
        if len(source) != len(value):
            problems.append(f"{at}: expected {len(source)} items, found {len(value)}")
        for index, pair in enumerate(zip(source, value)):
            compare(*pair, f"{at}/{index}", problems)
    elif isinstance(source, str):
        if not value.strip():
            problems.append(f"{at}: empty translation")
        if sorted(PLACEHOLDER_RE.findall(source)) != sorted(PLACEHOLDER_RE.findall(value)):
            problems.append(f"{at}: placeholders differ from English")
        for item in new_addresses(source, value, at.split("/")[0]):
            problems.append(f"{at}: link or address not in English: {item}")
        if MARKUP_RE.search(value) and not MARKUP_RE.search(source):
            problems.append(f"{at}: markup is not allowed")
        if HIDDEN_RE.search(value):
            problems.append(f"{at}: hidden control character")


def check(codes):
    source = load(SOURCE)
    codes = codes or sorted(path.stem for path in WEB.glob("*.json"))
    problems = []
    for code in codes:
        if not CODE_RE.fullmatch(code):
            problems.append(f"{code}: invalid language code")
            continue
        try:
            value = load(code)
        except (OSError, ValueError) as error:
            problems.append(f"{code}: {error}")
            continue
        expected = {key: item for key, item in source.items() if key not in OMITTED.get(code, ())}
        compare(expected, value, code, problems)
    if problems:
        raise SystemExit("\n".join(sorted(problems)))
    print(f"PASS: {len(codes)} website languages")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    if sys.argv[1:2] != ["check"]:
        raise SystemExit(__doc__)
    check(sys.argv[2:])
