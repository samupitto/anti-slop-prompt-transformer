#!/usr/bin/env python3
"""Post-generation anti-slop detector: a CI gate for generated UI/copy.

The rest of this plugin is a *pre-generation* prompt compiler (it stops slop
being requested). This script is the other half: it reads what was actually
generated and fails CI when the output shows the classic tells. The idea --
detector-as-CI-gate, ignore comments/config, severity thresholds, a
cover-logo identity test, "not profiled" honesty, and rules that ship with
must-leave-alone cases -- is borrowed from post-generation UI/UX detector
skills (see technique-bank inspo note DgcCJMOIQ7T); no code is copied, the
rules below are written against this plugin's own banned list.

Pure standard library, deterministic, no network.

Usage:
    python3 detect_slop.py [--config FILE] [--format text|json]
                           [--fail-on error|warning]
                           [--profile web|dashboard|game|universal]
                           [--identity NAME] [--fact WORD ...]
                           [--brief FILE] PATH...

--brief takes the validated brief: its subject becomes the identity and
the defaults the user asked for (purple-pink gradient, emoji) are listed as
user_approved instead of reported. It cannot approve dishonest data.

Exit codes:
    0  clean, or findings only below the --fail-on threshold
    2  findings at or above the --fail-on threshold (the CI gate)
    1  usage / IO error (bad flags, missing path, unreadable config, ...)

Rules (default severity; override per rule in config):
    purple-pink-gradient      warning  purple->pink gradient, the AI default
    glassmorphism-overuse     warning  >2 backdrop-filter/blur in one file
    glass-on-table-row        error    backdrop-filter on tr/td/row selectors
    emoji-icon                warning  emoji used as icon in button/nav/link
    filler-copy               warning  stock filler phrases in copy
    visible-todo              warning  TODO / "da completare" left on the page
    layout-shifting-animation warning  animating width/height/top/left/margin
    missing-reduced-motion    warning  animations but no prefers-reduced-motion
    silent-na                 error    bare "N/A" in dashboard-ish code
    invented-data             error    Math.random feeding metrics/testimonials
    identity-missing          error    --identity name absent
    cover-logo                warning  name covered: the --fact words are absent

Every rule has must-leave-alone cases in tests/test_detector.py: legitimate
brand gradients, emoji in user content, an explained NO_TELEMETRY, dice
rolls, one glass nav, transform/opacity motion, prohibition lists that
*mention* the banned thing, and so on. A detector that flags those is slop
of another kind.

Suppressions:
    anti-slop-ignore-next-line [rule-id ...]   (in any comment syntax)
    anti-slop-ignore-line [rule-id ...]        (same line)
    anti-slop-ignore-file [rule-id ...]        (anywhere in the file)
    config JSON: {"ignore": [globs], "rules": {id: "off"|"warning"|"error"},
                  "fail_on": "error"|"warning", "identity": "Name",
                  "profile": "web"|"dashboard"|"game"|"universal"}
    With no rule id, an ignore comment suppresses every rule.

Honesty: checks this static pass cannot run (rendered contrast, runtime
FPS, the accessibility tree, ...) are reported under `not_profiled` in both
output formats. They are never reported as passed.
"""

import argparse
import fnmatch
import html
import json
import os
import re
import sys

from common import concepts, fold

