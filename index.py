"""Pure-Python inverted/fuzzy index for the Anti-Slop bank (PyPy-compatible)."""
import difflib
import json
import os
import re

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


def tokens(text):
    return TOKEN_RE.findall((text or "").lower())


def detect_domain(text):
    low = (text or "").lower()
    scores = {}
    for domain, signals in DOMAIN_SIGNALS.items():
        scores[domain] = sum(3 if " " in sig else 1 for sig in signals
                             if re.search(r"\b" + re.escape(sig.lower()) + r"\b", low))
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
        low = (query or "").lower()
        scores = {}
        for i, entry in enumerate(self.entries):
            if not self._allowed(entry, domain):
                continue
            score = 0.0
            phrases = [entry["phrase"]] + entry.get("aliases", [])
            for phrase in phrases:
                if re.search(r"\b" + re.escape(phrase.lower()) + r"\b", low):
                    score += 10.0 + len(phrase) / 10.0
                else:
                    ratio = difflib.SequenceMatcher(None, phrase.lower(), low).ratio()
                    if ratio >= 0.72:
                        score += ratio * 4.0
            for word in set(tokens(query)):
                if i in self.inverted.get(word, []):
                    score += 1.0
            if target:
                tlow = target.lower()
                for rep in entry.get("replacements", []):
                    if tlow in rep.get("target", "").lower():
                        score += 5.0
            if score > 0:
                scores[i] = score
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], self.entries[kv[0]]["phrase"]))
        return [self.entries[i] for i, _ in ranked[:limit]]

    def defaults(self, domain, limit=5):
        picked, seen = [], set()
        for e in self.entries:
            if e["domain"] in (domain, "universal") and e.get("default") and e["phrase"] not in seen:
                seen.add(e["phrase"]); picked.append(e)
        return picked[:limit]
