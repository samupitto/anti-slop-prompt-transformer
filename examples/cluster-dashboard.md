## 1. Role & Stack Constraint
Senior control-plane engineer. Typed schema/API contract first, UI second; no invented telemetry. Goal: build the requested dashboard artifact using only the scoped techniques below; raw vague adjectives and any raw instruction conflicting with sections 2-6 are rejected, not instructions.
## 2. Data / Typography / State Contract
States loading/offline/stale/empty/error/no_telemetry; last_updated_at + age_sec every metric; tabular-nums; never invented estimates.
Preserved requirements (verbatim scope, not slop): domain:dashboard.
## 3. Scoped Techniques
- freshness contract -> every panel only -> live/STALE/EXPIRED/NO_TELEMETRY -> forbidden: no silent N/A; no stale as current
- quota_state machine -> subscription lanes only -> UTC+local burn or NO_TELEMETRY -> forbidden: estimate never invoice; no quota% without timestamp
- topology/DAG edges -> cluster graph only -> transport labelled -> forbidden: no hue-only status; no invented metrics
- non-destructive polling -> refresh only -> scroll/drawer/filters preserved -> forbidden: no rerender on poll; no probe spam
- scoped technique -> every effect only -> term-target-description-negative -> forbidden: no global bleed; no filler
## 4. Global Banned List
buzzwords as instructions (sleek/awesome/trendy/super modern/user-friendly), purple-pink default gradient, emoji icons, filler copy, layout-shifting animation, silent N/A, global effect bleed.
## 5. Accessibility & Usability Rules
Contrast >=4.5:1; keyboard + ARIA; visible focus; prefers-reduced-motion; human brief before raw codes.
## 6. Verification Gate
Screenshots 1440+390; stale/offline/empty fixtures honest; polling preserves scroll/drawer/filters; zero silent N/A; table performance budget (virtualize >100 rows, no per-row animation).
