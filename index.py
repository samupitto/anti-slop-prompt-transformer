"""Pure-Python inverted/fuzzy index for the Anti-Slop bank (PyPy-compatible)."""
import difflib
import functools
import json
import re
import unicodedata

from bank_loader import load_entries, load_templates

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9\-]*")

# Signal weights: artifact type (website/dashboard/game/...) outweighs
# theme (pirate/menu/...); weak/ambiguous signals (chapter, physics,
# level, player, cluster, metrics, menu, marketing) never choose a
# domain alone: detection requires a weighted score >= 4.
SIGNAL_WEIGHTS = (("artifact_signals", 5), ("signals", 2),
                  ("weak_signals", 1))
DOMAIN_THRESHOLD = 4


def _load_signals():
    return dict((d, dict((key, tuple(v.get(key, [])))
                          for key, _ in SIGNAL_WEIGHTS))
                for d, v in load_templates()["domains"].items())


DOMAIN_SIGNALS = _load_signals()


@functools.lru_cache(maxsize=8192)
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


@functools.lru_cache(maxsize=8192)
def _signal_pattern(sig):
    """Regex for a signal with EN plurals and IT vowel-ending variants
    (websites, dashboards, NPCs, quests, siti, pirati, giochi)."""
    sig = normalize_text(sig)
    variants = [re.escape(sig) + r"(?:s|es)?"]
    if sig and sig[-1] in "aeio":
        variants.append(re.escape(sig[:-1]) + r"[aeio]")
        if sig[-2:] in ("co", "go", "ca", "ga"):
            variants.append(re.escape(sig[:-2]) +
                            ("ch" if sig[-2] == "c" else "gh") + r"[aeio]")
    return re.compile(r"\b(?:" + "|".join(variants) + r")\b")


@functools.lru_cache(maxsize=8192)
def _phrase_pattern(phrase):
    return re.compile(r"\b" + re.escape(phrase) + r"\b")


def _domain_detail(text):
    low = normalize_text(text)
    detail = {}
    for domain, groups in DOMAIN_SIGNALS.items():
        score, first_artifact = 0, None
        for key, weight in SIGNAL_WEIGHTS:
            for sig in groups.get(key, []):
                m = re.search(_signal_pattern(sig), low)
                if m:
                    score += weight
                    if key == "artifact_signals" and (
                            first_artifact is None or
                            m.start() < first_artifact):
                        first_artifact = m.start()
        detail[domain] = (score, first_artifact)
    return detail


def domain_scores(text):
    return dict((d, score) for d, (score, _) in _domain_detail(text).items())


TEXT_ARTIFACTS = ("essay", "review", "email", "summary", "thesis",
                  "article", "speech", "haiku", "articolo", "recensione",
                  "riassunto", "tesi", "saggio", "lettera", "relazione")


def _is_text_artifact(text):
    """A requested text (essay/review/email/...) is the artifact and
    outweighs its theme. Only when the text noun heads the request:
    early, or after a writing verb. A website *with* a reviews
    section is still a website."""
    low = normalize_text(text)
    words = low.split()
    for i, word in enumerate(words):
        base = word.rstrip("s")
        if base in TEXT_ARTIFACTS or word in TEXT_ARTIFACTS:
            if i <= 4:
                return True
            window = words[max(0, i - 3):i]
            if any(w in ("write", "scrivi", "draft", "redigi", "compose",
                         "prepara", "fammi", "make", "create", "crea")
                   for w in window):
                return True
    return False


def detect_domain(text):
    if _is_text_artifact(text):
        return "universal"
    detail = _domain_detail(text)
    if not detail:
        return "universal"
    # Highest score; ties go to the artifact mentioned first, then name.
    best = min(detail, key=lambda d: (
        -detail[d][0],
        detail[d][1] if detail[d][1] is not None else 10 ** 9, d))
    return best if detail[best][0] >= DOMAIN_THRESHOLD else "universal"


NEGATION_CUES = ("do not", "don t", "dont", "no more", "no", "not",
                 "never", "without", "avoid", "non", "senza", "niente",
                 "mai", "evita", "evitare")
_NEGATION_RE = re.compile(
    r"\b(" + "|".join(re.escape(c) for c in NEGATION_CUES) + r")\b"
    r"(?!\s+(?:only|solo)\b)")


