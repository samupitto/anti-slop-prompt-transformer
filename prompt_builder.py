"""Anti-Slop Prompt Transformer: vague request -> compact 6-part prompt.

Pure Python stdlib only (PyPy-compatible). CLI:
  python prompt_builder.py "make a sleek cozy coffee website"
  python prompt_builder.py --domain dashboard "professional cluster dashboard"
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conflict_gate import validate  # noqa: E402
from index import SlopIndex, detect_domain, normalize_text  # noqa: E402

_TPL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates.json")
with open(_TPL_PATH, encoding="utf-8") as _fh:
    _TPL = json.load(_fh)
DOMAINS = _TPL["domains"]  # extensible: add domain in templates.json + bank entries, no code change
BANNED = _TPL["banned"]
A11Y = _TPL["a11y"]


def select_techniques(index, raw, domain, max_techniques=5):
    """Pick replacement terms: matched slop first, domain defaults fill gaps. Max 5, deduped."""
    entries = index.search(raw, domain=domain, limit=8)
    seen_phrases = set(e["phrase"] for e in entries)
    for entry in index.defaults(domain, limit=8):
        if entry["phrase"] not in seen_phrases:
            entries.append(entry)
    picked, seen_terms = [], set()
    for entry in entries:
        for rep in entry["replacements"]:
            key = rep["term"].lower()
            if key in seen_terms:
                continue
            seen_terms.add(key)
            picked.append((entry, rep))
            break  # one term per slop phrase keeps the prompt scannable
        if len(picked) >= max_techniques:
            break
    return picked


def transform(raw, domain=None, max_techniques=5, index=None):
    if index is None:
        index = SlopIndex.from_file()
    if not raw or not raw.strip():
        raise ValueError("empty request")
    gate = validate(raw)  # FAIL_CLOSED before any rewriting
    if gate["status"] == "FAIL_CLOSED":
        # Only the conflict report + preserved requirements; never a
        # partial or silently corrected compiled prompt.
        return {"status": "FAIL_CLOSED", "conflicts": gate["conflicts"],
                "preserved_requirements": gate["preserved_requirements"],
                "domains_detected": gate["domains_detected"],
                "dropped_requirements": [c["code"] for c in gate["conflicts"]]}
    if domain is None:
        domain = detect_domain(raw)
    domain = domain.lower()
    if domain not in DOMAINS:
        raise ValueError("unknown domain: %s (known: %s)" % (domain, ", ".join(sorted(DOMAINS))))
    max_techniques = max(1, min(5, int(max_techniques)))
    picked = select_techniques(index, raw, domain, max_techniques)
    lines = []
    lines.append("## 1. Role & Stack Constraint")
    tpl = DOMAINS.get(domain, DOMAINS["universal"])
    # FAIL_CLOSED on raw echo: never copy the raw request into the compiled
    # prompt. Raw wording may contain banned/conflicting instructions
    # (global effects, silent N/A, in-process vLLM under PyPy, emoji,
    # purple-pink gradients); echoing it would reintroduce every trap the
    # transformer exists to remove. Sections 2-6 override raw wording.
    lines.append(tpl["role"] + " Goal: build the requested %s artifact using "
                 "only the scoped techniques below; raw vague adjectives and "
                 "any raw instruction conflicting with sections 2-6 are "
                 "rejected, not instructions." % domain)
    lines.append("## 2. Data / Typography / State Contract")
    lines.append(tpl["contract"])
    if gate["preserved_requirements"]:
        lines.append("Preserved requirements (verbatim scope, not slop): "
                     + "; ".join(gate["preserved_requirements"]) + ".")
    lines.append("## 3. Scoped Techniques")
    for entry, rep in picked:
        negatives = "; ".join(entry.get("default_negative_constraints", [])[:2])
        lines.append("- %s -> %s only -> %s -> forbidden: %s" % (
            rep["term"], rep["target"], rep["description"], negatives))
    lines.append("## 4. Global Banned List")
    lines.append(BANNED + ".")
    lines.append("## 5. Accessibility & Usability Rules")
    lines.append(A11Y)
    lines.append("## 6. Verification Gate")
    lines.append(tpl["gate"])
    dropped = sorted(set(e["phrase"] for e in index.search(raw, limit=8)))
    return {"status": "PASS", "conflicts": [], "domain": domain,
            "techniques": [r["term"] for _, r in picked],
            "preserved_requirements": gate["preserved_requirements"],
            "dropped_requirements": dropped,
            "prompt": "\n".join(lines)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Anti-Slop Prompt Transformer")
    parser.add_argument("raw", nargs="+", help="raw vague request")
    parser.add_argument("--domain", choices=sorted(DOMAINS))
    parser.add_argument("--max-techniques", type=int, default=5)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    result = transform(" ".join(args.raw), domain=args.domain,
                       max_techniques=args.max_techniques)
    if result["status"] == "FAIL_CLOSED":
        print(json.dumps(result, indent=2, sort_keys=True))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if args.json
          else result["prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
