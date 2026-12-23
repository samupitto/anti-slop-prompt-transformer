---
name: anti-slop
description: This skill should be used when the user asks to "de-slop" something, "make this prompt precise", "professionalize this request", "rendi preciso questo prompt" or "togli lo slop"; asks whether a page or text looks like AI slop; or asks to build a website, dashboard, game, local-model setup, render, video edit or marketing text described mainly by adjectives (sleek, modern, cozy, immersive, premium, "super moderno", "bellissimo", "effetti wow") or with invented reviews, prices or metrics shown as real, even if they never say "slop". Asks for missing facts, writes and checks a build prompt (prompt.md), has a separate agent build from it if the user wants the thing itself, and checks finished output. Not for bug fixes, refactors, test fixtures, casual writing, or requests that already name exact targets.
---

# Anti-slop

Rewrite the request into a prompt file that a separate agent can build from without seeing this conversation. That file, `prompt.md`, is the product of this skill: write it every time, also when the user asks for the thing itself.

1. Extract the brief → 2. Validate it → 3. Choose the folder and ask → 4. Compile notes → 5. Write `prompt.md` and check it → 6. Build from it → 7. Check the output.

If the user hands over finished output to check, go straight to step 7.

On Windows, write `py -3 -X utf8` instead of `python3` in every command: there `python3` is often a Microsoft Store stub, and without `-X utf8` accented output can fail.

## 1. Extract the brief

Save this JSON as a temporary file with an absolute path (`BRIEF` below):

```json
{"request": "sito web cozy per Bar Lume, emoji ok, niente parallax, vetro ovunque",
 "artifact": {"value": "website", "quote": "sito web"},
 "subject": {"value": "Bar Lume", "quote": "Bar Lume"},
 "must": [],
 "allowed": [{"value": "emoji", "quote": "emoji ok"}],
 "forbidden": [{"value": "parallax", "quote": "niente parallax"}],
 "effects": [{"value": "vetro", "quote": "vetro ovunque", "scope": "sticky nav"}],
 "vague": [{"value": "cozy", "quote": "cozy"}],
 "missing": [{"value": "opening hours"}, {"value": "menu and prices"}]}
```

- `request`: the user's text, complete and unedited.
- `quote`: copied from the request exactly, whole words, on one line. `value`: the same thing in the request's own words.
- `artifact.value`: the kind of thing to deliver, in plain English, not its theme. A website for a game studio is a `website`.
- `subject`: who or what it is about. Omit it if the request does not say.
- `must`: every concrete demand, such as sections, stack, names, numbers, hardware, limits. Dropping one is the most costly mistake here, and no script notices it.
- `allowed`: what the user permits. `forbidden`: what they rule out ("not everywhere" is a limit: keep the word). `vague`: adjectives with no measurable meaning.
- `effects`: visual or motion effects, each with a `scope`, the one surface that suits it.
- `missing`: facts the work needs and the request lacks. No quote.

## 2. Validate

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/anti-slop/scripts/validate_brief.py" BRIEF
```

On FAIL, fix the entries it names and rerun, at most twice. Never edit `request` to make a quote match: it changes only when the user answers (step 3) or rewords it (step 4). If it still fails, tell the user what does not fit.

## 3. Choose the reference folder and ask

Read only `${CLAUDE_PLUGIN_ROOT}/skills/anti-slop/references/index.json`. Pick one folder by artifact, using `use_when` and `not_when`, and at most one of its variants. If two fit equally well, make that one of your questions. If none fits, use `_base`.

**Ask the user, then end your turn.** Do not compile, write `prompt.md` or build until they reply. A gap nobody asked about becomes a hole in the result.

- Add to `missing` each fact the result needs that the request and the project files do not give, using the folder's `ask` list. Cover every entry, unless the result is complete without it.
- One message, up to five questions, the ones that change the result most first. Group related facts ("Address, opening hours and phone number?"), be specific to this request, offer two or three options where the user may have no answer ready, and say what you will do if one stays unanswered.
- Add the answers word for word on new lines at the end of `request`. If an answer is only "yes" or "the second", write out the option it refers to. Move each answered item from `missing` to the list it fits (`must` for a fact to use), with a quote, and validate again.
- If a block the user asked for still has no facts, ask once more, in a last message of one or two questions: give the fact, use labelled sample content, or leave the block out for now.
- Skip the wait only if the user said not to ask, or nobody can reply (an automated run). "Build it" in the request is not that. Then hand the questions over with the result.

## 4. Compile the notes

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/anti-slop/scripts/compile.py" --brief BRIEF --folder <id> [--variant <id>]
```

