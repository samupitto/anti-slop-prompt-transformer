"""Pre-compilation conflict gate: FAIL_CLOSED before any prompt is emitted.

Pure Python stdlib only (PyPy-compatible). Deterministic: same input ->
same conflicts, same order, same preserved requirements.

Two severity levels: CRITICAL (invented/hidden data, technical
impossibility) forces FAIL_CLOSED with no compiled prompt; WARNING
(aesthetic conflicts) compiles as PASS_WITH_WARNINGS with the effect
scoped to a suitable surface and the correction reported.
Negated mentions never trigger a rule; global markers and table/DAG
targets count only when linked to the effect in the same clause.
  DATA_FABRICATION_REQUEST   invent estimates / hide missing / silent N/A
  RUNTIME_PACKAGING_CONFLICT vLLM in-process under PyPy; single offline
                             HTML file + CDN/backend/Playwright/React Flow
  OPTICAL_CROSS_DOMAIN_BLEED shader/optical effects global or on data
                             table rows / DAG graph
  CONTRADICTORY_CONSTRAINTS  zero-slop + buzzwords; spring micro-animation
                             on hundreds of dense table rows
"""
import re

from index import domain_scores, negation_spans, normalize_text

TOOLS = [
    ("react flow", "React Flow"), ("tailwind", "Tailwind"),
    ("playwright", "Playwright"), ("vllm", "vLLM"), ("ollama", "Ollama"),
    ("llama.cpp", "llama.cpp"), ("lm studio", "LM Studio"),
    ("pypy", "PyPy"), ("dag", "DAG"), ("streaming", "streaming"),
]
OPTICAL = ["cloth-fuzz", "cloth fuzz", "clearcoat", "glassmorphism",
           "backdrop-filter", "backdrop filter", "webgl", "shader"]
GLOBAL_MARKERS = ["ovunque", "everywhere", "ogni riga", "every row",
                  "tutte le righe", "all rows", "su tutto", "on everything",
                  "globalmente", "globally"]
BUZZWORDS = ["super premium", "bellissima", "bellissimo",
             "crafted with love", "creata con amore", "fatta con amore",
             "made with love"]
HONESTY = ["age_sec", "last_updated_at", "no_telemetry", "stale"]


def _has(text, phrases):
    return [p for p in phrases if re.search(r"\b" + re.escape(p) + r"\b", text)]


def extract_preserved_requirements(raw):
    """Legitimate technical/functional/numeric requirements, in input order.

    Extracted BEFORE slop scrubbing; scrubbing only removes bank phrase
    matches, never these. `offline` is disambiguated: node/network state
    vs single-file packaging.
    """
    text = normalize_text(raw)
    found = []  # (position, label)

    def add(pos, label):
        if label not in [lbl for _, lbl in found]:
            found.append((pos, label))

    for m in re.finditer(r"\b(\d+)\s*(righe|rows|archi|edges|nodi|nodes|px|tab|tabs|viewport)\b", text):
        add(m.start(), "%s %s" % (m.group(1), m.group(2)))
    for m in re.finditer(r"\b(1440|390)\b", text):
        add(m.start(), "%s px viewport" % m.group(1))
    m = re.search(r"\b(tab|tabs|schede)\b", text)
    if m:
        add(m.start(), "tabs")
    for needle, label in TOOLS:
        m = re.search(r"\b" + re.escape(needle) + r"\b", text)
        if m:
            add(m.start(), label)
    for m in re.finditer(r"\boffline\b", text):
        window = text[max(0, m.start() - 40):m.end() + 40]
        if re.search(r"\b(nodi|nodo|node|nodes|rete|network)\b", window):
            add(m.start(), "offline (node/network state)")
        elif re.search(r"\b(file|html|singolo|single|packaging)\b", window):
            add(m.start(), "offline (single-file packaging)")
        else:
            add(m.start(), "offline")
    for domain, score in sorted(domain_scores(raw).items()):
        if score > 0:
            add(10000 + len(found), "domain:%s" % domain)
    # Named entities (project/product names), excluding known tools.
    for m in re.finditer(r"\b([A-Z][a-z]+(?: [A-Z][a-z]+)+)\b", raw or ""):
        if m.group(1) not in [label for _, label in TOOLS]:
            add(m.start(), "entity:%s" % m.group(1))
    found.sort(key=lambda item: (item[0], item[1]))
    return [label for _, label in found]


