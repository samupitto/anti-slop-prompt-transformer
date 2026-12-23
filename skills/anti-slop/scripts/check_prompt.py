#!/usr/bin/env python3
"""Check the written prompt before anyone builds from it.

    check_prompt.py --brief <brief.json> <prompt.md>

The builder sees nothing but this file, so it must quote the request word
for word, restate every demand and ban, say when the work is finished, and
be a written prompt rather than the compiled notes. Exit 0 PASS, prints the
next step. Exit 2 FAIL, lists what to fix.
"""
import argparse
import json
import os
import re
import sys

from validate_brief import (FUNCTION_WORDS, NEGATION_WORDS, _same_word,
                            read_brief)
from common import negated, words

NOTES_TITLE = "# Notes for prompt.md"
NOTES_MARKS = (NOTES_TITLE, "<<<REQUEST_DATA>>>", "(cannot be waived)",
               "## Aesthetic defaults to avoid", "## Verification gate (show")
# An order to show the gap on the page; a line that forbids it is fine.
VISIBLE_TODO = re.compile(r"\b(?:TODO|TBD)\b|(?i:\bda (?:completare|inserire|"
    r"definire)\b|\bto be (?:completed|confirmed|defined)\b)")
ORDER = re.compile(r"(?i)\b(?:write|show|put|use|add|insert|leave|mark|display|"
                   r"print|place|scriv\w+|mostr\w+|mett\w+|usa\w*|inseri\w+|"
                   r"lasci\w+|segn\w+|indic\w+|aggiung\w+)\b")
CONDITION = re.compile(r"(?i)[,:]|\b(?:where|when|if|until|for|dove|quando|se|"
                       r"finch\S|per)\b")
MIN_WORDS, MAX_WORDS = 150, 800
MIN_DONE, MAX_DONE = 4, 10


def _flat(text):
    """One line, without Markdown quote marks."""
    return " ".join(re.sub(r"(?m)^\s*>+ ?", "", text).split())


def _content(text):
    return [w for w in words(text)
            if w not in FUNCTION_WORDS and w not in NEGATION_WORDS]


def _restated(value, body):
    wanted = _content(value)
    found = [any(_same_word(w, b) for b in body) for w in wanted]
    numbers = all(ok for w, ok in zip(wanted, found) if w.isdigit())
    return not wanted or (numbers and sum(found) * 2 >= len(wanted))


def _rest_lines(prompt, request):
    """The prompt without its quoted request, line by line."""
    return "\n".join(line for line in prompt.splitlines()
                     if not (line.lstrip().startswith(">")
                             or _flat(line) and _flat(line) in request))


def _orders_todo(sentence):
    """False when every marker in the sentence is ruled out: "no TODO", "TODO
    never appears", "do not show dashes, TODO or empty frames". True for "write
    TODO where the price is not known" and "if it is not known, write TODO"."""
    for mark in VISIBLE_TODO.finditer(sentence):
        before = sentence[:mark.start()]
        orders = list(ORDER.finditer(before))
        if orders:  # only the clause that gives the order counts
            start = orders[-1].start()
            before = before[max(before.rfind(c, 0, start) for c in ",:") + 1:]
        after = CONDITION.split(sentence[mark.end():])[0]
        if not (negated(before) or negated(after)):
            return True
    return False


def check_prompt(brief, prompt):
    errors = []

    def fail(code, message):
        errors.append({"code": code, "message": message})

    for mark in NOTES_MARKS:
        if mark in prompt:
            fail("compiler-notes", "contains %r: this is the compiled notes. "
                 "Write the prompt in your own words from them." % mark)
            break
    request, flat = _flat(brief["request"]), _flat(prompt)
    if request not in flat:
        fail("request-missing", "quote the request in full, word for word, "
             "typos included")
    rest = flat.replace(request, " ", 1)
    body = set(words(rest))
    for key in ("must", "forbidden", "effects"):
        for entry in brief.get(key) or []:
            if not _restated(entry["value"], body):
                fail("requirement-missing", "%s %r appears only in the quoted "
                     "request, or not at all: restate it as a requirement"
                     % (key, entry["value"]))
    for sentence in re.split(r"(?<=[.;!?])\s+|\n", _rest_lines(prompt, request)):
        if _orders_todo(sentence):
            fail("visible-todo", "%r puts an unfinished marker on the page: "
                 "ask the user, leave the block out until the fact arrives, "
                 "or use sample content labelled once"
                 % sentence.strip()[:120])
            break
    done = len(re.findall(r"(?m)^\s*[-*] \[ \] \S", prompt))
    if not MIN_DONE <= done <= MAX_DONE:
        fail("done-list", "%d checkable lines written as '- [ ] ...'; use "
             "%d to %d" % (done, MIN_DONE, MAX_DONE))
    size = len(rest.split())
    demands = sum(len(brief.get(k) or []) for k in ("must", "forbidden"))
    limit = MAX_WORDS + 25 * max(0, demands - 8)
    if size < MIN_WORDS:
        fail("too-short", "%d words besides the request; the builder has no "
             "other source, so give it an idea and the facts" % size)
    elif size > limit:
        fail("too-long", "%d words besides the request, limit %d; cut what "
             "the builder would do anyway" % (size, limit))
    return {"status": "FAIL" if errors else "PASS", "errors": errors,
            "words": size, "done": done}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--brief", required=True)
    parser.add_argument("prompt")
    args = parser.parse_args(argv)
    try:
        brief = read_brief(args.brief)
        with open(args.prompt, encoding="utf-8") as fh:
            result = check_prompt(brief, fh.read())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = {"status": "FAIL", "errors": [
            {"code": "unreadable", "message": str(exc)}]}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if result["status"] != "PASS":
        return 2
    print("Next: show the prompt to the user. If they asked for the thing "
          "itself, give a new agent only this path: %s"
          % os.path.abspath(args.prompt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
