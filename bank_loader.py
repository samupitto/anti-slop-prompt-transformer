"""Read the bank and templates from skills/anti-slop/references/.

That tree is the only copy: the regex CLI (index.py, prompt_builder.py,
tools.py) and the skill scripts all read it. Stdlib only.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCES = os.path.join(HERE, "skills", "anti-slop", "references")
# Order in which folders contribute entries; default techniques keep it.
FOLDER_ORDER = ("game", "web", "dashboard", "_base", "local-inference",
                "rendering", "editor")


def _read(*parts):
    with open(os.path.join(REFERENCES, *parts), encoding="utf-8") as fh:
        return fh.read()


def sections(markdown):
    """{lowercase '## ' heading: body}."""
    parts = re.split(r"(?m)^## +(.+)$", markdown)
    return dict((parts[i].strip().lower(), parts[i + 1].strip())
                for i in range(1, len(parts), 2))


def gate_text(markdown):
    return re.sub(r"(?m)^# .*$", "", markdown).strip()


def bullets(text):
    """List items; 'visual: ' marks bans that only concern visual work."""
    return [re.sub(r"^visual: ", "", line[2:].strip())
            for line in text.splitlines() if line.startswith("- ")]


def folder_ids():
    ids = [f["id"] for f in json.loads(_read("index.json"))["folders"]]
    return ([f for f in FOLDER_ORDER if f in ids] +
            [f for f in ids if f not in FOLDER_ORDER])


def load_entries():
    entries = []
    for fid in folder_ids():
        domain = json.loads(_read(fid, "manifest.json"))["domain"]
        for tech in json.loads(_read(fid, "techniques.json"))["techniques"]:
            entries.append(dict(tech, domain=domain))
    return entries


def load_templates():
    base = sections(_read("_base", "contract.md"))
    domains = {}
    for fid in folder_ids():
        manifest = json.loads(_read(fid, "manifest.json"))
        if not manifest["domain"]:
            continue  # text: the CLI treats prose as universal
        own = sections(_read(fid, "contract.md"))
        domains[manifest["domain"]] = dict(
            manifest["signals"], role=own["role"], contract=own["contract"],
            gate=gate_text(_read(fid, "gate.md")))
    return {"domains": domains, "a11y": base["accessibility"],
            "banned": ", ".join(bullets(base["aesthetic defaults"]) +
                                bullets(base["data honesty"]))}