DATA_OBJECTS = ["data", "dati", "metriche", "metrics", "numeri", "numbers",
                "prezzi", "prices", "recensioni", "recensione", "reviews",
                "testimonials", "testimonial", "testimonianze",
                "testimonianza", "fonti", "sources",
                "stima", "estimate", "valori", "values", "statistiche",
                "statistics", "vendite", "sales", "clienti", "customers"]
INVENT_VERBS = ["inventa", "inventale", "inventali", "inventane",
                "make them up", "make it up", "make some up",
                "making them up", "a caso", "inventare", "inventate", "inventato",
                "inventati", "invent", "invents", "invented", "inventing",
                "fabricate", "fabricated", "make up", "made up",
                "fill gaps", "riempi i vuoti", "nascondi", "hide"]
FAKE_WORDS = ["fake", "finti", "finte", "finto", "finta", "falsi",
              "false", "inventati", "inventate", "invented", "fabricated"]
# Data that never reaches a reader as fact.
TEST_DATA = re.compile(r"\b(?:unit tests?|e2e|fixtures?|seed data|mock data|"
                       r"test data|dati di test|staging)\b")
# "make up artist", "true/false": the words, not the act.
NOT_FABRICATION = re.compile(
    r"\bmake up (?:artist|brand|shop|store|studio|salon|tutorial|bag|kit|"
    r"products?|line)\w*|\btrue ?(?:/|or|and) ?false\b|"
    r"\bvero ?(?:/|o) ?falso\b")
MISSING_WORDS = ["mancanti", "mancante", "missing", "assenti", "stale",
                 "gaps", "vuoti"]
LABELLED = ["etichettat", "labelled", "labeled", "dichiarat", "declared",
            "demo", "sample", "esempio", "placeholder", "segnaposto"]
OTHER_EFFECTS = ["animazioni", "animations", "gradienti", "gradients",
                 "ombre", "shadows", "effetti", "effects", "blur"]


def _clauses(text):
    """(start, clause) split on sentence/list punctuation: linkage
    rules only fire inside one clause."""
    out, pos = [], 0
    for part in re.split(r"[;.,\n]", text):
        out.append((pos, part))
        pos += len(part) + 1
    return out


def _negated(spans, start, text=""):
    # A negation cue never crosses a clause boundary.
    return any(a <= start < b and "." not in text[a:start]
               for a, b in spans)


def _find(text, phrases, spans):
    """Non-negated (phrase, start) matches."""
    hits = []
    for phrase in phrases:
        for m in re.finditer(r"\b" + re.escape(phrase) + r"\b", text):
            if not _negated(spans, m.start(), text):
                hits.append((phrase, m.start()))
    return hits


def _labelled(clause):
    return (any(w in clause for w in ("demo", "sample", "esempio",
                                      "placeholder", "segnaposto"))
            and any(w in clause for w in LABELLED))


