"""Shared loading for the skill scripts (they live outside the package)."""
import os
import sys

VERSION = "0.3.2"  # the release every manifest must state
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "anti-slop", "scripts")
REFERENCES = os.path.join(ROOT, "skills", "anti-slop", "references")
for path in (SCRIPTS, ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)


def q(value, quote=None, **extra):
    """A brief entry whose quote defaults to its value."""
    return dict({"value": value, "quote": quote or value}, **extra)


def section(prompt, heading):
    """Body of one '## heading...' section of a compiled prompt."""
    for part in prompt.split("\n## ")[1:]:
        if part.lower().startswith(heading.lower()):
            return part.split("\n", 1)[1] if "\n" in part else ""
    return ""
