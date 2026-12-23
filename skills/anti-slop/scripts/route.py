#!/usr/bin/env python3
"""Look up a references folder. Ids come from references/index.json only.

    route.py --folder <id> [--variant <id>]   confirm a choice
    route.py --artifact '<artifact value>'    suggest one

No input is ever used to build a path before it matches an index id.
--artifact returns {"folder": id | null, "candidates": [...]}: two
candidates mean "ask the user", none means "_base". Exit 2 on a bad id.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from common import words

REFERENCES = Path(__file__).resolve().parent.parent / "references"
# What follows these words is the theme, not the artifact.
_THEME = re.compile(r"\b(?:for|about|on|with|in|per|su|sui|sul|sulla|con|di|"
                    r"del|della|dei|that|che)\b")


def load_index():
    with open(REFERENCES / "index.json", encoding="utf-8") as fh:
        return dict((f["id"], f) for f in json.load(fh)["folders"])


def route(folder, variant=None):
    """The index entry for an exact id, else ValueError."""
    index = load_index()
    if folder not in index:
        raise ValueError("unknown folder %r; known: %s"
                         % (folder, ", ".join(index)))
    known = [v["id"] for v in index[folder]["variants"]]
    if variant is not None and variant not in known:
        raise ValueError("unknown variant %r for %s; known: %s"
                         % (variant, folder, ", ".join(known) or "none"))
    return dict(index[folder], variant=variant)


def route_artifact(artifact):
    index = load_index()
    names = dict((" ".join(words(name)), fid) for fid, f in index.items()
                 for name in f["artifacts"])
    text = " ".join(words(artifact))
    exact = names.get(text) or (artifact if artifact in index else None)
    if exact:
        return {"folder": exact, "candidates": [exact]}
    hits, rest = [], text
    for name in sorted(names, key=lambda n: (-len(n), n)):
        for m in re.finditer(r"\b%s(?:s|es)?\b" % re.escape(name), rest):
            hits.append((m.start(), names[name]))
            rest = rest[:m.start()] + "#" * len(m.group()) + rest[m.end():]
    theme = _THEME.search(rest)
    head = [h for h in hits if theme and h[0] < theme.start()]
    found = sorted(set(fid for _, fid in head or hits))
    return {"folder": found[0] if len(found) == 1 else None,
            "candidates": found}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--folder")
    group.add_argument("--artifact")
    parser.add_argument("--variant")
    args = parser.parse_args(argv)
    try:
        out = (route_artifact(args.artifact) if args.artifact is not None
               else route(args.folder, args.variant))
    except ValueError as exc:
        print(json.dumps({"status": "FAIL", "errors": [str(exc)]}))
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
