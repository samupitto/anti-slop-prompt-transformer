"""Pure-Python inverted/fuzzy index for the Anti-Slop bank (PyPy-compatible)."""
import difflib
import json
import os
import re
import unicodedata

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9\-]*")

def _load_signals():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates.json")
    try:
        with open(path, encoding="utf-8") as fh:
            domains = json.load(fh)["domains"]
        return dict((d, tuple(v.get("signals", []))) for d, v in domains.items() if v.get("signals"))
    except Exception:
        return {}
DOMAIN_SIGNALS = _load_signals()


def normalize_text(text):
    """Deterministic IT/EN normalization: accents, case, apostrophes,
    hyphen variants (anti-slop/antislop -> anti slop), punctuation.
    Keeps n/a and llama.cpp intact as technical tokens."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().replace("\u2019", "'").replace("`", "'")
    text = text.replace("antislop", "anti slop").replace("anti-slop", "anti slop")
    text = text.replace("zero-slop", "zero slop")
    text = re.sub(r"['\u2018]", " ", text)
    text = re.sub(r"[^a-z0-9/._\- ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokens(text):
    return TOKEN_RE.findall(normalize_text(text))


def domain_scores(text):
    low = normalize_text(text)
    scores = {}
    for domain, signals in DOMAIN_SIGNALS.items():
        scores[domain] = sum(3 if " " in sig else 1 for sig in signals
                             if re.search(r"\b" + re.escape(normalize_text(sig)) + r"\b", low))
    return scores


def detect_domain(text):
    scores = domain_scores(text)
    if not scores:
        return "universal"
    best = max(scores, key=lambda d: scores[d])
    return best if scores[best] else "universal"


class SlopIndex(object):
    def __init__(self, entries):
        self.entries = list(entries)
        self.inverted = {}
        for i, entry in enumerate(self.entries):
            words = set()
            for field in ("phrase", "category", "domain", "implementation_hint"):
                words.update(tokens(entry.get(field, "")))
            for alias in entry.get("aliases", []):
                words.update(tokens(alias))
            for rep in entry.get("replacements", []):
                words.update(tokens(rep.get("term", "")))
                words.update(tokens(rep.get("target", "")))
            for word in words:
                self.inverted.setdefault(word, []).append(i)

    @classmethod
    def from_file(cls, path=None):
        if path is None:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slop_bank.json")
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return cls(data["entries"] if isinstance(data, dict) else data)

    def _allowed(self, entry, domain):
        return domain in (None, "universal") or entry["domain"] in (domain, "universal")

    def search(self, query, domain=None, target=None, limit=5):
        """Lookup by slop phrase, domain and/or target component. Returns entries."""
        low = normalize_text(query)
        scores = {}
        for i, entry in enumerate(self.entries):
            if not self._allowed(entry, domain):
                continue
            score = 0.0
            phrases = [entry["phrase"]] + entry.get("aliases", [])
            for phrase in phrases:
                norm_phrase = normalize_text(phrase)
                if re.search(r"\b" + re.escape(norm_phrase) + r"\b", low):
                    score += 10.0 + len(norm_phrase) / 10.0
                elif len(low.split()) <= 3 and "/" not in low and len(norm_phrase) >= 4:
                    # Fuzzy only for short queries: whole-text fuzzy caused
                    # false positives (crafted with love -> long context,
                    # N/A -> smaller model). Exact technical tokens win.
                    ratio = difflib.SequenceMatcher(None, norm_phrase, low).ratio()
                    if ratio >= 0.72:
                        score += ratio * 4.0
            for word in set(tokens(query)):
                if len(word) < 4 or word in ("with", "only", "every", "super"):
                    continue  # stopwords caused false positives
                if i in self.inverted.get(word, []):
                    score += 0.5  # token overlap alone never outranks exact
            if target:
                tlow = target.lower()
                for rep in entry.get("replacements", []):
                    if tlow in rep.get("target", "").lower():
                        score += 5.0
            if score >= 1.5:  # lone token overlap is not a match
                scores[i] = score
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], self.entries[kv[0]]["phrase"]))
        return [self.entries[i] for i, _ in ranked[:limit]]

    def defaults(self, domain, limit=5):
        picked, seen = [], set()
        for e in self.entries:
            if e["domain"] in (domain, "universal") and e.get("default") and e["phrase"] not in seen:
                seen.add(e["phrase"]); picked.append(e)
        return picked[:limit]