TEXT_EXTENSIONS = {
    ".html", ".htm", ".css", ".js", ".mjs", ".ts", ".tsx", ".jsx",
    ".md", ".txt", ".py", ".json", ".vue", ".svelte",
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
PROFILES = ("web", "dashboard", "game", "universal")
SEVERITY_RANK = {"warning": 1, "error": 2}

RULES = {
    "purple-pink-gradient": {
        "severity": "warning",
        "message": "purple-to-pink gradient is the default AI look, not a brand choice",
        "fix": "use the brand palette, a single-hue ramp, or a flat surface; "
               "if purple/pink IS the brand, add an anti-slop-ignore comment saying so",
    },
    "glassmorphism-overuse": {
        "severity": "warning",
        "message": "backdrop-filter used more than twice in one file (glass on everything)",
        "fix": "keep glass for one chrome layer (e.g. sticky nav); make cards/panels opaque",
    },
    "glass-on-table-row": {
        "severity": "error",
        "message": "backdrop-filter on table rows: per-row blur tanks scroll performance",
        "fix": "remove blur from rows; use a flat row background and borders",
    },
    "emoji-icon": {
        "severity": "warning",
        "message": "emoji used as an icon in interactive chrome (button/nav/link)",
        "fix": "use a real icon (inline SVG) with an accessible label; emoji belong in content",
    },
    "filler-copy": {
        "severity": "warning",
        "message": "stock filler copy that says nothing about this product",
        "fix": "replace with a concrete, checkable claim about the actual product/place",
    },
    "visible-todo": {
        "severity": "warning",
        "message": "an unfinished marker is shown to the reader",
        "fix": "ask the user for the fact; until it arrives leave the block out, "
               "or use sample content labelled once",
    },
    "layout-shifting-animation": {
        "severity": "warning",
        "message": "animating a layout property (width/height/top/left/margin/padding) causes reflow/CLS",
        "fix": "animate transform/opacity instead (translate/scale), keep layout static",
    },
    "missing-reduced-motion": {
        "severity": "warning",
        "message": "animations present but no prefers-reduced-motion handling in the scanned set",
        "fix": "add @media (prefers-reduced-motion: reduce) that disables/shortens animation",
    },
    "silent-na": {
        "severity": "error",
        "message": "bare 'N/A' with no reason: silent missing data in a dashboard",
        "fix": "show an explicit state (NO_TELEMETRY / STALE / ERROR) with last-updated age, "
               "or explain the N/A in a comment naming the state",
    },
    "invented-data": {
        "severity": "error",
        "message": "random numbers feeding metrics/testimonials: invented data presented as real",
        "fix": "wire the real data source, or label the fixture as sample data in the UI",
    },
    "identity-missing": {
        "severity": "error",
        "message": "the product/brand name does not appear in the output",
        "fix": "put the name in the output (title, header, copy)",
    },
    "cover-logo": {
        "severity": "warning",
        "message": "with the name covered, nothing in the visible text says whose page this is",
        "fix": "write copy only this subject could use: its craft, place, material, people",
    },
}

# Checks a static text pass cannot honestly run. Reported, never passed.
NOT_PROFILED = [
    {"check": "contrast ratios",
     "reason": "needs rendered foreground/background pairs, not source text"},
    {"check": "runtime FPS / frame timing",
     "reason": "needs the page running; static scan cannot measure jank"},
    {"check": "accessibility tree / screen-reader order",
     "reason": "needs a browser a11y tree, not markup text"},
    {"check": "visual identity",
     "reason": "the logo-cover test here reads text; look-and-feel needs screenshots"},
    {"check": "the user's must and forbidden lists",
     "reason": "go through the brief by hand; this scan only knows the generic rules"},
    {"check": "whether displayed data is true",
     "reason": "only random-generation tells are flagged; plausible fake constants pass unseen"},
]

# rule -> ideas a brief must request for the finding to be the user's choice
APPROVABLE = {"purple-pink-gradient": {"purple", "pink", "gradient"},
              "emoji-icon": {"emoji"}}

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]"
)
PURPLE_RE = re.compile(
    r"purple|violet|fuchsia|magenta|indigo|#a855f7|#8b5cf6|#7c3aed|#d946ef|#9333ea|#6d28d9",
    re.IGNORECASE)
PINK_RE = re.compile(
    r"pink|rose|#ec4899|#db2777|#f472b6|#e879f9|#ff6ec7|#f43f5e",
    re.IGNORECASE)
GRADIENT_RE = re.compile(r"(?:linear|radial|conic)-gradient\s*\(([^)]{0,400})\)",
                         re.IGNORECASE | re.DOTALL)
TAILWIND_GRADIENT_RE = re.compile(r"bg-gradient-to-\w+|bg-linear-to-\w+", re.IGNORECASE)
BACKDROP_RE = re.compile(r"backdrop-filter\s*:|backdrop-blur", re.IGNORECASE)
ROW_GLASS_CSS_RE = re.compile(
    r"(?:^|[\s,>+~])(tr|td|th|\.(?:[\w-]*[-_])?rows?(?:[-_][\w-]*)?(?![\w-])|"
    r"(?-i:\.[\w-]*[a-z]Rows?(?![a-z])[\w-]*)|\[role\s*=\s*['\"]?row['\"]?\])"
    r"[^{]{0,120}\{[^}]{0,400}?backdrop-filter\s*:",
    re.IGNORECASE | re.DOTALL)
