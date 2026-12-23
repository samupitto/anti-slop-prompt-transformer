"""Tools-bank CLI: list/search tools and slop entries. Pure Python, PyPy-compatible.

  python3 tools.py list [--domain dashboard]
  python3 tools.py search "sleek" --domain web
  python3 tools.py show prompt-builder
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from index import SlopIndex  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def load_tools():
    with open(os.path.join(HERE, "tools_bank.json"), encoding="utf-8") as fh:
        return json.load(fh)["tools"]


def search_tools(query, domain=None):
    low = query.lower()
    hits = []
    for tool in load_tools():
        if domain and tool["domain"] not in (domain, "universal"):
            continue
        hay = " ".join([tool["name"], tool["purpose"], tool["domain"]]).lower()
        if low in hay or any(w in hay for w in low.split()):
            hits.append(tool)
    return hits


def main(argv=None):
    parser = argparse.ArgumentParser(description="Anti-Slop tools bank")
    sub = parser.add_subparsers(dest="cmd")
    p_list = sub.add_parser("list"); p_list.add_argument("--domain")
    p_search = sub.add_parser("search"); p_search.add_argument("query")
    p_search.add_argument("--domain"); p_search.add_argument("--target")
    p_show = sub.add_parser("show"); p_show.add_argument("name")
    args = parser.parse_args(argv)
    if args.cmd == "list":
        for tool in load_tools():
            if not args.domain or tool["domain"] in (args.domain, "universal"):
                print("%s [%s] %s" % (tool["name"], tool["domain"], tool["purpose"]))
    elif args.cmd == "search":
        index = SlopIndex.from_file()
        for entry in index.search(args.query, domain=args.domain, target=args.target):
            terms = ", ".join(r["term"] for r in entry["replacements"])
            print("%s [%s/%s] -> %s" % (entry["phrase"], entry["domain"], entry["category"], terms))
        for tool in search_tools(args.query, domain=args.domain):
            print("tool: %s [%s] %s" % (tool["name"], tool["domain"], tool["cli"]))
    elif args.cmd == "show":
        for tool in load_tools():
            if tool["name"] == args.name:
                print(json.dumps(tool, indent=2)); return 0
        print("unknown tool: " + args.name); return 1
    else:
        parser.print_help(); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
