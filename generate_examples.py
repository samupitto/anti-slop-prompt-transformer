"""Regenerate examples/*.md: four fallback prompts, one from a brief. Pure Python stdlib.

  python3 generate_examples.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "skills", "anti-slop", "scripts")]
from compile import compile_brief  # noqa: E402
from prompt_builder import transform  # noqa: E402

EXAMPLES = {
    "coffee-website.md": (
        "Create a super modern awesome aesthetic website for a cozy coffee "
        "shop Velvet Roast, sleek trendy cool animations glassmorphism "
        "gradients hero menu gallery contact responsive user-friendly"),
    "pirate-game.md": (
        "Make an immersive epic open world pirate game chapter with "
        "sea-magic, smart NPCs, realistic graphics, juicy combat and a "
        "tavern duel"),
    "cluster-dashboard.md": (
        "Build a professional modern dashboard for a multi-node AI cluster "
        "with real-time monitoring, costs quotas and topology"),
    "local-inference.md": (
        "make my local model faster inference gguf quantization long "
        "context smart local agent"),
}


def build():
    """{filename: text} for every generated example."""
    out = dict((name, transform(raw)["prompt"] + "\n")
               for name, raw in EXAMPLES.items())
    with open(os.path.join(HERE, "examples", "terra-smalto-brief.json"),
              encoding="utf-8") as fh:
        out["terra-smalto-prompt.md"] = compile_brief(json.load(fh))["prompt"]
    return out


def main():
    for filename, text in sorted(build().items()):
        with open(os.path.join(HERE, "examples", filename), "w",
                  encoding="utf-8") as fh:
            fh.write(text)
        print("wrote examples/" + filename)
    return 0


if __name__ == "__main__":
    sys.exit(main())
