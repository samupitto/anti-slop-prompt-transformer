"""Regenerate examples/*.md from the inputs below. Pure Python stdlib.

  python3 generate_examples.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for filename, raw in sorted(EXAMPLES.items()):
        path = os.path.join(here, "examples", filename)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(transform(raw)["prompt"] + "\n")
        print("wrote examples/" + filename)
    return 0


if __name__ == "__main__":
    sys.exit(main())