ROW_GLASS_TAG_RE = re.compile(
    r"<(?:tr|td|th)\b[^>]{0,300}?(?:backdrop-blur|backdrop-filter)", re.IGNORECASE)
FILLER_PHRASES = [
    "crafted with love",
    "where every cup tells a story",
    "every cup tells a story",
    "seamless experience",
    "seamlessly integrate",
    "elevate your experience",
    "elevate your",
    "unlock the power",
    "in today's fast-paced world",
    "in todays fast-paced world",
    "take your experience to the next level",
    "to the next level",
    "your journey begins",
    "journey begins here",
    "something for everyone",
    "made with passion",
    "taste the difference",
    "where quality meets",
    "look no further",
    "we've got you covered",
    "game-changer",
    "cutting-edge solution",
    "world-class experience",
    "unforgettable experience",
    "delight your senses",
    "a hidden gem",
    "fatto con amore",
    "creato con amore",
    "creata con amore",
    "fatto con passione",
    "esperienza indimenticabile",
    "esperienza unica nel suo genere",
    "dove la qualità incontra",
    "dove la tradizione incontra",
    "a 360 gradi",
    "soluzioni su misura per ogni esigenza",
    "il tuo viaggio inizia",
    "al livello successivo",
]
FILLER_RE = re.compile(
    "|".join(re.escape(p) for p in sorted(FILLER_PHRASES, key=len, reverse=True)),
    re.IGNORECASE)
LAYOUT_PROPS = r"(?:width|height|top|left|right|bottom|margin(?:-\w+)?|padding(?:-\w+)?)"
TRANSITION_LAYOUT_RE = re.compile(
    r"transition(?:-property)?\s*:[^;{}]*(?<![\w-])(?:(?:max|min)-|border-(?:\w+-)?(?=width))?"
    + LAYOUT_PROPS + r"(?![\w-])", re.IGNORECASE)
TRANSITION_ALL_RE = re.compile(r"transition\s*:\s*all\b|transition-all\b", re.IGNORECASE)
KEYFRAMES_RE = re.compile(r"@keyframes\s+[\w-]+\s*\{", re.IGNORECASE)
KEYFRAME_LAYOUT_RE = re.compile(r"(?<![\w-])" + LAYOUT_PROPS + r"\s*:", re.IGNORECASE)
ANIMATION_PRESENT_RE = re.compile(
    r"@keyframes|animation\s*:|transition\s*:|animate-[\w-]+|transition-[\w-]+",
    re.IGNORECASE)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion", re.IGNORECASE)
NA_RE = re.compile(r"\bN/A\b", re.IGNORECASE)
DASHBOARDISH_RE = re.compile(
    r"dashboard|metric|telemetry|quota|panel|uptime|latency|last_updated|stale|node|cluster",
    re.IGNORECASE)
RANDOM_RE = re.compile(r"Math\.random\s*\(|random\.(?:random|randint|uniform)\s*\(")
DATA_KEYWORD_RE = re.compile(
    r"metric|users?|revenue|testimonial|rating|reviews?|sales|visitors|growth|"
    r"uptime|latency|cpu|quota|customers|downloads|subscribers|conversion|traffic|"
    r"active_now|online_now|signups",
    re.IGNORECASE)
STRONG_DATA_KEYWORD_RE = re.compile(
    r"testimonial|revenue|reviews?|customers|subscribers|signups", re.IGNORECASE)
# Matched after camelCase is split. Word starts only: "scroll" is not a dice
# roll, and a "metric-card" is not a playing card.
GAME_CONTEXT_RE = re.compile(
    r"(?<![a-z])(?:dice|loot|spawn|shuffl|particle|enem(?:y|ies)|damage|"
    r"critical[\s_-]*(?:hit|strike|chance)|procedural|seed|deck|roll|"
    r"(?:draw|deal|play|hand)\w*[\s_-]*cards?|drop[\s_-]*chance|gacha|"
    r"random[\s_-]*encounter)", re.IGNORECASE)