def negation_spans(text):
    """(start, end) windows after a negation cue in normalized text.
    'not only sleek but cozy' / 'non solo' are not negations."""
    low = normalize_text(text)
    return [(m.end(), min(len(low), m.end() + 40))
            for m in _NEGATION_RE.finditer(low)]


def negated_phrases(entries, text):
    """Bank phrases the user explicitly negated (EN/IT), e.g.
    'do not use glass', 'no animations', 'senza animazioni',
    'mai tempo reale'. These entries are excluded, defaults included."""
    low = normalize_text(text)
    windows = [low[a:b] for a, b in negation_spans(text)]
    if not windows:
        return set()
    negated = set()
    for entry in entries:
        if entry.get("guard"):
            continue  # names a risk: "no keys in the sandbox" asks for it
        for phrase in [entry["phrase"]] + entry.get("aliases", []):
            pattern = _signal_pattern(phrase)
            if any(re.search(pattern, w) for w in windows):
                negated.add(entry["phrase"])
                break
    return negated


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
        """The bank in references/, or a JSON file of entries at path."""
        if path is None:
            return cls(load_entries())
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return cls(data["entries"] if isinstance(data, dict) else data)

    def _allowed(self, entry, domain, exact=False):
        if exact:
            return entry["domain"] == domain
        return domain in (None, "universal") or entry["domain"] in (domain, "universal")

    def search(self, query, domain=None, target=None, limit=5,
               exact_domain=False):
        """Lookup by slop phrase, domain and/or target component. Returns entries."""
        low = normalize_text(query)
        scores = {}
        # Typo fuzzy only for short requests; long technical queries
        # match exactly (and stay fast on every-term reachability).
        query_tokens = ([t for t in tokens(query) if len(t) >= 5]
                        if len(tokens(query)) <= 12 else [])
        query_grams = [" ".join(pair) for pair in
                       zip(query_tokens, query_tokens[1:])]
        for i, entry in enumerate(self.entries):
            if not self._allowed(entry, domain, exact_domain):
                continue
            score = 0.0
            phrases = [entry["phrase"]] + entry.get("aliases", [])
            for phrase in phrases:
                norm_phrase = normalize_text(phrase)
                if _phrase_pattern(norm_phrase).search(low):
                    score += 10.0 + len(norm_phrase) / 10.0
                elif entry.get("exact"):
                    continue  # offered in every domain: a near miss is noise
                elif len(low.split()) <= 3 and "/" not in low and len(norm_phrase) >= 4:
                    # Fuzzy only for short queries: whole-text fuzzy caused
                    # false positives (crafted with love -> long context,
                    # N/A -> smaller model). Exact technical tokens win.
                    ratio = difflib.SequenceMatcher(None, norm_phrase, low).ratio()
                    if ratio >= 0.72:
                        score += ratio * 4.0
                else:
                    # Token / n-gram fuzzy inside a sentence, words of
                    # >=5 letters only, strict threshold so similar
                    # words (sleep/sleek, glasses/glass) stay out.
                    # Tokens already exact in the index are skipped:
                    # they are spelled right, and this keeps long
                    # queries fast.
                    best = 0.0
                    phrase_tokens = [t for t in norm_phrase.split()
                                     if len(t) >= 5]
                    for qt in query_tokens:
                        if qt in self.inverted:
                            continue
                        for pt in phrase_tokens:
                            if abs(len(qt) - len(pt)) > 2:
                                continue
                            matcher = difflib.SequenceMatcher(None, pt, qt)
                            if matcher.real_quick_ratio() < 0.85:
                                continue
                            if matcher.quick_ratio() < 0.85:
                                continue
                            best = max(best, matcher.ratio())
                    if best < 0.85:
                        for gram in query_grams:
                            if abs(len(gram) - len(norm_phrase)) > 3:
                                continue
                            matcher = difflib.SequenceMatcher(
                                None, norm_phrase, gram)
                            if matcher.quick_ratio() >= 0.85:
                                best = max(best, matcher.ratio())
                    if best >= 0.85:
                        score += best * 6.0
            if entry.get("exact") and not score:
                continue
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
            allowed = (e["domain"] == "universal" if domain == "universal"
                       else e["domain"] in (domain, "universal"))
            if allowed and e.get("default") and e["phrase"] not in seen:
                seen.add(e["phrase"]); picked.append(e)
        return picked[:limit]
