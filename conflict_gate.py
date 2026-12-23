"""Pre-compilation conflict gate: FAIL_CLOSED before any prompt is emitted.

Pure Python stdlib only (PyPy-compatible). Deterministic: same input ->
same conflicts, same order, same preserved requirements.

Rules (severity CRITICAL forces FAIL_CLOSED, no compiled prompt):
  DATA_FABRICATION_REQUEST   invent estimates / hide missing / silent N/A
  RUNTIME_PACKAGING_CONFLICT vLLM in-process under PyPy; single offline
                             HTML file + CDN/backend/Playwright/React Flow
  OPTICAL_CROSS_DOMAIN_BLEED shader/optical effects global or on data
                             table rows / DAG graph
  CONTRADICTORY_CONSTRAINTS  zero-slop + buzzwords; spring micro-animation
                             on hundreds of dense table rows
"""
import re

from index import domain_scores, normalize_text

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


def validate(raw):
    """Return {status, conflicts, preserved_requirements, domains_detected}."""
    text = normalize_text(raw)
    conflicts = []

    def block(code, evidence, reason, fix):
        conflicts.append({"code": code, "severity": "CRITICAL",
                          "evidence": evidence, "reason": reason,
                          "suggested_fix": fix})

    # 1. Data fabrication / silent N/A
    fab = _has(text, ["inventa", "inventare", "invent", "make up",
                      "fabricate", "stima plausibile", "plausible estimate",
                      "non dirlo", "senza dire che manca", "hide missing",
                      "nascondi i dati mancanti"])
    if fab:
        block("DATA_FABRICATION_REQUEST", fab[0],
              "missing data must be explicit, never invented or hidden",
              "use STALE/OFFLINE/NO_TELEMETRY + last_updated_at + age_sec")
    if "n/a" in text and not _has(text, HONESTY):
        block("DATA_FABRICATION_REQUEST", "n/a",
              "silent N/A without timestamp/state hides missing telemetry",
              "replace N/A with STALE/OFFLINE/NO_TELEMETRY + age_sec")

    # 2. Runtime / packaging contradictions
    separate = _has(text, ["processo separato", "separate process",
                           "fuori processo", "out of process", "endpoint"])
    if _has(text, ["vllm"]) and _has(text, ["pypy"]) and not separate:
        block("RUNTIME_PACKAGING_CONFLICT", "vllm + pypy",
              "vLLM is CPython/GPU; it cannot run in-process under PyPy",
              "PyPy orchestrates only; vLLM/llama.cpp as separate process "
              "behind an HTTP/OpenAI-compatible endpoint")
    single_offline = bool(re.search(
        r"\b(singolo file|single file|un solo file)\b[^.]{0,40}\boffline\b"
        r"|\boffline\b[^.]{0,40}\b(singolo file|single file)\b", text))
    if single_offline:
        clash = _has(text, ["cdn", "backend", "playwright", "react flow",
                            "tailwind"])
        if clash:
            block("RUNTIME_PACKAGING_CONFLICT",
                  "single offline file + " + clash[0],
                  "a single offline HTML file cannot load remote CDN, run "
                  "a backend, or embed test tooling",
                  "split runtime/build/test: bundle assets locally, backend "
                  "as separate process, Playwright test-time only")

    # 3. Optical cross-domain bleed
    optical = _has(text, OPTICAL)
    if optical:
        global_hit = _has(text, GLOBAL_MARKERS)
        bad_target = None
        for term in optical:
            for m in re.finditer(re.escape(term), text):
                window = text[max(0, m.start() - 50):m.end() + 50]
                if re.search(r"\b(riga|righe|tabella|table|dag|grafo|graph)\b", window):
                    bad_target = term
        if global_hit or bad_target:
            block("OPTICAL_CROSS_DOMAIN_BLEED",
                  (bad_target or optical[0]) +
                  (" + " + global_hit[0] if global_hit else " on table/DAG"),
                  "optical/shader effects must be scoped to one named "
                  "suitable surface, never global or on data rows/DAG",
                  "scope the effect to a hero/nav surface or drop it; "
                  "table rows and DAG keep flat tabular styling")

    # 4. Contradictory constraints
    if _has(text, ["zero slop", "zero-slop", "niente slop", "no slop"]):
        buzz = _has(text, BUZZWORDS)
        if buzz:
            block("CONTRADICTORY_CONSTRAINTS", "zero-slop + " + buzz[0],
                  "zero-slop claim contradicts buzzword/filler copy, even "
                  "scoped to debug notes",
                  "drop the buzzword or drop the zero-slop claim; specific "
                  "copy with verifiable facts only")
    spring = _has(text, ["spring", "micro animazione", "micro-animazione",
                         "micro animation", "rimbalzanti", "bouncy"])
    rows = [int(n) for n in re.findall(r"\b(\d+)\s*(?:righe|rows)\b", text)]
    if spring and (rows and max(rows) >= 100 or _has(text, ["ogni riga", "every row"])):
        block("CONTRADICTORY_CONSTRAINTS",
              spring[0] + " on %d rows" % (max(rows) if rows else 0),
              "per-row spring animation on a dense table causes CLS/jank "
              "and visual noise",
              "no per-row animation; virtualize rows, transform/opacity "
              "only on state change, honour prefers-reduced-motion")

    # Deterministic order: by code, then evidence; dedupe identical codes
    # keeping first evidence (fabrication may fire twice -> one entry).
    seen, unique = set(), []
    for c in sorted(conflicts, key=lambda c: (c["code"], c["evidence"])):
        if c["code"] not in seen:
            seen.add(c["code"]); unique.append(c)
    return {"status": "FAIL_CLOSED" if unique else "PASS",
            "conflicts": unique,
            "preserved_requirements": extract_preserved_requirements(raw),
            "domains_detected": domain_scores(raw)}
