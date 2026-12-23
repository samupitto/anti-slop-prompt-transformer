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
import functools
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_loader import load_templates  # noqa: E402
from conflict_gate import validate  # noqa: E402
from index import (SlopIndex, detect_domain, negated_phrases,  # noqa: E402
                   negation_spans, normalize_text, tokens)

_TPL = load_templates()
DOMAINS = _TPL["domains"]  # extensible: add a folder under references/, no code change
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


def request_tokens(raw):
    return set(_stem(t) for t in tokens(raw) if len(t) >= 3 and t not in _STOP)


def best_replacement(candidates, query_tokens):
    """The replacement most relevant to the request. Weak overlap (<4)
    keeps the first one, so the choice stays deterministic."""
    best, best_score = candidates[0], 3
    for rep in candidates:
        score = _rep_relevance(rep, query_tokens)
        if score > best_score:
            best, best_score = rep, score
    return best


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
    query_tokens = request_tokens(raw)
    picked, seen_terms = [], set()
    for entry in entries:
        if entry["phrase"] in negated:
            continue
        candidates = [r for r in entry["replacements"]
                      if r["term"].lower() not in seen_terms]
        if not candidates:
            continue
        best = best_replacement(candidates, query_tokens)
        seen_terms.add(best["term"].lower())
        picked.append((entry, best))
        if len(picked) >= max_techniques:
            break
    return picked


_MARK = "\x00"
_DEGREE = r"(?:molto|very|super|più|piu|more|really|so|tanto|assai|troppo)"
_CONJ = r"(?:e|ed|and|ma|but|o|or)"


def _cleanup_markers(text):
    """Remove orphan conjunctions/degree adverbs/commas left where a
    buzzword was scrubbed (marker). IT + EN, list start/middle/end."""
    m = _MARK
    for _ in range(6):
        before = text
        # degree adverb + marker(s) joined by conjunctions
        text = re.sub(r"\b" + _DEGREE + r"\s+" + m +
                      r"(?:\s+" + _CONJ + r"(?:\s+(?:also|anche))?\s+" + m + r")*", " ", text,
                      flags=re.IGNORECASE)
        # conjunction + degree + marker
        text = re.sub(r"\b" + _CONJ + r"\s+" + _DEGREE + r"\s+" + m,
                      " ", text, flags=re.IGNORECASE)
        # orphan preposition phrase tied to removed noun:
        # "ma ricco di <marker>" / "but rich in <marker>"
        text = re.sub(r"\b" + _CONJ + r"\s+\w+\s+(?:di|of|con|with|in)\s*"
                      + m, " ", text, flags=re.IGNORECASE)
        text = re.sub(r"\b(?:di|of|con|with)\s+" + m + r"\b", " ", text,
                      flags=re.IGNORECASE)
        # marker + conjunction / conjunction + marker (list items)
        text = re.sub(m + r"\s*,?\s+" + _CONJ + r"(?:\s+(?:also|anche))?\b", " ", text,
                      flags=re.IGNORECASE)
        text = re.sub(r"\b" + _CONJ + r"\s+" + m, " ", text,
                      flags=re.IGNORECASE)
        # markers with surrounding commas
        text = re.sub(r",\s*" + m + r"\s*,", ",", text)
        text = re.sub(r",\s*" + m + r"(?=\s|$|[.;:!?])", " ", text)
        text = re.sub(m + r"\s*,", ",", text)
        text = text.replace(m, " ")
        if text == before:
            break
    return text


@functools.lru_cache(maxsize=4096)
def _scrub_pattern(phrase):
    return re.compile(
        r"\b" + re.escape(phrase).replace(r"\-", r"[-\s]") +
        r"(?:s|es)?\b", re.IGNORECASE)


