---
name: anti-slop
description: Transform a vague or buzzword-heavy request into a scoped, verifiable anti-slop prompt (game, web, dashboard, local inference, rendering, universal) before building. Use when the user asks to de-slop, professionalize, or make a prompt precise, or gives a request full of adjectives like sleek/cozy/immersive/professional without concrete targets.
---

# Anti-Slop Prompt Transformer

Run the bundled compiler on the user's request, then follow the
compiled 6-part prompt it prints. Exit code 0 with warnings on
stderr (PASS_WITH_WARNINGS, aesthetic conflicts already scoped to a
suitable surface): proceed, and communicate the warnings to the
user. If it prints a FAIL_CLOSED conflict report (exit code 2,
invented/hidden data or technical impossibility), stop: show the
conflicts and suggested fixes and ask the user to split or resolve
them; do not build from a contradictory request.

Pass the request as a single-quoted argument. Escape any single quote
inside the request as '\'' before substituting it, so the request can
never break out of the quoting. Run it as one single command with nothing
appended (an extra `echo $?` can be denied by the user's permission rules);
the tool already reports a non-zero exit code.

macOS / Linux:

```sh
python3 -X utf8 "${CLAUDE_PLUGIN_ROOT}/prompt_builder.py" '<request, single-quoted, embedded single quotes escaped as '\''>'
```

Windows, with the Bash tool (Git Bash):

```sh
py -3 -X utf8 "${CLAUDE_PLUGIN_ROOT}/prompt_builder.py" '<request, single-quoted, embedded single quotes escaped as '\''>'
```

Windows, only if there is no Bash tool (PowerShell quoting differs:
double each single quote as `''` and write each double quote as `\"`):

```powershell
py -3 -X utf8 "${CLAUDE_PLUGIN_ROOT}/prompt_builder.py" '<request, single-quoted, escaped as above>'
```

On Windows do not use `python3`: it is often a Microsoft Store stub or
a pyenv `.bat` shim, and a `.bat` shim lets cmd.exe interpret `&`, `|`,
`<`, `>` and `"` in the request. If `py` is missing, use `python` only
when `command -v python` points to a real `python.exe`, not to a
`shims` folder. Keep `-X utf8`: without it, piped output on Windows
fails on characters outside cp1252.

Optional: `--domain game|web|dashboard|local-inference|rendering|universal`
when the user named the domain, and `--json` for structured output.
Put options before the request.
