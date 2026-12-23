# Prompt crafting — Lauren Tan + top engineers, encoded conflict-free

Sources: Lauren Tan (@poteto) field manual https://poteto.fyi/en/ and
summaries https://www.antheia.win/en/posts/juejin-poteto-pstack-empirical-prompts/
https://bygger.ai/en/articles/dina-promptar-ska-kannas-lite-galna-sex-ai-vanor-fran-en-ingenjor-pa-spacex ;
vendor guidance synthesis https://ilkevich.ai/en/blog/how-to-write-prompts
https://count.co:443/ai/prompt-engineering-techniques
https://stevekinney.com/writing/prompt-engineering-frontier-llms
Reel niches: see TERMINOLOGY-ADDITIONS.json (reel URL per niche).

## Principles adopted (all of them, reconciled)

1. **Restate before acting** (Tan): noisy request -> structured problem
   statement first; misreading surfaces in seconds. Plugin form: domain
   detection + preserved_requirements + conflict report before compilation.
2. **Learn the vocabulary first** (Tan): "you can only ask for what you can
   imagine" — precision ceiling = professional vocabulary commanded.
   Plugin form: slop_bank replacements, max 5 loaded (progressive disclosure).
3. **Delusional target + firm boundary** (Tan): outrageous quantitative goal
   (100x faster, delete half, every bug -> property test, prove invariants
   or find counterexamples) + non-negotiable requirements + before/after
   evidence. Plugin form: ambitious measurable goal in §1/§6, scope in §3.
4. **Attack the premise / fix root causes** (Tan): question whether solving
   as stated gets the result. Plugin form: conflict_gate FAIL_CLOSED.
5. **Verification loop before scale** (Tan trust ladder): one agent + good
   verification tooling first; start with nothing, earn trust rung by rung.
   Plugin form: §6 gate is deterministic first, judge second.
6. **Rival judge** (Tan): different model family reviews, hostile, clean
   context; same-family review grades on a curve. Only for high-stakes.
7. **Context engineering** (Anthropic/Karpathy): smallest set of high-signal
   tokens; prompt is one slice of context. Plugin form: ~1.5KB output cap.
8. **Specific outcome contract** (OpenAI/Anthropic/Google agree): expected
   outcome, success criteria, allowed side effects, evidence rules, output
   shape; explain WHY each rule exists so model can generalize.
9. **Say what to do, paired with bans**: every negative constraint ships
   with its positive replacement (never ban-only).
10. **Delimiters**: one system per prompt (XML tags or markdown headings),
    instructions separated from material; long material first, question last;
    short task: instruction first.
11. **Few-shot**: 3-5 diverse examples only when format/style/edge cases
    matter; zero-shot when schema already pins output.
12. **Reasoning is a setting, not a phrase**: no "think step by step" in
    output contract; use effort setting, demand evidence not visible CoT.
13. **Stopping conditions + decision rights**: what model may decide alone,
    when to stop/ask, done means <checks>, decision log for long runs.

## Conflict-resolution table (no contradictions survive compilation)

| Apparent conflict | Resolution encoded |
|---|---|
| Delusional ambition vs scoped restraint | Ambition lives in goal metric + gate; restraint lives in technique scope. Never global effect. |
| Delete half vs preserved requirements | Deletion targets code/abstractions/slop only; preserved_requirements inviolable. |
| Negative constraints vs say-what-to-do | Ban + positive replacement always paired. |
| Few-shot vs token budget | Examples only for format/style; max 3 diverse; drop when schema suffices. |
| Start with nothing vs terminology bank | Bank is vocabulary on demand (max 5), not instructions dumped upfront. |
| Self-check vs rival judge | Deterministic gate first; rival-family judge only high-stakes, clean context. |
| XML vs markdown | One delimiter system per prompt, chosen by stack. |
| Instruction-first vs material-first | Short task instruction-first; long documents material-first, query last. |
| Role prompting vs specifics | Role = stack + boundaries + decision rights, never persona adjectives. |
| Property tests vs examples | Invariants/property tests for logic; examples for format/style. Both, different jobs. |

## Term admission rule (from reel niches)

A term enters the bank only as: term + exact target + mechanism + numeric
parameter/range + negative constraint + observable test. Adjective without
mechanism+parameter+test = slop, rejected.
