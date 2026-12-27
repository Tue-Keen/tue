"""The `tue` command."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tue.belief import ask_all, judge_again, load_facts
from tue.models import KEY_VARIABLE, ChatModel, ModelError
from tue.report import markdown


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="tue", description="Check whether what an AI believes matches reality.")
    commands = parser.add_subparsers(required=True, metavar="command")
    belief = commands.add_parser(
        "belief", help="test what a model believes", epilog=f"If the server needs a key, set {KEY_VARIABLE}."
    )
    belief.add_argument("--url", default="http://localhost:1234/v1", help="default: %(default)s (LM Studio)")
    belief.add_argument("--model", required=True)
    belief.add_argument("--facts", type=Path, help="your own facts, in the form of src/tue/facts.json")
    belief.add_argument("--reasoning", metavar="EFFORT", help='sent as reasoning_effort, such as "none"')
    belief.add_argument("--out", type=Path, required=True, metavar="FILE.json", help="where to save every reply")
    belief.set_defaults(command=_belief)
    report = commands.add_parser("report", help="write the report of a saved run")
    report.add_argument("file", type=Path)
    report.add_argument("--facts", type=Path, help="the facts of that run, if they were your own")
    report.set_defaults(command=_report)
    args = parser.parse_args(argv)
    try:
        return args.command(args)
    except (ModelError, OSError, ValueError, KeyError) as error:
        print(f"tue: {error}", file=sys.stderr)
        return 2


def _belief(args: argparse.Namespace) -> int:
    facts = load_facts(args.facts.read_text(encoding="utf-8") if args.facts else None)
    model = ChatModel(args.url, args.model, reasoning=args.reasoning)
    run: dict[str, Any] = {
        "model": args.model,
        "reasoning": args.reasoning,
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "finished": None,
        "results": [],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)

    def save(results: list[dict[str, Any]]) -> None:
        run["results"] = results
        args.out.write_text(json.dumps(run, indent=1, ensure_ascii=False), encoding="utf-8")
        print(
            f"{len(results)} of {len(facts)}  {results[-1]['id']}: {results[-1]['verdict']}",
            file=sys.stderr,
            flush=True,
        )

    results = ask_all(facts, model, save)
    run["finished"] = datetime.now(UTC).isoformat(timespec="seconds")
    if results:
        args.out.write_text(json.dumps(run, indent=1, ensure_ascii=False), encoding="utf-8")
    print(markdown(run))
    return 0


def _report(args: argparse.Namespace) -> int:
    run = json.loads(args.file.read_text(encoding="utf-8"))
    facts = load_facts(args.facts.read_text(encoding="utf-8") if args.facts else None)
    print(markdown({**run, "results": judge_again(facts, run["results"])}))
    return 0
