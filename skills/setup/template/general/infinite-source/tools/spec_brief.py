#!/usr/bin/env python3
"""Check that a spec is ready for the owner's approval (infinite-source/BUILD.md step 2): a brief that can be read
in a minute, and every red-team finding answered.

  python3 infinite-source/tools/spec_brief.py <issue number>     check that GitHub issue: its brief and its comments
  python3 infinite-source/tools/spec_brief.py --file <path>      check a draft before posting it
  python3 infinite-source/tools/spec_brief.py --how              print the fixed line that says how to answer

It passes when it has the five parts in order, each starting in bold (**You asked for**, **You will get**,
**You will not get**, **Cost**, **Decide**), is at most 200 words, asks at most three questions under Decide,
each with a line starting "Recommended:", gives no time estimate under Cost, carries the fixed answer line, and
links one file under infinite-source/specs/ that exists. Exit 1 with the reasons otherwise.

On an issue it also reads the comments. The red team's latest verdict (a comment whose first line is `HOLDS` or
`DOES NOT HOLD`, then numbered findings) must be HOLDS, or be followed by a comment whose first line is
`ANSWER TO RED TEAM` with one line per finding: `<n>. fixed: <where in the spec>` or `<n>. not fixed: <why>`.
Why: the owner reads the thread in order, and a revised spec under an unanswered DOES NOT HOLD reads as one
the team itself thinks is wrong. infinite-source/hooks/approval_gate.py refuses the `pending_approval` label until this passes.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARTS = ["You asked for", "You will get", "You will not get", "Cost", "Decide"]
MAX_WORDS = 200
MAX_QUESTIONS = 3
HOW = ("**To answer:** add the label `approved_spec` to accept every recommendation. To answer a question "
       "differently, first comment with its number and your answer (for example \"1: no\"), then add the label.")
VERDICT = re.compile(r"^\W*(DOES NOT HOLD|HOLDS)\b")
ANSWER = re.compile(r"^\W*ANSWER TO RED TEAM\b", re.I)
FINDING = re.compile(r"^\s*(\d+)[.)]\s+\S", re.M)
REPLY = re.compile(r"^\s*(\d+)[.):]\s*(not fixed|fixed)\b", re.I | re.M)
LINK = re.compile(r"\((?:https?://[^)\s]*/)?(infinite-source/specs/[\w./-]+\.md)\)")


def problems(text: str, root: Path = ROOT) -> list[str]:
    out = []
    pos = [text.find(f"**{p}") for p in PARTS]
    for p, at in zip(PARTS, pos):
        if at < 0:
            out.append(f'missing part "**{p}**"')
    if all(a >= 0 for a in pos) and pos != sorted(pos):
        out.append("the five parts are out of order: " + ", ".join(PARTS))
    prose = LINK.sub("", re.sub(r"https?://\S+", "", text.replace(HOW, "")))
    words = len(re.findall(r"[\w'’$%.,-]*\w[\w'’$%.,-]*", prose))
    if words > MAX_WORDS:
        out.append(f"{words} words; the limit is {MAX_WORDS}. Move detail to the spec file")
    if pos[-1] >= 0:
        decide = text[pos[-1]:]
        questions = [l for l in decide.splitlines() if re.match(r"^\s*(\d+\.|-)\s+\S", l) and "?" in l]
        if len(questions) > MAX_QUESTIONS:
            out.append(f"{len(questions)} questions under Decide; the limit is {MAX_QUESTIONS}")
        if len(re.findall(r"Recommended:", decide)) < len(questions):
            out.append('every question under Decide needs a line starting "Recommended:"')
    if pos[3] >= 0 and pos[4] > pos[3]:
        m = re.search(r"\b(minute|hour|day|week|month)s?\b", text[pos[3]:pos[4]], re.I)
        if m:
            out.append(f'the Cost part gives a time estimate ("{m.group(0)}"); give tasks and money only')
    if HOW not in text:
        out.append("the line that says how to answer is missing or changed; print it with --how")
    links = LINK.findall(text)
    if not links:
        out.append("no link to the spec file under infinite-source/specs/")
    elif not (root / links[0]).is_file():
        out.append(f"{links[0]} does not exist")
    return out


def first_line(body: str) -> str:
    return next((l for l in (body or "").splitlines() if l.strip()), "")


def red_team_problems(comments: list[dict]) -> list[str]:
    """What stops the spec going to the owner, from the issue's comments in order."""
    bodies = [str(c.get("body") or "") for c in comments]
    verdicts = [i for i, b in enumerate(bodies) if VERDICT.match(first_line(b))]
    if not verdicts:
        return ["no red-team verdict on the issue yet (infinite-source/RED-TEAM.md)"]
    last = verdicts[-1]
    if VERDICT.match(first_line(bodies[last])).group(1) == "HOLDS":
        return []
    findings = sorted({int(n) for n in FINDING.findall(bodies[last])}) or [1]
    answers = [b for b in bodies[last + 1:] if ANSWER.match(first_line(b))]
    if not answers:
        return [f"the red team's latest verdict is DOES NOT HOLD and no later comment answers it; post one starting "
                f"`ANSWER TO RED TEAM`, one line per finding: `<n>. fixed: <where in the spec>` or `<n>. not fixed: <why>`"]
    replied = {int(n) for n, _ in REPLY.findall(answers[-1])}
    missing = [n for n in findings if n not in replied]
    if missing:
        return ["the answer to the red team leaves finding " + ", ".join(map(str, missing)) + " unanswered; give each "
                "`<n>. fixed: <where in the spec>` or `<n>. not fixed: <why>`"]
    return []


def main() -> int:
    args = sys.argv[1:]
    if args == ["--how"]:
        print(HOW)
        return 0
    if len(args) == 2 and args[0] == "--file":
        text = Path(args[1]).read_text(encoding="utf-8")
    elif len(args) == 1 and args[0].isdigit():
        r = subprocess.run(["gh", "issue", "view", args[0], "--json", "body,comments"], cwd=ROOT, capture_output=True,
                           text=True)
        if r.returncode != 0:
            print(r.stderr.strip())
            return 2
        issue = json.loads(r.stdout)
        text, comments = issue["body"], issue.get("comments") or []
    else:
        print(__doc__)
        return 2
    bad = problems(text) + (red_team_problems(comments) if args[0] != "--file" else [])
    for b in bad:
        print("FAIL:", b)
    if not bad:
        print("brief ok" if args[0] == "--file" else "ready for approval: brief ok, red team answered")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
