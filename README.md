# Anti-Slop

Version 0.3.3. A Claude Code plugin with one skill. It turns a vague request ("super modern cozy website, wow effects, some nice reviews") into a prompt file that a separate agent can build from, and checks the finished output for the usual AI tells.

What it guarantees, by script and not by good intentions:

- **Nothing invented.** Every requirement carries a literal quote from the request. A value that adds words, figures or a currency its quote does not have is rejected. Missing facts are asked for, not filled in, and never appear on the page as "TODO".
- **Nothing you asked for is banned.** Ask for emoji or a purple-pink gradient and it gets a usage rule instead of a ban.
- **Invented or hidden data stops the work** (`FAIL_CLOSED`, exit 2, no prompt). Aesthetic conflicts only warn. This check matches words, so an unusual phrasing can slip past it; the skill also tells Claude to stop in that case.
- **The prompt is written and checked before the build.** `check_prompt.py` rejects a prompt that drops most of a requirement, copies the compiled notes, has no checkable "finished when" list, or orders unfinished markers on the page. It compares words, not meaning: a requirement cut in half or turned into its opposite can pass, so read the prompt you are shown. It cannot force Claude to run it: the skill has no hooks.
- **At most five techniques,** each citing the words it answers, from a bank of 164 entries and 271 terms. A request that names nine effects still gets five; the others stay listed as requirements.

## What is measured, and what is not

- **Strong on objective checks.** Version 0.2.0 passed every check on a sealed set of requests, 48 runs out of 48. That set was used once, so 0.3.x has no sealed measurement. Version 0.3.0 passed 35 of 36 development runs.
- **Not shown to look better.** On 0.2.0, blind automatic judges did not prefer the skill's prompts over the model on its own. The owner's blind votes on finished products, all from versions before 0.3.0, were tied 2 to 2. There is no claim of higher quality.
- **It costs more.** In three trial builds with the skill, the average was 883 s against 158 s and about 2.8 times the price.
- **0.3.1, 0.3.2 and 0.3.3 change the technique bank, routing for 3D scenes, technique matching and packaging.** They pass the test suite; the model evaluations were not run again. The numbers inside the techniques are starting values, not measurements.

Method, tables and mistakes, in Italian: [REPORT.md](REPORT.md).

## Install

From GitHub, in a terminal:

```sh
claude plugin marketplace add samupitto/anti-slop-prompt-transformer --scope user
claude plugin install anti-slop@anti-slop-local --scope user
```

Then open a new Claude Code session. To update later:

```sh
claude plugin marketplace update anti-slop-local
claude plugin update anti-slop@anti-slop-local
```

To try it for one session without installing, clone the repository and run `claude --plugin-dir /path/to/anti-slop-prompt-transformer`.

You need Python 3. On Windows the skill uses `py -3 -X utf8`. Version 0.3.x has only been run on Linux.

## Use

```text
/anti-slop:anti-slop a cozy website for the Velvet Roast coffee shop
```

Or describe what you want, or ask to "de-slop this request": Claude can start the skill on its own. It asks up to five questions first. The steps are in [SKILL.md](skills/anti-slop/SKILL.md).

The scripts also run on their own (Python 3 standard library, no network):

```sh
S=skills/anti-slop/scripts
python3 $S/validate_brief.py examples/terra-smalto-brief.json
python3 $S/route.py --artifact 'sito web'
python3 $S/compile.py --brief examples/terra-smalto-brief.json --folder web
python3 $S/check_prompt.py --brief examples/terra-smalto-brief.json prompt.md
python3 $S/detect_slop.py --brief examples/terra-smalto-brief.json --fact ceramiche --fact tornio dist/
```

Without a model to extract the brief, the keyword fallback compiles directly. It is less precise: it guesses the artifact and cannot list missing facts.

```sh
python3 prompt_builder.py -- 'super modern cozy coffee shop website'
```

Keep the request in single quotes, and write an apostrophe inside it as `'\''`, so the shell runs none of it.

| Exit | validate / route / compile / check_prompt / fallback | detect_slop |
|---|---|---|
| 0 | valid, compiled (maybe with warnings), or prompt accepted | clean, or below the threshold |
| 1 | | usage error |
| 2 | rejected or blocked, no prompt | findings at or above the threshold |

## Layout

```
.claude-plugin/     plugin.json, marketplace.json
skills/anti-slop/
  SKILL.md
  scripts/      validate_brief, route, compile, check_prompt, detect_slop, common
  references/   index.json, then one folder per kind of artifact:
                _base web dashboard game local-inference text rendering editor
                each with manifest.json contract.md gate.md techniques.json
conflict_gate.py    blocks invented data and technical impossibilities
prompt_builder.py   keyword fallback (index.py, bank_loader.py)
tools.py            search the bank and the tool catalogue
tests/  examples/
```

`references/` is the only copy of the bank. Real-time 3D scenes (Three.js, WebGL) use `rendering`: procedural trees and buildings, blossoms, petals, water, caustics, koi, lanterns, light shafts, ambient occlusion, beveled edges, a glass dome, emissive windows, snow, depth of field, bloom and the final image finish. A website with a 3D section stays in `web`, which does not have those entries. AI agent backends use `_base`, whose entries reach every folder: agent loop outside the sandbox, credential proxy, disposable sandbox, session log, execution cost, blast radius, and rules for the harness: servers that outlive a command, failures that stop the run, exact tool lists, facts from the task first, labelled images, process-group timeouts, edits that return a diff, argument aliases, a compact system prompt. To add a domain, add a folder with those four files and an entry in `index.json`; no code changes.

## Detector in CI

`.github/workflows/anti-slop-detector.yml` runs the tests and the detector on every push. Thresholds and rule levels are in `anti-slop-detector.json`. Suppress one line with an `anti-slop-ignore-next-line <rule>` comment. Checks it cannot do from source text (rendered contrast, frame rate, accessibility tree) are listed as `not_profiled`, never as passed.

## Tests

```sh
python3 -m unittest discover -s tests
```

The suite includes the 12 development requests, cases the detector must leave alone, and mutations of the source that must each break a test. PyPy is not tested.

MIT, see [LICENSE](LICENSE).
