#!/usr/bin/env python3
"""Reject a brief that says anything the request does not say.

    {"request": str,                                  verbatim
     "artifact": {"value", "quote"},                  value = artifact type
     "subject":  {"value", "quote"},                  optional
     "must" | "allowed" | "forbidden" | "vague": [{"value", "quote"}],
     "effects": [{"value", "quote", "scope"}],        scope = one surface
     "missing": [{"value"}]}                          never a quote

Every quote is copied from the request, whole words, on one line. Every
word and number of a value appears in its quote (inflection aside), so a
real quote cannot carry an invented fact. `artifact.value` and `scope`
are the author's own wording and only need to be one line.

CLI: validate_brief.py <brief.json | ->    exit 0 PASS, exit 2 FAIL.
"""
import json
import re
import sys

from common import (CLAUSE, GLOBAL_SCOPE, LINE_BREAK, NEGATION, fold, negated,
                    words)

GROUNDED = ("subject", "must", "allowed", "forbidden", "effects", "vague")
LISTS = ("must", "allowed", "forbidden", "effects", "vague", "missing")
FUNCTION_WORDS = frozenset(
    "a an the of to in on for with and or il lo la i gli le un una di da del "
    "della dei delle per con e o su nel nella".split())
NEGATION_WORDS = frozenset(
    "no non not never without avoid senza niente mai evita evitare "
    "don t do".split())

PERMISSION = re.compile(r"\b(?:ok|okay|fine|allowed|welcome|va bene|"
                        r"vanno bene|si puo|si possono|ammess\w+)\b")
DISLIKE = re.compile(r"\b(?:hate|dislike|ban|banned|forbid\w*|prohibit\w*|zero|"
                     r"skip|drop|remove|exclud\w*|stop|less|odi\w|detest\w*|"
                     r"basta|togli\w*|esclu\w*|proibit\w*|meno|nemmeno|neanche|"
                     r"tranne|except|nothing|none|isn t|aren t|can t|cannot|"
                     r"shouldn t|mustn t)\b")


def _same_word(a, b):
    if a == b:
        return True
    if a.isdigit() or b.isdigit():
        return False
    stem = max(4, min(len(a), len(b)) - 2)
    return (a[:stem] == b[:stem] and len(a) >= stem and len(b) >= stem
            and abs(len(a) - len(b)) <= 3)


def _whole_word_positions(quote, request):
    start = request.find(quote)
    while start != -1:
        end = start + len(quote)
        left = start == 0 or not (request[start - 1].isalnum()
                                  and quote[0].isalnum())
        right = end == len(request) or not (request[end].isalnum()
                                            and quote[-1].isalnum())
        if left and right:
            yield start
        start = request.find(quote, start + 1)


def _prohibited(request, start):
    """True if a negation in the same clause governs this position."""
    before = CLAUSE.split(fold(request[:start]))[-1]
    cues = list(NEGATION.finditer(before))
    return bool(cues) and len(before[cues[-1].end():].split()) <= 2


def _ruled_out(quote, request, start):
    """True if the sentence around the quote rules something out. A quote
    that itself grants permission never does."""
    if not negated(quote) and PERMISSION.search(fold(quote)):
        return False
    left = max(request.rfind(c, 0, start) for c in ".;!?\n") + 1
    ends = [i for i in (request.find(c, start + len(quote))
                        for c in ".;!?\n") if i != -1]
    sentence = request[left:min(ends)] if ends else request[left:]
    return negated(sentence) or bool(DISLIKE.search(fold(sentence)))


def _figures(text):
    """Numbers with their decimals, and currency signs: 1.5 is not 5.1."""
    return [re.sub("[:,]", ".", f) for f in
            re.findall(r"\d+(?:[.,:]\d+)*|[$\u20ac\u00a3\u00a5]", text)]