def scrub_request(raw, index):
    """User request as data: remove only buzzwords recognized in the
    bank (`scrub` field), keep names/stack/numbers/language/prohibitions.
    Negated mentions are prohibitions and stay. Quoted text is never
    altered. Orphan conjunctions/degree adverbs/commas left by a
    removal are cleaned; a sentence left without content is dropped;
    if cleanup cannot be done safely the original text is kept (one
    extra buzzword beats a broken sentence). Delimiters and `##`
    headings are neutralized so the output keeps exactly 6 sections."""
    phrases = []
    for entry in index.entries:
        phrases.extend(entry.get("scrub", []))
    phrases = sorted(set(phrases), key=lambda p: (-len(p), p))
    quoted = []

    def protect(m):
        quoted.append(m.group(0))
        return "\x01%d\x02" % (len(quoted) - 1)

    text = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', protect, raw)
    for phrase in phrases:
        pattern = _scrub_pattern(phrase)

        def repl(m, text=text):
            before = normalize_text(text[max(0, m.start() - 40):m.start()])
            if re.search(r"\b(do not|don t|dont|no|not|never|without|"
                         r"non|senza|niente|mai|evita|avoid)\b"
                         r"(?:\s+\w+){0,3}\s*$", before):
                return m.group(0)  # prohibition, not a buzzword claim
            return _MARK

        text = pattern.sub(repl, text)
    text = _cleanup_markers(text)
    # Drop sentences left without content.
    sentences = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        words = re.findall(r"[A-Za-zÀ-ÿ0-9]{2,}", sentence)
        if len(words) >= 1 or "\x01" in sentence:
            sentences.append(sentence)
    text = " ".join(sentences)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r",\s+(con|with|per|for)\b", r" \1", text)
    text = re.sub(r"\s+([.!?])", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip(" ,;")
    # Safety: if a broken fragment survived, keep the original.
    if re.search(r"\b(e per il|molto e|very and|and also)\b|\be[.,]",
                 text.lower()):
        text = raw.strip()
    for i, chunk in enumerate(quoted):
        text = text.replace("\x01%d\x02" % i, chunk)
    text = text.replace("<<<", "< < <").replace(">>>", "> > >")
    text = text.replace("##", "# #")
    return text or "(request consisted only of buzzwords; see techniques)"


# Default-banned elements the user may explicitly request/admit.
# Explicit request -> ban removed, usage rule instead. Negated or
# unmentioned -> default ban stays. Accessibility, data honesty and
# the verification gate are never waivable.
EXPLICIT_ALLOWANCES = [
    ("gradient", ["viola rosa", "purple pink", "gradienti pastello",
                  "pastel gradient", "pastel gradients",
                  "gradienti viola", "pink gradient"],
     "purple-pink default gradient",
     "User-requested gradient: one named surface only, "
     "text contrast >=4.5:1."),
    ("emoji", ["emoji", "emoticon"],
     "emoji icons",
     "User-requested emoji: decorative only, aria-hidden, "
     "never the sole label."),
]


def explicit_allowances(raw):
    """[(key, banned_fragment, usage_rule)] explicitly requested and
    not negated in the raw request."""
    text = normalize_text(raw)
    spans = negation_spans(raw)
    allowed = []
    for key, phrases, fragment, rule in EXPLICIT_ALLOWANCES:
        for phrase in phrases:
            hits = [m.start() for m in
                    re.finditer(r"\b" + re.escape(phrase) + r"\b", text)
                    if not any(a <= m.start() < b for a, b in spans)]
            if hits:
                allowed.append((key, fragment, rule))
                break
    return allowed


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
                "warnings": gate.get("warnings", []),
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
    allowances = explicit_allowances(raw)
    lines = []
    lines.append("## 1. Role & Stack Constraint")
    tpl = DOMAINS.get(domain, DOMAINS["universal"])
    lines.append(tpl["role"] + " The user stack, content and prohibitions "
                 "in the data block below are binding, and elements the "
                 "user explicitly requested are allowed under the usage "
                 "rules in section 4; on other quality conflicts "
                 "sections 2-6 prevail over the data block. Accessibility, "
                 "data honesty and the verification gate are never "
                 "waivable. Buzzwords were scrubbed from the data block; "
                 "vague adjectives are not instructions.")
    lines.append("User request (data):")
    lines.append("<<<USER_REQUEST")
    lines.append(scrub_request(raw, index))
    lines.append("USER_REQUEST>>>")
    warnings = gate.get("warnings", [])
    for w in warnings:
        lines.append("Warning: %s (%s) corrected: %s." % (
            w["code"], w["evidence"], w["suggested_fix"]))
    lines.append("## 2. Data / Typography / State Contract")
    lines.append(tpl["contract"])
    if re.search(r"\b(prezzi|prices|recensioni|reviews|testimonials)\b",
                 normalize_text(raw)):
        lines.append("Never invent prices or reviews (non inventare "
                     "prezzi/recensioni): ask for missing ones.")
    preserved = [r for r in gate["preserved_requirements"]
                 if not r.startswith(("entity:", "domain:"))]
    if preserved:
        lines.append("Preserved requirements: " + "; ".join(preserved) + ".")
    lines.append("## 3. Scoped Techniques")
    for entry, rep in picked:
        negatives = "; ".join(entry.get("default_negative_constraints", [])[:2])
        for key, _fragment, _rule in allowances:
            drop = ("purple-pink", "viola-rosa") if key == "gradient" \
                else ("emoji", "emoticon")
            negatives = "; ".join(
                seg.strip() for seg in negatives.split(";")
                if not any(d in seg.lower() for d in drop))
        lines.append("- %s -> %s only -> %s -> constraints: %s" % (
            rep["term"], rep["target"], rep["description"], negatives))
    lines.append("## 4. Global Banned List")
    banned = BANNED
    for _key, fragment, _rule in allowances:
        banned = banned.replace(fragment + ", ", "").replace(
            ", " + fragment, "")
    lines.append(banned + ".")
    for _key, _fragment, rule in allowances:
        lines.append(rule)
    lines.append("## 5. Accessibility & Usability Rules")
    lines.append(A11Y)
    lines.append("## 6. Verification Gate")
    lines.append(tpl["gate"])
    dropped = sorted(set(e["phrase"] for e in index.search(
        raw, domain=domain, limit=8, exact_domain=domain == "universal")))
    return {"status": gate["status"], "conflicts": warnings,
            "warnings": warnings, "domain": domain,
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
    for w in result.get("warnings", []):
        print("warning: %s (%s): %s" % (w["code"], w["evidence"],
                                        w["suggested_fix"]),
              file=sys.stderr)
    print(json.dumps(result, indent=2, sort_keys=True) if args.json
          else result["prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
