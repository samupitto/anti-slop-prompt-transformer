---
name: anti-slop
description: Transform a vague or buzzword-heavy request into a scoped, verifiable anti-slop prompt (game, web, dashboard, local inference, universal) before building. Use when the user asks to de-slop, professionalize, or make a prompt precise, or gives a request full of adjectives like sleek/cozy/immersive/professional without concrete targets.
---

# Anti-Slop Prompt Transformer

Run the bundled compiler on the user's request, then follow the
compiled 6-part prompt it prints. If it prints a FAIL_CLOSED conflict
report (exit code 2), show the conflicts and suggested fixes to the
user and ask them to split or resolve them; do not build from a
contradictory request.

Pass the request as a single-quoted argument. Escape any single quote
inside the request as '\'' before substituting it, so the request can
never break out of the quoting:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/prompt_builder.py" '<request, single-quoted, embedded single quotes escaped as '\''>'
```

Optional: `--domain game|web|dashboard|local-inference|universal`
when the user named the domain, and `--json` for structured output.