def _check(kind, label, entry, request):
    if not isinstance(entry, dict):
        return ["%s: must be an object" % label]
    required = {"missing": ["value"],
                "effects": ["value", "quote", "scope"]}.get(
                    kind, ["value", "quote"])
    out = []
    for key in sorted(set(entry) - set(required)):
        out.append("%s: unexpected %r%s" % (
            label, key, " (a missing item is not in the request)"
            if kind == "missing" else ""))
    for key in required:
        text = entry.get(key)
        if not isinstance(text, str) or not text.strip():
            out.append("%s: %r must be a non-empty string" % (label, key))
        elif LINE_BREAK.search(text):
            out.append("%s: %r must be a single line" % (label, key))
    if out or kind == "missing" or request is None:
        return out

    value, quote = entry["value"], entry["quote"]
    positions = list(_whole_word_positions(quote, request))
    if not positions:
        return ["%s: quote %r is not a literal, whole-word part of the "
                "request" % (label, quote)]
    if kind in GROUNDED:
        figures = [f for f in _figures(value) if f not in _figures(quote)]
        if figures:
            out.append("%s: value %r states %s, which its quote %r does not; "
                       "copy figures and currency exactly" % (
                           label, value, ", ".join(figures), quote))
        quoted = words(quote)
        skip = FUNCTION_WORDS | (NEGATION_WORDS if kind == "forbidden"
                                 else frozenset())
        invented = [w for w in words(value) if w not in skip
                    and not any(_same_word(w, x) for x in quoted)]
        if invented:
            out.append("%s: value %r adds %s, which its quote %r does not "
                       "say; use the request's own words" % (
                           label, value, ", ".join(invented), quote))
    if kind in ("must", "allowed", "effects") and not negated(value) and (
            negated(quote) or all(_prohibited(request, p)
                                  for p in positions)):
        out.append("%s: the request prohibits %r; move it to 'forbidden'"
                   % (label, value))
    if kind == "forbidden" and not any(_ruled_out(quote, request, p)
                                       for p in positions):
        out.append("%s: nothing in the request rules out %r; quote the words "
                   "that do, or move it to 'allowed'" % (label, value))
    if kind == "forbidden" and not GLOBAL_SCOPE.search(fold(value)):
        # "no glass everywhere" sets a limit; "no glass" is a ban.
        tails = [CLAUSE.split(fold(request[p + len(quote):]))[0].split()[:3]
                 for p in positions]
        if GLOBAL_SCOPE.search(fold(quote)) or all(
                GLOBAL_SCOPE.match(" ".join(t)) for t in tails):
            out.append("%s: the request sets a limit on %r, not a ban; keep "
                       "the word for 'everywhere' in value and quote"
                       % (label, value))
    return out


def validate_brief(brief):
    """List of error strings; empty means valid."""
    if not isinstance(brief, dict):
        return ["brief must be a JSON object"]
    errors = ["unknown key: %r" % key for key in sorted(
        set(brief) - {"request", "artifact", "subject"} - set(LISTS))]
    request = brief.get("request")
    if not isinstance(request, str) or not request.strip():
        errors.append("'request' must be a non-empty string")
        request = None
    if "artifact" not in brief:
        errors.append("'artifact' is required")
    for key in ("artifact", "subject"):
        if key in brief:
            errors += _check(key, key, brief[key], request)
    for key in LISTS:
        entries = brief.get(key, [])
        if not isinstance(entries, list):
            errors.append("%r must be a list" % key)
            continue
        for i, entry in enumerate(entries):
            errors += _check(key, "%s[%d]" % (key, i), entry, request)
    return errors


def read_brief(path):
    if path == "-":
        return json.load(sys.stdin)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        errors = ["usage: validate_brief.py <brief.json | ->"]
    else:
        try:
            errors = validate_brief(read_brief(argv[0]))
        except (OSError, ValueError) as exc:
            errors = ["cannot read brief: %s" % exc]
    print(json.dumps({"status": "FAIL", "errors": errors} if errors
                     else {"status": "PASS"}, ensure_ascii=False, indent=1))
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
