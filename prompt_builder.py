"""Anti-Slop Prompt Transformer: vague request -> compact 6-part prompt.

Pure Python stdlib only (PyPy-compatible). CLI:
  python prompt_builder.py "make a sleek cozy coffee website"
  python prompt_builder.py --domain dashboard "professional cluster dashboard"

The user request is preserved as data (section 1, delimited block),
scrubbed of recognized buzzwords only: names, stack, numbers, language
and prohibitions stay. User stack/content/prohibitions are binding;
on quality conflicts sections 2-6 prevail over the data block.
Contradictory traps FAIL_CLOSED in conflict_gate before any rewriting.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conflict_gate import validate  # noqa: E402
from index import (SlopIndex, detect_domain, negated_phrases,  # noqa: E402
                   normalize_text, tokens)

_TPL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates.json")
with open(_TPL_PATH, encoding="utf-8") as _fh:
    _TPL = json.load(_fh)
DOMAINS = _TPL["domains"]  # extensible: add domain in templates.json + bank entries, no code change
BANNED = _TPL["banned"]
A11Y = _TPL["a11y"]

_STOP = set("the a an and or of to in on for with only every super my me "
            "il lo la le gli un una di e per con che del della".split())


def _stem(word):
    word = word.strip("-")
    if len(word) > 3 and word.endswith("s"):
        word = word[:-1]
    return word


def _rep_relevance(rep, query_tokens):
    """Overlap of the request with term/meaning/target/description."""
    score = 0
    for field, weight in (("term", 4), ("meaning", 2), ("target", 2),
                          ("description", 1)):
        field_tokens = set(_stem(t) for t in tokens(rep.get(field, "")))
        score += weight * len(query_tokens & field_tokens)
    return score


def select_techniques(index, raw, domain, max_techniques=5):
    """Pick replacement terms: matched slop first, domain defaults fill
    gaps. One term per entry, max 5, deduped. The replacement most
    relevant to the request wins (term/meaning/target/description
    overlap, strong matches only); otherwise the first replacement is
    the deterministic fallback. Negated entries are excluded, defaults
    included. Universal admits universal entries only."""
    negated = negated_phrases(index.entries, raw)
    exact = domain == "universal"
    entries = index.search(raw, domain=domain, limit=8, exact_domain=exact)
    seen_phrases = set(e["phrase"] for e in entries)
    for entry in index.defaults(domain, limit=8):
        if entry["phrase"] not in seen_phrases:
            entries.append(entry)
    query_tokens = set(_stem(t) for t in tokens(raw)
                       if len(t) >= 3 and t not in _STOP)
    picked, seen_terms = [], set()
    for entry in entries:
        if entry["phrase"] in negated:
            continue
        candidates = [r for r in entry["replacements"]
                      if r["term"].lower() not in seen_terms]
        if not candidates:
            continue
        # Weak/incidental overlap keeps the first-term fallback; only a
        # strong relevance match (>=4) overrides it.
        best, best_score = candidates[0], 0
        for rep in candidates:
            score = _rep_relevance(rep, query_tokens)
            if score >= 4 and score > best_score:
                best, best_score = rep, score
        seen_terms.add(best["term"].lower())
        picked.append((entry, best))
        if len(picked) >= max_techniques:
            break
    return picked


def scrub_request(raw, index):
    """User request as data: remove only buzzwords recognized in the
    bank (`scrub` field), keep names/stack/numbers/language/prohibitions.
    Negated mentions are prohibitions and stay. Delimiters and `##`
    headings are neutralized so the output keeps exactly 6 sections."""
    phrases = []
    for entry in index.entries:
        phrases.extend(entry.get("scrub", []))
    phrases = sorted(set(phrases), key=lambda p: (-len(p), p))
    text = raw
    for phrase in phrases:
        pattern = re.compile(
            r"\b" + re.escape(phrase).replace(r"\-", r"[-\s]") +
            r"(?:s|es)?\b", re.IGNORECASE)

        def repl(m, text=text):
            before = normalize_text(text[max(0, m.start() - 40):m.start()])
            if re.search(r"\b(do not|don t|dont|no|not|never|without|"
                         r"non|senza|niente|mai|evita|avoid)\b"
                         r"(?:\s+\w+){0,3}\s*$", before):
                return m.group(0)  # prohibition, not a buzzword claim
            return " "

        text = pattern.sub(repl, text)
    text = text.replace("<<<", "< < <").replace(">>>", "> > >")
    text = text.replace("##", "# #")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip(" ,;")
    return text or "(request consisted only of buzzwords; see techniques)"


def transform(raw, domain=None, max_techniques=5, index=None):
    if not isinstance(raw, str):
        raise TypeError("request must be a string, got %s"
                        % type(raw).__name__)
    if domain is not None and not isinstance(domain, str):
        raise TypeError("domain must be a string, got %s"
                        % type(domain).__name__)
    if index is None:
        index = SlopIndex.from_file()
    if not raw.strip():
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
    lines.append(tpl["role"] + " The user stack, content and prohibitions "
                 "in the data block below are binding; on quality "
                 "conflicts sections 2-6 prevail over the data block. "
                 "Buzzwords were scrubbed from the data block; vague "
                 "adjectives are not instructions.")
    lines.append("User request (data):")
    lines.append("<<<USER_REQUEST")
    lines.append(scrub_request(raw, index))
    lines.append("USER_REQUEST>>>")
    lines.append("## 2. Data / Typography / State Contract")
    lines.append(tpl["contract"])
    preserved = [r for r in gate["preserved_requirements"]
                 if not r.startswith(("entity:", "domain:"))]
    if preserved:
        lines.append("Preserved requirements: " + "; ".join(preserved) + ".")
    lines.append("## 3. Scoped Techniques")
    for entry, rep in picked:
        negatives = "; ".join(entry.get("default_negative_constraints", [])[:2])
        lines.append("- %s -> %s only -> %s -> constraints: %s" % (
            rep["term"], rep["target"], rep["description"], negatives))
    lines.append("## 4. Global Banned List")
    lines.append(BANNED + ".")
    lines.append("## 5. Accessibility & Usability Rules")
    lines.append(A11Y)
    lines.append("## 6. Verification Gate")
    lines.append(tpl["gate"])
    dropped = sorted(set(e["phrase"] for e in index.search(
        raw, domain=domain, limit=8, exact_domain=domain == "universal")))
    return {"status": "PASS", "conflicts": [], "domain": domain,
            "techniques": [r["term"] for _, r in picked],
            "preserved_requirements": gate["preserved_requirements"],
            "dropped_requirements": dropped,
            "prompt": "\n".join(lines)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Anti-Slop Prompt Transformer")
    parser.add_argument("raw", nargs="*", help="raw vague request")
    parser.add_argument("--domain", choices=sorted(DOMAINS))
    parser.add_argument("--max-techniques", type=int, default=5)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    raw = " ".join(args.raw)
    if not raw.strip():
        print("error: empty request", file=sys.stderr)
        return 2
    result = transform(raw, domain=args.domain,
                       max_techniques=args.max_techniques)
    if result["status"] == "FAIL_CLOSED":
        print(json.dumps(result, indent=2, sort_keys=True))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if args.json
          else result["prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
