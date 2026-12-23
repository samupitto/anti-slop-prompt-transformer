# Best practices round 2 — merged 2026-12-23 (v0.0.2)

Bank 26 -> 88 entries, 180 replacement terms. Sources: reel niches
(TERMINOLOGY-ADDITIONS.json), Lauren Tan/top-engineer synthesis
(PROMPT-CRAFTING.md), plus round-2 terminology research: game balance
(win/pick-rate brackets, TTK targets), replayability variance axes,
pixel-perfect visual-regression tolerances, SEO indexability contract,
single-pane panel budget, health-score -> SLI/SLO error budget,
predictive-insights precision/recall, lightweight-model memory fit
(weights+KV+headroom), no-quality-loss quantization delta report,
clean-modern 8-point spacing tokens.

Admission rule unchanged: term + exact target + mechanism + numeric
parameter + negative constraint + observable test. Numeric ranges are
starting parameters to specify, not universal thresholds; attach genre,
sample size, hardware, model and workload.

Conflicts harmonized at merge:
- bloom: only above highlight threshold, never as art direction
  (cinematic lighting aligned with realistic-graphics ban).
- target size: 24px AA floor, 44px touch/primary (both encoded).
- reduced-motion: crossfade preserving state, not global 0.01ms kill.
- bento grid: evidence tiles ranked by proof, not decorative tiles.
- impactful: game alias stays combat-only; "impactful hero" is web.
- accessible gameplay vs accessible website: distinct phrases/targets.
- balanced = viability/TTK; challenging-but-fair = telegraph/death-cause.
- health score / everything green: worst-child rollup + SLI/SLO, no
  composite without disclosed weights.
- feature phrases (dark mode, bento, parallax, destructible, dynamic
  weather, mobile-first) are preserved requirements, never scrubbed;
  only adjective slop is scrubbed from the user-request data block.
- alias dedup enforced by test: no alias owned by two entries.

Domain signals extended for new vocabulary (inference/inferenza/ryzen/
laptop/gpu/model, gameplay artifact) with threshold unchanged, so
ambiguous single signals still stay universal.

## Prompt-crafting proposals (not yet encoded, conflict-checked)
Why-attached constraints; calibrate intensity (conditional triggers, no
blanket MUST); soft-priority ladder (hard conflicts still FAIL_CLOSED);
UNKNOWN:<field> abstention branch; anti-anchoring hypothesis tagging;
quote-first grounding for long sources; per-artifact verbosity map;
tool-call dependency topology (batch independent, sequence dependent,
never invent parameters); decomposition topology chain/aggregate/single
inside 6-part schema; complexity budget vs overengineering/test-fitting;
competing hypotheses <=3 with disconfirming evidence; cache-stable
prefix (stable instructions -> sources -> volatile task); promote
recurring corrections to deterministic checks; ablation-earn-bytes
governance; preserved-requirement clause IDs R1..Rn mapped to evidence.
Sources: Anthropic/OpenAI/Google prompting guides, poteto.fyi.

## Round 3 sectors merged (v0.0.2, 118 entries / 211 terms)
Design/optimization: semantic tokens, modular type scale, dual
WCAG+APCA contrast (WCAG legal gate, APCA diagnostic), reflow survival,
duration-token motion, capped elevation, JS budget CI, long-task
elimination, rendered-size images, DOM budget. Vibrant 60-30-10 and
reduced-motion crossfade already present (blanket 0.01ms rejected as
primary; crossfade preserving state wins).
Dashboard/inference/agent: semantic status color map, cardinality +
tail sampling, tok/s split report, effective context, speculative
acceptance contract, roofline MFU/MBU, pass^k multi-agent eval,
high-signal token ratio.
Rendering = NEW domain (templates.json, zero code change): binary
metallic, physical light units, shadow-texel world size (not texture
texel density), screen-size LOD, instancing/co-visibility merge, GI
probe leak control, TAA history rejection (resolve before bloom),
transparent overdraw budget, sun-sky ratio, AOV noise triage, ACEScg
pipeline, shutter-angle motion blur. Budgets in pass-ms vs 16.6ms
frame entry, never FPS-only.
Orkas dispatch (Orkas-AI/Orkas, MIT, Commander+specialists): three
delegation verbs dispatch_to (result returns, named next step) /
hand_off_to (turn transfers, agent answers) / run_worker (anonymous
isolated, no history); deterministic admission (same-actor serial,
per-session cap, named-task gate), queued != done; concurrency
semaphores global/nested, commander-only dispatch = deadlock-free;
claim-confirm task board with auto-advance cap; idle reflection
competence files with cooldown.