# A line that prohibits/explains the banned thing is not itself a violation.
PROHIBITION_RE = re.compile(
    r"\b(?:no|never|zero|banned|ban|avoid|without|not|don't|do not|prohibit\w*|forbid\w*)\b",
    re.IGNORECASE)
BANNED_HEADING_RE = re.compile(r"^#{1,6}\s+.*\b(?:banned|prohibit\w*|never|avoid)\b",
                               re.IGNORECASE)
HEADING_RE = re.compile(r"^#{1,6}\s+")
COMMENT_RE = re.compile(r"^\s*(?://|#|/\*|\*|<!--)")
IGNORE_RE = re.compile(
    r"anti-slop-ignore-(next-line|line|file)\b([^\n*]*(?:\*/|-->)?)", re.IGNORECASE)
BUTTON_BLOCK_RE = re.compile(
    r"<(?:button|nav)\b[^>]*>(.*?)</(?:button|nav)>", re.IGNORECASE | re.DOTALL)
LINK_ICON_RE = re.compile(
    r"<a\b[^>]{0,200}?(?:class|className)\s*=\s*[\"'][^\"']*\b(?:icon|btn|button|nav)[^\"']*[\"']"
    r"[^>]*>([^<]{0,80})</a>",
    re.IGNORECASE)


class UsageError(Exception):
    pass


def parse_ignore_ids(tail):
    """Rule ids named after an ignore marker; [] means 'all rules'."""
    tail = re.sub(r"(\*/|-->).*$", "", tail)
    ids = [t.strip(":") for t in re.split(r"[\s,]+", tail.strip())]
    if ids and "-" in ids[0] and ids[0] not in RULES:
        return None  # a mistyped rule must not silence the others
    return [t for t in ids if t in RULES]


def collect_files(paths, ignore_globs):
    files, skipped, folders = [], 0, []
    for path in paths:
        if not os.path.exists(path):
            raise UsageError("path not found: %s" % path)
        if os.path.isfile(path):
            candidates = [path]  # explicit file: scan regardless of extension
        else:
            candidates = []
            for root, dirs, names in os.walk(path):
                folders += [os.path.join(root, d) for d in sorted(dirs)
                            if d in SKIP_DIRS]
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in sorted(names):
                    if name.lower() == "prompt.md":
                        continue  # the order, not the work: it would satisfy
                        # the identity and reduced-motion rules by itself
                    if os.path.splitext(name)[1].lower() in TEXT_EXTENSIONS:
                        candidates.append(os.path.join(root, name))
        for candidate in candidates:
            posix = candidate.replace(os.sep, "/")
            if any(fnmatch.fnmatch(posix, g) or fnmatch.fnmatch(os.path.basename(posix), g)
                   or fnmatch.fnmatch(posix, g.lstrip("/")) for g in ignore_globs):
                skipped += 1
                continue
            files.append(candidate)
    return files, skipped, folders


