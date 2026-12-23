# Anti-Slop Prompt Transformer v2 — any domain, extensible

Messy request in -> domain detected -> slop swapped for professional terms ->
every effect scoped to a named target with negative constraints -> 6-part prompt
with verification gate. Pure Python stdlib, PyPy-compatible, zero dependencies.

## Use
```sh
python3 prompt_builder.py "super modern cozy coffee shop website sleek glassmorphism"
python3 prompt_builder.py --domain dashboard "professional cluster dashboard real-time"
python3 prompt_builder.py --json "immersive pirate game chapter smart npc"
python3 -m unittest discover -s tests -v   # 8 tests: coffee / pirate / cluster / local-inference / tools / fuzzy / no-bleed
```

## Files
- `slop_bank.json` — 23 entries (game 6, web 6, dashboard 5, local-inference 4, universal 2):
  phrase, aliases, domain, category, replacements[term, meaning, target, description],
  default_negative_constraints, implementation_hint.
- `templates.json` — per-domain role/contract/gate/signals + banned/a11y. **Extensible:**
  new domain = add key here + bank entries with that domain. No code change.
- `tools_bank.json` + `tools.py` — tool catalog (prompt-builder, slop-index, technique-router, freshness-probe, inference-bench-gate, screenshot-gate); `tools.py list|search|show`.
- `index.py` — inverted index + fuzzy (difflib) lookup by phrase/domain/target; domain detection from template signals.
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
