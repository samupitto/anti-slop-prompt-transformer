# Anti-Slop: plugin description

Turns a vague build request into a prompt file a separate agent can build from, then checks the finished output.

1. Claude extracts a brief from the request; every entry quotes it literally.
2. `validate_brief.py` rejects anything the request does not say.
3. Claude picks one references folder by artifact, not theme (`route.py` accepts only ids in the index), and asks up to five questions about what is missing, once more if a block the user asked for still has no facts. The answers join the request.
4. `compile.py` writes notes for the prompt: requirements, approved and forbidden items, scoped effects, missing facts, up to five techniques, verification gate. Requests for invented or hidden data are blocked when the wording is recognised.
5. Claude writes `prompt.md` from the notes: one concrete idea, the facts, a "finished when" list. `check_prompt.py` accepts or rejects it.
6. If the user wants the thing itself, a new agent builds it from that file alone.
7. `detect_slop.py` scans what was built.

One skill, no hooks, agents or MCP servers. Python 3 standard library, no network, no API keys. Usage and layout: [README.md](README.md).