def read_text(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    if b"\x00" in raw[:8192]:
        return None  # binary
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace")


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


class FileScan:
    def __init__(self, path, text):
        self.path = path
        self.text = text
        self.lines = text.split("\n")
        self.findings = []
        self.ignore_file = set()       # rule ids, or {"*"}
        self.ignore_next = {}          # line number -> set of rule ids or {"*"}
        self.ignore_same = {}
        self._parse_ignores()
        self.banned_section_lines = self._banned_section_lines()

    def _parse_ignores(self):
        for i, line in enumerate(self.lines, start=1):
            for m in IGNORE_RE.finditer(line):
                kind, ids = m.group(1).lower(), parse_ignore_ids(m.group(2))
                if ids is None:
                    continue
                target = set(ids) if ids else {"*"}
                if kind == "file":
                    self.ignore_file |= target
                elif kind == "next-line":
                    self.ignore_next.setdefault(i + 1, set()).update(target)
                else:
                    self.ignore_same.setdefault(i, set()).update(target)

    def _banned_section_lines(self):
        """Lines under a markdown heading like '## Global Banned List'.

        Prohibition lists mention the banned thing; mentioning is not doing.
        """
        banned, in_banned = set(), False
        for i, line in enumerate(self.lines, start=1):
            if HEADING_RE.match(line):
                in_banned = bool(BANNED_HEADING_RE.match(line))
            elif in_banned:
                banned.add(i)
        return banned

    def suppressed(self, rule, line):
        for scope in (self.ignore_file, self.ignore_next.get(line, set()),
                      self.ignore_same.get(line, set())):
            if "*" in scope or rule in scope:
                return True
        return False

    def add(self, rule, line, evidence, severity=None, message=None):
        if self.suppressed(rule, line):
            return
        meta = RULES[rule]
        self.findings.append({
            "rule": rule,
            "severity": severity or meta["severity"],
            "file": self.path,
            "line": line,
            "evidence": evidence.strip()[:160],
            "message": message or meta["message"],
            "fix": meta["fix"],
        })

    def evidence_at(self, line):
        if 1 <= line <= len(self.lines):
            return self.lines[line - 1]
        return ""


def check_gradient(scan):
    for m in GRADIENT_RE.finditer(scan.text):
        body = m.group(1)
        if PURPLE_RE.search(body) and PINK_RE.search(body):
            line = line_of(scan.text, m.start())
            scan.add("purple-pink-gradient", line, scan.evidence_at(line))
    for i, line in enumerate(scan.lines, start=1):
        if TAILWIND_GRADIENT_RE.search(line) and PURPLE_RE.search(line) and PINK_RE.search(line):
            scan.add("purple-pink-gradient", i, line)


def check_glass(scan):
    hits = [line_of(scan.text, m.start()) for m in BACKDROP_RE.finditer(scan.text)]
    if len(hits) > 2:
        line = hits[2]  # the third use is where chrome becomes wallpaper
        scan.add("glassmorphism-overuse", line, scan.evidence_at(line),
                 message="%s (%d uses in this file)" % (RULES["glassmorphism-overuse"]["message"],
                                                        len(hits)))
    for m in ROW_GLASS_CSS_RE.finditer(scan.text):
        line = line_of(scan.text, m.start(1))  # selector, not leading whitespace
        scan.add("glass-on-table-row", line, scan.evidence_at(line))
    for m in ROW_GLASS_TAG_RE.finditer(scan.text):
        line = line_of(scan.text, m.start())
        scan.add("glass-on-table-row", line, scan.evidence_at(line))


def check_emoji_icon(scan, approved=False):
    """If the user asked for emoji, only an emoji-only control is reported."""
    for pattern in (BUTTON_BLOCK_RE, LINK_ICON_RE):
        for m in pattern.finditer(scan.text):
            if not EMOJI_RE.search(m.group(1)):
                continue
            named = "aria-label" in m.group(0) or re.search(
                r"\w", re.sub(r"(?s)<[^>]*>", "", m.group(1)))
            if approved and named:
                continue
            line = line_of(scan.text, m.start())
            scan.add("emoji-icon", line, scan.evidence_at(line),
                     message="an emoji is the only label of this control"
                     if approved else None)


def check_filler(scan):
    for i, line in enumerate(scan.lines, start=1):
        if i in scan.banned_section_lines:
            continue
        for m in FILLER_RE.finditer(line):
            # Quoted as an example of what to avoid, e.g. banned: "seamless experience"
            if PROHIBITION_RE.search(line[:m.start()]):
                continue
            scan.add("filler-copy", i, line,
                     message="filler copy: %r says nothing about this product" % m.group(0))


TODO_EXTENSIONS = {".html", ".htm", ".vue", ".svelte", ".js", ".mjs", ".jsx",
                   ".ts", ".tsx"}
CODE_COMMENT_RE = re.compile(r"(?s)<!--.*?-->|/\*.*?\*/|(?<![:\w])//[^\n]*")
TODO_RE = re.compile(r"\b(?:TODO|TBD)\b")
# Only when the marker opens a text or a string: "Da completare", not
# "attivit\u00e0 da completare".
UNFINISHED_RE = re.compile(
    r"(?i)(?:^|[>\"'`])\s*[\[(]?(?:da (?:completare|inserire|definire)|"
    r"to be (?:completed|confirmed|defined)|lorem ipsum)\b")
TASK_BOARD_RE = re.compile(r"\b(?:DONE|DOING|IN_PROGRESS)\b")


def check_visible_todo(scan):
    if os.path.splitext(scan.path)[1].lower() not in TODO_EXTENSIONS:
        return
    shown = CODE_COMMENT_RE.sub(
        lambda m: re.sub(r"[^\n]", " ", m.group(0)), scan.text)
    board = TASK_BOARD_RE.search(shown)
    for i, line in enumerate(shown.splitlines(), start=1):
        if UNFINISHED_RE.search(line) or (TODO_RE.search(line) and not board):
            scan.add("visible-todo", i, scan.evidence_at(i))


def check_layout_animation(scan):
    for i, line in enumerate(scan.lines, start=1):
        if TRANSITION_LAYOUT_RE.search(line) or TRANSITION_ALL_RE.search(line):
            scan.add("layout-shifting-animation", i, line)
    # @keyframes blocks: brace-match from the opening brace, look for layout props.
    for m in KEYFRAMES_RE.finditer(scan.text):
        depth, pos = 1, m.end()
        while pos < len(scan.text) and depth:
            if scan.text[pos] == "{":
                depth += 1
            elif scan.text[pos] == "}":
                depth -= 1
            pos += 1
        block = scan.text[m.end():pos]
        hit = KEYFRAME_LAYOUT_RE.search(block)
        if hit:
            line = line_of(scan.text, m.end() + hit.start())
            scan.add("layout-shifting-animation", line, scan.evidence_at(line))


def check_silent_na(scan, profile):
    if profile in ("web", "game") and not DASHBOARDISH_RE.search(scan.text):
        return
    if profile == "universal" and not DASHBOARDISH_RE.search(scan.text):
        return  # "N/A" in a form/label is not dashboard data honesty
    for i, line in enumerate(scan.lines, start=1):
        m = NA_RE.search(line)
        if not m or i in scan.banned_section_lines:
            continue
        if "NO_TELEMETRY" in line or "no_telemetry" in line:
            continue  # explained state, not silent
        if COMMENT_RE.match(line) and re.search(
                r"no_telemetry|stale|offline|not (?:yet )?(?:collected|available)|reason",
                line, re.IGNORECASE):
            continue  # comment explaining why there is no value
        if PROHIBITION_RE.search(line[:m.start()]):
            continue  # "no silent N/A" is the rule, not a violation
        scan.add("silent-na", i, line)


def check_invented_data(scan, profile):
    for i, line in enumerate(scan.lines, start=1):
        if not RANDOM_RE.search(line):
            continue
        window = "\n".join(scan.lines[max(0, i - 3):i + 2])
        if GAME_CONTEXT_RE.search(re.sub(r"([a-z])([A-Z])", r"\1 \2", window)):
            continue  # dice/loot/shuffle: randomness is the mechanic
        keyword = STRONG_DATA_KEYWORD_RE if profile == "game" else DATA_KEYWORD_RE
        if keyword.search(window):
            scan.add("invented-data", i, line)


def check_missing_reduced_motion(scans):
    if any(REDUCED_MOTION_RE.search(s.text) for s in scans):
        return  # handled somewhere in the scanned set
    for scan in scans:
        m = ANIMATION_PRESENT_RE.search(scan.text)
        if m:
            line = line_of(scan.text, m.start())
            scan.add("missing-reduced-motion", line, scan.evidence_at(line))


def visible_text(scan):
    """What a reader sees: no title, script, style, comments or attributes."""
    text = scan.text
    if os.path.splitext(scan.path)[1].lower() in (".html", ".htm", ".vue", ".svelte"):
        text = re.sub(r"(?is)<!--.*?-->|<(script|style|title)\b.*?</\1\s*>", " ", text)
        text = re.sub(r"(?s)<[^>]*>", " ", text)
    return html.unescape(text)


def check_identity(scans, name, facts):
    """(result, findings): name present, then the logo-cover test."""
    found = any(name.lower() in html.unescape(s.text).lower() for s in scans)
    result = {"name": name, "found": found}
    findings = []

    def add(rule, evidence):
        meta = RULES[rule]
        findings.append({"rule": rule, "severity": meta["severity"], "file": "<scan>",
                         "line": 0, "evidence": evidence, "message": meta["message"],
                         "fix": meta["fix"]})

    if not found:
        add("identity-missing", "searched %d file(s) for %r" % (len(scans), name))
    if facts:
        covered = " ".join(fold(visible_text(s)).replace(fold(name), " ") for s in scans)
        result["facts_found"] = [f for f in facts if fold(f) in covered]
        if len(result["facts_found"]) < min(2, len(facts)):
            add("cover-logo", "name covered; found %d of %s"
                % (len(result["facts_found"]), ", ".join(facts)))
    return result, findings


def load_brief(path):
    from compile import requested_concepts
    from route import route_artifact
    from validate_brief import read_brief, validate_brief
    try:
        brief = read_brief(path)
    except (OSError, ValueError) as exc:
        raise UsageError("cannot read brief %s: %s" % (path, exc))
    errors = validate_brief(brief)
    if errors:
        raise UsageError("invalid brief: " + "; ".join(errors))
    requested = requested_concepts(brief)
    folder = route_artifact(brief["artifact"]["value"])["folder"]
    return ((brief.get("subject") or {}).get("value"),
            sorted(rule for rule, ideas in APPROVABLE.items()
                   if ideas <= requested),
            folder if folder in PROFILES else None)


def load_config(path):
    if not path:
        return {}
    try:
        with open(path, "r", encoding="utf-8") as fh:
            config = json.load(fh)
    except OSError as exc:
        raise UsageError("cannot read config %s: %s" % (path, exc))
    except json.JSONDecodeError as exc:
        raise UsageError("config %s is not valid JSON: %s" % (path, exc))
    if not isinstance(config, dict):
        raise UsageError("config %s must be a JSON object" % path)
    for rule, level in (config.get("rules") or {}).items():
        if rule not in RULES:
            raise UsageError("config: unknown rule %r (known: %s)"
                             % (rule, ", ".join(sorted(RULES))))
        if level not in ("off", "warning", "error"):
            raise UsageError("config: rule %s level must be off|warning|error" % rule)
    if config.get("fail_on") not in (None, "warning", "error"):
        raise UsageError("config: fail_on must be warning|error")
    if config.get("profile") not in (None,) + PROFILES:
        raise UsageError("config: profile must be one of %s" % "|".join(PROFILES))
    if config.get("identity") is not None and not isinstance(config["identity"], str):
        raise UsageError("config: identity must be a string or null")
    if config.get("ignore") is not None and not (
            isinstance(config["ignore"], list)
            and all(isinstance(g, str) for g in config["ignore"])):
        raise UsageError("config: ignore must be a list of glob strings")
    return config


def run(paths, config, profile, fail_on, identity, facts=(), approved=()):
    ignore_globs = config.get("ignore") or []
    files, skipped, folders = collect_files(paths, ignore_globs)
    if not files:
        raise UsageError("no scannable files under: %s" % ", ".join(paths))

    scans = []
    for path in files:
        try:
            text = read_text(path)
        except OSError as exc:
            raise UsageError("cannot read %s: %s" % (path, exc))
        if text is None:
            skipped += 1
            continue
        scans.append(FileScan(path, text))
    if not scans:
        raise UsageError("no scannable (non-binary) files under: %s" % ", ".join(paths))

    for scan in scans:
        check_gradient(scan)
        check_glass(scan)
        check_emoji_icon(scan, "emoji-icon" in approved)
        check_filler(scan)
        check_visible_todo(scan)
        check_layout_animation(scan)
        check_silent_na(scan, profile)
        check_invented_data(scan, profile)
    check_missing_reduced_motion(scans)

    findings = [f for scan in scans for f in scan.findings]

    identity_result = None
    if identity:
        identity_result, missing = check_identity(scans, identity, list(facts))
        findings += missing
    findings = [f for f in findings if f["rule"] not in approved
                or f["rule"] == "emoji-icon"]
    not_profiled = list(NOT_PROFILED)
    if not (identity and facts):
        not_profiled.append({"check": "logo-cover test",
                             "reason": "needs --identity and at least one --fact"})

    # Config severity overrides / off switches.
    overrides = config.get("rules") or {}
    kept = []
    for finding in findings:
        level = overrides.get(finding["rule"])
        if level == "off":
            continue
        if level:
            finding = dict(finding, severity=level)
        kept.append(finding)
    findings = sorted(kept, key=lambda f: (f["file"], f["line"], f["rule"]))

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    by_rule = {}
    for f in findings:
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1

    threshold = SEVERITY_RANK[fail_on]
    gated = any(SEVERITY_RANK[f["severity"]] >= threshold for f in findings)
    status = "fail" if gated else ("warn" if findings else "pass")

    return {
        "status": status,
        "profile": profile,
        "fail_on": fail_on,
        "findings": findings,
        "summary": {
            "files_scanned": len(scans),
            "files_skipped": skipped,
            "folders_skipped": folders,
            "findings": len(findings),
            "errors": errors,
            "warnings": warnings,
            "by_rule": by_rule,
        },
        "user_approved": list(approved),
        "not_profiled": not_profiled,
        "identity": identity_result,
    }, (2 if gated else 0)


def render_text(result):
    out = []
    for f in result["findings"]:
        out.append("%s:%d: %s [%s] %s" % (f["file"], f["line"], f["severity"],
                                           f["rule"], f["message"]))
        if f["evidence"]:
            out.append("    evidence: %s" % f["evidence"])
        out.append("    fix: %s" % f["fix"])
    s = result["summary"]
    out.append("")
    out.append("Scanned %d file(s), skipped %d. Findings: %d (%d error, %d warning). "
               "Fail-on: %s. Profile: %s."
               % (s["files_scanned"], s["files_skipped"], s["findings"],
                  s["errors"], s["warnings"], result["fail_on"], result["profile"]))
    if s["folders_skipped"]:
        out.append("Folders not scanned (name one as a path to scan it): %s."
                   % ", ".join(s["folders_skipped"]))
    if result["identity"]:
        ident = result["identity"]
        out.append("Identity: %r %s." % (ident["name"], "found" if ident["found"]
                                         else "NOT FOUND"))
    quiet = [r for r in result["user_approved"] if r != "emoji-icon"]
    if quiet:
        out.append("Requested by the user, not reported: %s." % ", ".join(quiet))
    if "emoji-icon" in result["user_approved"]:
        out.append("Emoji requested by the user: reported only where one is "
                   "the only label of a control.")
    out.append("Not profiled (not checked, not passed):")
    for item in result["not_profiled"]:
        out.append("  - %s: %s" % (item["check"], item["reason"]))
    verdict = {"pass": "PASS (no findings; not-profiled checks above were not run)",
               "warn": "WARN (findings below the fail-on threshold)",
               "fail": "FAIL (findings at/above the fail-on threshold)"}[result["status"]]
    out.append(verdict)
    return "\n".join(out)


class Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse exits 2; our contract: 2 = gate, 1 = usage
        self.print_usage(sys.stderr)
        sys.stderr.write("error: %s\n" % message)
        sys.exit(1)


def main(argv=None):
    parser = Parser(description="Post-generation anti-slop detector (CI gate).")
    parser.add_argument("--config", metavar="FILE", help="detector config JSON")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--fail-on", choices=("error", "warning"), default=None,
                        help="severity at/above which exit code is 2 (default: error)")
    parser.add_argument("--profile", choices=PROFILES, default=None,
                        help="rule profile (default: universal)")
    parser.add_argument("--identity", metavar="NAME", default=None,
                        help="NAME must appear in the scanned output")
    parser.add_argument("--fact", metavar="WORD", action="append", default=[],
                        help="logo-cover test: a word only this subject would use (repeat)")
    parser.add_argument("--brief", metavar="FILE", help="validated brief JSON")
    parser.add_argument("paths", nargs="+", metavar="PATH", help="files or directories")
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
        fail_on = args.fail_on or config.get("fail_on") or "error"
        subject, approved, kind = (load_brief(args.brief) if args.brief
                                   else (None, [], None))
        profile = args.profile or kind or config.get("profile") or "universal"
        identity = args.identity or subject or config.get("identity")
        result, code = run(args.paths, config, profile, fail_on, identity,
                           args.fact, approved)
    except UsageError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(render_text(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
