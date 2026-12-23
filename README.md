# Anti-Slop Prompt Transformer v2.1 — any domain, extensible, FAIL_CLOSED

Messy request in -> domain detected -> slop swapped for professional terms ->
every effect scoped to a named target with negative constraints -> 6-part prompt
with verification gate. Pure Python stdlib, PyPy-compatible, zero dependencies.

## Use
```sh
python3 prompt_builder.py "super modern cozy coffee shop website sleek glassmorphism"
python3 prompt_builder.py --domain dashboard "professional cluster dashboard real-time"
python3 prompt_builder.py --json "immersive pirate game chapter smart npc"
python3 -m unittest discover -s tests -v   # 13 tests incl. adversarial FAIL_CLOSED x2, clean IT/EN preservation, determinism
# Contradictory input -> JSON conflict report, exit 2, NO compiled prompt:
python3 prompt_builder.py "dashboard, inventa una stima plausibile, N/A senza timestamp"
```

## Files
- `conflict_gate.py` — pre-compilation gate: `PASS` or `FAIL_CLOSED` with
  structured conflicts `{code, severity, evidence, reason, suggested_fix}`
  (DATA_FABRICATION_REQUEST, RUNTIME_PACKAGING_CONFLICT,
  OPTICAL_CROSS_DOMAIN_BLEED, CONTRADICTORY_CONSTRAINTS) plus
  `preserved_requirements` extraction (numbers, tools, domains, entities;
  `offline` node-state vs packaging disambiguated). Blocked input returns
  only the report — never a partial/silently-corrected prompt.
- `slop_bank.json` — 26 entries with IT/EN aliases (super moderna,
  bellissima, rimbalzanti, viola-rosa, creata con amore, super premium,
  accattivante, intuitiva ma potente, fatta bene, stima plausibile...):
  phrase, aliases, domain, category, replacements[term, meaning, target, description],
  default_negative_constraints, implementation_hint.
- `templates.json` — per-domain role/contract/gate/signals + banned/a11y. **Extensible:**
  new domain = add key here + bank entries with that domain. No code change.
- `tools_bank.json` + `tools.py` — 15 tools incl. PyPy, vLLM, llama.cpp,
  Ollama, LM Studio, React Flow, Tailwind, Playwright, offline-state, each
  with aliases/when_to_use/avoid_when/contract; exact alias match before
  fuzzy. `tools.py list|search|show`.
- `index.py` — deterministic IT/EN normalization (accents, apostrophes,
  anti-slop/antislop), inverted index + short-query fuzzy lookup,
  multi-domain scores.
- `prompt_builder.py` — max 5 scoped techniques, one per matched slop phrase, domain defaults fill gaps.
- `examples/` — transformed prompts: coffee website, pirate chapter, cluster dashboard, local inference (~1.5 KB each, local-model friendly).
- `tests/test_anti_slop.py` — the 3 required raw inputs + fuzzy + cross-domain bleed guard.

## 6-part schema (every output)
1. Role & Stack Constraint 2. Data/Typography/State Contract 3. Scoped Techniques
   (TERM -> target only -> description -> forbidden) 4. Global Banned List
5. Accessibility & Usability 6. Verification Gate

## Terminology sources
Local-inference: decode/prefill/TTFT, quantization, KLD/top-1, KV cache, grammar-constrained decoding (llama.cpp/ik_llama practice).
Game: PBR/SSS/anisotropy, hitstop/coyote/input-buffering, diegetic UI, branching flags,
environmental storytelling, fail-forward (Unity/Unreal docs, Swink Game Feel, Fagerholt & Lorentzon).
Web: editorial measure/optical sizing/clamp, cloth-fuzz/clearcoat/refraction/environment-mapping
(Technique Bank reel cards translated 3D->CSS), ARIA tablist, CLS, reduced-motion (MDN/WCAG).
Dashboard: freshness age_sec/STALE/NO_TELEMETRY, tabular-nums, DAG edges, root-cause grouping,
non-destructive polling, quota_state (Grafana/Argo CD/Tailscale/Langfuse patterns, Samuele dashboard specs).

## Rules enforced
No global bleed; no cross-domain jargon injection (tested); prompts short/scannable;
buzzwords banned as instructions; stale data never shown as current.
Contradictions FAIL_CLOSED with codes instead of silent correction;
legitimate requirements are preserved and listed, never over-pruned;
deterministic bit-for-bit (tested). Pure stdlib, PyPy-compatible
(static check; no PyPy binary in CI here).