- Exit 0 prints notes for you, the writer, with warnings on stderr. They are not a prompt: do not build from them or pass them on.
- Exit 2 with `FAIL_CLOSED`: the request seems to ask for invented or hidden data, or for something technically impossible. Stop and show the user the evidence and the suggested fix. Say so if you think the keyword match is wrong, but do not overrule it or write the prompt by hand. When they reword it, put their wording in `request` and restart at step 1.
- Stop in the same way, even on exit 0, if the request wants made-up facts shown as real.
- Exit 2 with `FAIL`: fix the brief or the id it names. "conflict gate unavailable" means a broken install: report it.

## 5. Write prompt.md

Before writing, think of three different ideas for this piece, each from a different side of the subject (its place, its tools or materials, its people, its history, a precise style or period). Discard the one anyone would expect. Of the others, keep the one that serves the request best and that a builder can carry out fully in code. Write only that one into the prompt.

For anything warm, handmade or domestic, skip the first look that comes to mind (ink and rust on ivory, a serif) unless the request points to print. Take background, light and materials from the real place and hour of use.

Then save `prompt.md` in the build directory, or where the user says, in the user's language, usually 300 to 550 words besides the request:

1. **What to make**, in one sentence, and the whole `request` field, added answers included, quoted word for word in one `>` block.
2. **Requirements**: everything under Must, User-approved, Forbidden and Effects, at the strength the user gave it. A permission stays a permission. Reuse the key words and digits of each brief entry: the check compares words, not meaning.
3. **The idea**: the chosen direction as facts a builder can act on, covering each Direction point in the notes, the one element people will remember and how it moves, and how the words sound. Say what the first screen holds, on desktop and on a phone: the thing itself and its main action, not an explanation of it. Say where to spend the effort and ask for finished work, not a prototype. Name something to avoid only together with what goes there instead.
4. **Assumptions**: what you decided for the user, marked as open to change. The idea belongs here in one line too, so the user can swap it (the one allowed repeat).
5. **Facts**: what is known and what is missing; never a guess stated as fact, also in captions and in the owner's story. Then tell the builder, in the prompt's language: never show a gap to the visitor, so no TODO, "to be completed", dashes, empty frames or notes about missing data. Leave the element out, so the design looks complete without it, and let it appear when its field in the data block at the top of the file is filled. Use sample content, labelled once, only where the user asked for the block and did not choose to leave it out.
6. **Finished when**: 5 to 8 lines written as `- [ ] ...`, each something the builder can see or do in the running result. One is always: no unfinished marker, empty frame or unlabelled sample content is visible. Put accessibility here in one line (contrast 4.5:1, keyboard, `prefers-reduced-motion`).
7. **How to work**: build it, open it, use it as the user would, and look at screenshots at desktop and phone size. Then list the three weakest things about it, as a demanding art director or player would, fix them, and look again. For a game, also play or simulate many rounds and adjust the balance. Report what was not tested.

Keep the units a contract names (tok/s, ms, W). Say each thing once. Leave out anything a good builder does unasked.

Check the file, fix what it names, and rerun until it passes. If the same error comes back three times, show it to the user.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/anti-slop/scripts/check_prompt.py" --brief BRIEF prompt.md
```

Show the user the compiler's warnings, the prompt, and the facts still missing as one-line questions. If they asked only for a prompt, stop here. Otherwise go straight to step 6.

## 6. Build from the file

Only after the check passes. Start a new agent with the Agent tool and give it just this: "Read <absolute path of prompt.md> in full and build what it describes in <build directory>. Do not use the anti-slop skill." Do not summarise the prompt.

If no agent can be started, reread `prompt.md` and build from it yourself, including its "How to work" part. In an existing project, its stack and conventions win over any default. When the build is done, go on to step 7 before calling it finished.

## 7. Check the output

First open the result and go through the requirements and the "Finished when" lines of `prompt.md` one by one, with evidence, and look at every screen for gaps: no script does this. If the user handed over finished output, there is no `prompt.md`: check it against their message and use `--identity`. Then scan:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/anti-slop/scripts/detect_slop.py" --brief BRIEF --fact <word> --fact <word> <files>
```

- `<files>`: what you built. Name `dist` or `build` directly, they are skipped inside a folder. Without a brief, use `--identity '<name>'` instead of `--brief`.
- `--fact`: at least two words only this subject would use, from the request or the answers; it needs a subject or `--identity`. If there are none, leave it out and say the logo-cover test was not run.
- Fix or justify every finding, warnings included. For a false positive, add an `anti-slop-ignore-next-line <rule>: <reason>` comment on the line above. Ask the user before suppressing `visible-todo`, `invented-data` or `silent-na`.
- Report everything under `Not profiled` as unchecked, not as passed.