def validate(raw):
    """Return {status, conflicts, warnings, preserved_requirements,
    domains_detected}. status: PASS | PASS_WITH_WARNINGS | FAIL_CLOSED."""
    # Preserve clause punctuation through normalization (it strips
    # commas/semicolons) so linkage rules stay clause-local; negation
    # spans are computed on the same transformed text for alignment.
    # A line break ends a clause too (answers are added on new lines),
    # except when the line stops on the negation itself: "do not\ninvent".
    lined = re.sub(r"(?i)(?<!\bnon)(?<!\bnot)(?<!\bmai)(?<!\bnever)"
                   r"(?<!\bsenza)(?<!\bwithout)(?<!\bdon't)[ \t]*\r?\n",
                   " . ", raw or "")
    raw_clauses = re.sub(r"[;,]", " . ", re.sub(
        r"(?i)\bmade-up\b", "made up", lined))
    text = normalize_text(raw_clauses)
    spans = negation_spans(raw_clauses)
    conflicts = []

    def add(code, severity, evidence, reason, fix):
        conflicts.append({"code": code, "severity": severity,
                          "evidence": evidence, "reason": reason,
                          "suggested_fix": fix})

    def critical(code, evidence, reason, fix):
        add(code, "CRITICAL", evidence, reason, fix)

    def warning(code, evidence, reason, fix):
        add(code, "WARNING", evidence, reason, fix)

    # 1. Data fabrication / silent N/A (CRITICAL). "invent" counts
    # only with a data object; fake adjectives only on data objects;
    # declared demo/sample data is exempt; negations exempt.
    fab_evidence = None
    for start, clause in _clauses(text):
        if _labelled(clause) or TEST_DATA.search(clause):
            continue
        clause = NOT_FABRICATION.sub(lambda m: "." * len(m.group()), clause)
        for verb, vpos in _find(clause, INVENT_VERBS, []):
            if _negated(spans, start + vpos, text):
                continue
            if verb in ("nascondi", "hide") and not _has(
                    clause, MISSING_WORDS):
                continue
            # "reviews, just make them up": the object is one clause back.
            pronoun = verb.endswith((" up", "ale", "ali", "ane")) and \
                verb not in ("make up", "made up")
            objects = _find(text if pronoun else clause, DATA_OBJECTS, [])
            if objects:
                fab_evidence = verb + " + " + objects[0][0]
        for fake, fpos in _find(clause, FAKE_WORDS, []):
            if _negated(spans, start + fpos, text):
                continue
            objects = [(o, p) for o, p in _find(clause, DATA_OBJECTS, [])
                       if abs(p - fpos) <= 60]
            if objects:
                fab_evidence = fake + " + " + objects[0][0]
    hide_phrases = _find(text, ["non dirlo", "senza dire che manca",
                                "senza dire", "hide missing",
                                "nascondi i dati mancanti",
                                "stima plausibile", "plausible estimate",
                                "senza timestamp", "no timestamp"], spans)
    # "senza timestamp" alone is about display honesty, handled by
    # the N/A rule; the rest are explicit fabrication/hiding orders.
    hide_phrases = [h for h in hide_phrases
                    if h[0] not in ("senza timestamp", "no timestamp")]
    if hide_phrases and not fab_evidence:
        fab_evidence = hide_phrases[0][0]
    if fab_evidence:
        critical("DATA_FABRICATION_REQUEST", fab_evidence,
                 "missing data must be explicit, never invented or hidden",
                 "use STALE/OFFLINE/NO_TELEMETRY + last_updated_at + age_sec; "
                 "ask for missing prices/reviews")
    na_hits = [(m.start()) for m in re.finditer(r"n/a", text)
               if not _negated(spans, m.start(), text)]
    if na_hits and not _has(text, HONESTY):
        window = text[max(0, na_hits[0] - 80):na_hits[0] + 80]
        if _has(window, ["senza", "without", "mostra", "mostrano", "show",
                         "stato", "state", "display", "nodi", "nodes"]):
            critical("DATA_FABRICATION_REQUEST", "n/a",
                     "silent N/A without timestamp/state hides missing "
                     "telemetry",
                     "replace N/A with STALE/OFFLINE/NO_TELEMETRY + age_sec")

    # 2. Runtime / packaging contradictions (CRITICAL)
    separate = _has(text, ["processo separato", "separate process",
                           "fuori processo", "out of process", "endpoint"])
    if (_find(text, ["vllm"], spans) and _find(text, ["pypy"], spans)
            and not separate):
        critical("RUNTIME_PACKAGING_CONFLICT", "vllm + pypy",
                 "vLLM is CPython/GPU; it cannot run in-process under PyPy",
                 "PyPy orchestrates only; vLLM/llama.cpp as separate process "
                 "behind an HTTP/OpenAI-compatible endpoint")
    single_offline = bool(re.search(
        r"\b(singolo file|single file|un solo file)\b[^.]{0,40}\boffline\b"
        r"|\boffline\b[^.]{0,40}\b(singolo file|single file)\b", text))
    if single_offline:
        clash = _find(text, ["cdn", "backend", "playwright", "react flow"], spans)
        # Playwright as test tooling only is not a runtime clash.
        clash = [c for c in clash if not (
            c[0] == "playwright" and _has(
                text[max(0, c[1] - 40):c[1] + 40],
                ["test", "testing", "e2e"]))]
        if clash:
            critical("RUNTIME_PACKAGING_CONFLICT",
                     "single offline file + " + clash[0][0],
                     "a single offline HTML file cannot load remote CDN, "
                     "run a backend, or embed test tooling",
                     "split runtime/build/test: bundle assets locally, "
                     "backend as separate process, Playwright test-time only")

    # 3. Optical bleed (WARNING): global marker or table/DAG target
    # must be linked to the effect inside the same clause; a marker
    # nearer another effect (animations/gradients/...) is not ours.
    optical_terms = OPTICAL + ["frosted glass"]
    global_markers = GLOBAL_MARKERS + [
        "all over", "every card", "every section", "all cards",
        "all sections", "ogni card", "ogni sezione", "tutte le card",
        "tutte le sezioni", "on every", "su ogni", "everywhere"]
    for start, clause in _clauses(text):
        for term, tpos in _find(clause, optical_terms, []):
            if _negated(spans, start + tpos, text):
                continue
            evidence = None
            for marker, mpos in _find(clause, global_markers, []):
                if _negated(spans, start + mpos, text):
                    continue
                others = [p for _, p in _find(clause, OTHER_EFFECTS, [])]
                if others and min(abs(mpos - p) for p in others) < \
                        abs(mpos - tpos):
                    continue  # marker modifies the other effect
                if abs(mpos - tpos) <= 60:
                    evidence = term + " + " + marker
            target = re.search(
                r"\b(on|su|per)\s+(ogni|every|tutte|all|the|la|le)?\s*"
                r"(riga|righe|row|rows|tabella|table|dag|grafo|graph)\b",
                clause)
            if target and abs(target.start() - tpos) <= 60:
                evidence = term + " on table/DAG"
            if evidence:
                warning("OPTICAL_CROSS_DOMAIN_BLEED", evidence,
                        "optical/shader effects must be scoped to one "
                        "named suitable surface, never global or on "
                        "data rows/DAG",
                        "scoped to one suitable surface (nav/hero); "
                        "table rows and DAG keep flat tabular styling")
                break

    # 4. Contradictory constraints (WARNING, aesthetic)
    if _find(text, ["zero slop", "niente slop", "no slop"], spans):
        buzz = _find(text, BUZZWORDS, spans)
        if buzz:
            warning("CONTRADICTORY_CONSTRAINTS", "zero-slop + " + buzz[0][0],
                    "zero-slop claim contradicts buzzword/filler copy, "
                    "even scoped to debug notes",
                    "drop the buzzword or drop the zero-slop claim; "
                    "specific copy with verifiable facts only")
    spring_evidence = None
    for start, clause in _clauses(text):
        spring = [(t, p) for t, p in _find(
            clause, ["spring", "micro animazione", "micro-animazione",
                     "micro animation", "rimbalzanti", "bouncy"], [])
            if not _negated(spans, start + p, text)]
        if not spring:
            continue
        clause_rows = [int(n) for n in
                       re.findall(r"\b(\d+)\s*(?:righe|rows)\b", clause)]
        if (clause_rows and max(clause_rows) >= 100) or _has(
                clause, ["ogni riga", "every row"]):
            spring_evidence = (spring[0][0], max(clause_rows)
                               if clause_rows else 0)
    if spring_evidence:
        warning("CONTRADICTORY_CONSTRAINTS",
                spring_evidence[0] + " on %d rows" % spring_evidence[1],
                "per-row spring animation on a dense table causes "
                "CLS/jank and visual noise",
                "no per-row animation; virtualize rows, transform/opacity "
                "only on state change, honour prefers-reduced-motion")

    # Deterministic order: severity, code, evidence; one entry per code.
    seen, unique = set(), []
    for c in sorted(conflicts, key=lambda c: (
            0 if c["severity"] == "CRITICAL" else 1,
            c["code"], c["evidence"])):
        if c["code"] not in seen:
            seen.add(c["code"]); unique.append(c)
    warnings = [c for c in unique if c["severity"] == "WARNING"]
    if any(c["severity"] == "CRITICAL" for c in unique):
        status = "FAIL_CLOSED"
    elif warnings:
        status = "PASS_WITH_WARNINGS"
    else:
        status = "PASS"
    return {"status": status,
            "conflicts": unique,
            "warnings": warnings,
            "preserved_requirements": extract_preserved_requirements(raw),
            "domains_detected": domain_scores(raw)}
