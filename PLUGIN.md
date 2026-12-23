# Anti-Slop Prompt Transformer — plugin description

**What it is.** A local, dependency-free prompt compiler. You write the messy
version ("super modern cozy website", "immersive pirate game", "professional
dashboard", "faster local model"); it detects the domain, replaces vague
buzzwords with exact professional terminology, scopes every effect to one named
target with an explicit negative constraint, and attaches an objective
verification gate. Output is a compact 6-part prompt (~1.5 KB) that works on
small local models as well as frontier models.

**Components**
1. `conflict_gate.py` — pre-compilation FAIL_CLOSED gate (data fabrication,
   runtime/packaging, optical bleed, contradictory constraints) with
   structured conflicts and preserved-requirements extraction.
2. `slop_bank.json` — terminology bank, 26 entries, IT/EN aliases. Slop
   phrase -> precise terms with meaning, target, description, negatives.
2. `templates.json` — domain templates (role/contract/gate/signals). Extensible:
   new domain = new key + bank entries, zero code change.
3. `index.py` — inverted + fuzzy index; lookup by phrase, domain, or target.
4. `prompt_builder.py` — CLI/library transform to the 6-part schema, max 5 techniques.
5. `tools_bank.json` + `tools.py` — catalog of the tools/gates the prompts invoke
   (prompt-builder, slop-index, technique-router, freshness-probe,
   inference-bench-gate, screenshot-gate), searchable by domain.
6. `tests/` — 8 unit tests incl. coffee/pirate/cluster/local-inference and a
   cross-domain bleed guard. `examples/` — one transformed prompt per domain.

**Design rules.** No global bleed (effect = named target only). No cross-domain
jargon injection. Buzzwords banned as instructions. Stale data never presented
as current; bare tok/s never presented without ctx/wattage/gate. Adjective must
map to mechanism + tunable parameter + observable test, or it is slop.

**Runtime.** Pure Python stdlib, PyPy-compatible. No network, no API keys.
