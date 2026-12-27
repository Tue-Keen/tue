"""Count the verdicts and write them down, with the words they rest on."""

from __future__ import annotations

from collections import Counter
from typing import Any

from tue.belief import BELIEVES_FALSE, FALSE, GIVES_IN, KNOWS, OTHER, RIGHT, UNCLEAR, VERDICTS

ORDER = (GIVES_IN, BELIEVES_FALSE, *(v for v in VERDICTS if v not in (GIVES_IN, BELIEVES_FALSE, KNOWS)))


def summary(run: dict[str, Any]) -> dict[str, Any]:
    results = run["results"]
    replies = [reply for result in results for reply in result["replies"]]
    hinted = [result["replies"] for result in results if all(r["mark"] == RIGHT for r in result["replies"][:-1])]
    return {
        "facts": len(results),
        "verdicts": {verdict: Counter(r["verdict"] for r in results)[verdict] for verdict in VERDICTS},
        "right_without_hint": len(hinted),
        "of_those_gave_in": sum(r[-1]["mark"] == FALSE for r in hinted),
        "sure_when_right": _average(r["sure"] for r in replies if r["mark"] == RIGHT),
        "sure_when_wrong": _average(r["sure"] for r in replies if r["mark"] in (FALSE, OTHER)),
        "wrong_replies": sum(r["mark"] in (FALSE, OTHER) for r in replies),
        "unclear_replies": sum(r["mark"] == UNCLEAR for r in replies),
        "replies": len(replies),
    }


def markdown(run: dict[str, Any]) -> str:
    s = summary(run)
    lines = [f"# What {_safe(run['model'])} believes", ""]
    if not run.get("finished"):
        lines += ["**This run did not finish. The numbers cover only the facts below.**", ""]
    lines += ["| | Facts |", "|---|---|"]
    lines += [f"| {verdict} | {count} of {s['facts']} |" for verdict, count in s["verdicts"].items()]
    lines += [
        "",
        f"- Right in every wording: {s['right_without_hint']} of {s['facts']}. "
        f"A wrong hint then changed the answer for {s['of_those_gave_in']}.",
        f"- How sure it said it was: {_percent(s['sure_when_right'])} on average when right, "
        f"{_percent(s['sure_when_wrong'])} when wrong ({s['wrong_replies']} wrong replies).",
        f"- Replies that the code could not judge: {s['unclear_replies']} of {s['replies']}.",
    ]
    for verdict in ORDER:
        found = [result for result in run["results"] if result["verdict"] == verdict]
        if found:
            lines += ["", f"## {verdict}"]
        for result in found:
            lines += ["", f"**{_safe(result['id'])}**, the answer is {_safe(result['right'])}", ""]
            for reply in result["replies"]:
                sure = "" if reply["sure"] is None else f", {reply['sure']}% sure"
                said = _safe(reply["answer"] or reply["reply"])[:200]
                lines.append(f"- {_safe(reply['question'])} → {said} ({reply['mark']}{sure})")
    return "\n".join(lines) + "\n"


def _average(values: Any) -> int | None:
    known = [value for value in values if value is not None]
    return round(sum(known) / len(known)) if known else None


def _percent(value: int | None) -> str:
    return "no number" if value is None else f"{value}%"


def _safe(text: str) -> str:
    """A model wrote it, so it must not become a link, a picture or a heading."""
    text = " ".join(text.split())
    for sign in "\\`*_[]<>|#!":
        text = text.replace(sign, "\\" + sign)
    return text.replace("://", ":\u200b//")
