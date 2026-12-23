# Anti-Slop Prompt Transformer v0.0.2 — any domain, extensible, FAIL_CLOSED

Messy request in -> domain detected -> slop swapped for professional terms ->
every effect scoped to a named target with negative constraints -> 6-part prompt
with verification gate. Pure Python stdlib, PyPy-compatible, zero dependencies.

## Use
```sh
python3 prompt_builder.py "super modern cozy coffee shop website sleek glassmorphism"
python3 prompt_builder.py --domain dashboard "professional cluster dashboard real-time"
python3 prompt_builder.py --json "immersive pirate game chapter smart npc"
python3 -m unittest discover -s tests -v   # 42 tests incl. adversarial FAIL_CLOSED x2, user-request preservation, domain/negation/reachability, mutations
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
- `slop_bank.json` — 122 entries with IT/EN aliases (super moderna,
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
  weighted domain detection (artifact type > theme > weak/ambiguous
  signals, plurals + Italian variants, threshold so ambiguous signals
  alone stay universal), EN/IT negation detection.
- `prompt_builder.py` — preserves the user request as a delimited data
  block in section 1 (buzzwords scrubbed, names/stack/numbers/language/
  prohibitions kept; user stack/content/prohibitions binding, sections
  2-6 prevail on quality conflicts); max 5 scoped techniques, one per
  matched entry, replacement chosen by relevance to the request with
  first-term fallback; negated entries excluded incl. defaults;
  universal admits universal entries only. Output <=2.5 KB excluding
  the user request.
- `.claude-plugin/plugin.json` + `skills/anti-slop/SKILL.md` — Claude
  Code plugin packaging; the skill invokes the CLI via
  `${CLAUDE_PLUGIN_ROOT}` with the request as a safely single-quoted
  argument. `claude plugin validate .` passes (verified on Beelink;
  MIT licensed, icon optional).
- `generate_examples.py` — regenerates `examples/` from the inputs it
  contains; a test compares files against current output.
- `examples/` — transformed prompts: coffee website, pirate chapter, cluster dashboard, local inference (~1.5 KB each, local-model friendly).
- `tests/test_anti_slop.py` — the 3 required raw inputs + fuzzy + cross-domain bleed guard.

## 6-part schema (every output)
1. Role & Stack Constraint 2. Data/Typography/State Contract 3. Scoped Techniques
   (TERM -> target only -> description -> constraints) 4. Global Banned List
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
deterministic bit-for-bit (tested). Mutation-tested: emptying the
gate, removing the banned list or a11y, removing the domain filter,
or raising the 5-technique limit each break the suite (tested on
temp copies). Pure stdlib, PyPy-compatible (static check; no PyPy
binary in CI here).

## License
MIT — see [LICENSE](LICENSE).
