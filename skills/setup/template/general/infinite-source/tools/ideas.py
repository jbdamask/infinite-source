#!/usr/bin/env python3
"""The owner's ratings of the team's ideas, and the taste they add up to.

  python3 infinite-source/tools/ideas.py taste                     what the owner loved and disliked, in their words;
                                                                   scouts and the strategist read it before each round
  python3 infinite-source/tools/ideas.py rate <id> <1-5> [accept|reject] "<why>"
                                                                   record a rating the owner gave anywhere
  python3 infinite-source/tools/ideas.py sync                      copy `Rating:` comments from proposal issues onto
                                                                   their idea beads (the issue body names `Idea: <id>`)

Every idea is a closed bead labelled `idea` (infinite-source/STRATEGIST.md "The idea ledger"). A rating is a note on
it: `OWNER RATING: <n>/5 [accept|reject]: <why>`. On a proposal issue the owner comments
`Rating: 4/5 accept: <why>`; sync records each such comment once, keyed by its URL. Nothing here calls a model:
the team gets better at ideas because the scouts and the strategist read the owner's own words every week.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project  # noqa: E402

NOTE = re.compile(r"^OWNER RATING:\s*([1-5])/5\s*(accept|reject)?\s*:?\s*(.*)$", re.I | re.M)
COMMENT = re.compile(r"^\s*rating:\s*([1-5])\s*(?:/\s*5)?\s*(accept|reject)?\s*[:\-–—]?\s*(.*)", re.I | re.S)
IDEA_REF = re.compile(r"^\s*Idea:\s*`?([A-Za-z0-9][\w.-]*)`?\s*$", re.M)
LIMIT = 12


def bd(args: list[str]):
    r = subprocess.run(["bd", *args], cwd=project.ROOT, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit(f"ideas: bd {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:200]}")
    return r.stdout


def note_line(stars: int, verdict: str | None, why: str, source: str = "") -> str:
    why = " ".join(why.split())
    return f"OWNER RATING: {stars}/5{' ' + verdict if verdict else ''}: {why}{f' [{source}]' if source else ''}"


def ratings(bead: dict) -> list[dict]:
    return [{"stars": int(m.group(1)), "verdict": (m.group(2) or "").lower(), "why": m.group(3).strip()}
            for m in NOTE.finditer(str(bead.get("notes") or ""))]


def scout(bead: dict) -> str:
    return next((l[6:] for l in bead.get("labels") or [] if str(l).startswith("scout:")), "unknown")


def taste(beads: list[dict], owner: str = "the owner") -> str:
    rated = []
    for b in beads:
        rs = ratings(b)
        if rs:
            rated.append({**rs[-1], "id": b.get("id"), "title": b.get("title", ""), "scout": scout(b),
                          "when": str(b.get("updated_at") or b.get("created_at") or "")})
    lines = [f"# {owner}'s taste in ideas", f"{len(rated)} of {len(beads)} ideas rated. The latest rating of each counts."]
    if not rated:
        return "\n".join(lines + ["", "No ratings yet. Use your judgment, and the vision."]) + "\n"
    rated.sort(key=lambda r: r["when"], reverse=True)

    def row(r):
        verdict = f" {r['verdict']}" if r["verdict"] else ""
        return f"- {'★' * r['stars']}{'☆' * (5 - r['stars'])}{verdict} | {r['title']} ({r['scout']}, {r['id']}): \"{r['why']}\""
    groups = [("Loved (4-5 stars): lean toward what these share", [r for r in rated if r["stars"] >= 4]),
              ("Disliked (1-2 stars): bring nothing like these, nor anything in their direction", [r for r in rated if r["stars"] <= 2]),
              ("Lukewarm (3 stars)", [r for r in rated if r["stars"] == 3])]
    for head, rows in groups:
        if rows:
            lines += ["", f"## {head}"] + [row(r) for r in rows[:LIMIT]]
    lines += ["", "## By scout"]
    for name in sorted({r["scout"] for r in rated}):
        stars = [r["stars"] for r in rated if r["scout"] == name]
        lines.append(f"- {name}: {sum(stars) / len(stars):.1f} stars on average, {len(stars)} rated")
    return "\n".join(lines) + "\n"


def from_comments(issues: list[dict], beads: dict[str, dict]) -> list[tuple[str, str]]:
    """(bead id, note) for each `Rating:` comment on a proposal issue that its idea bead does not yet hold."""
    out = []
    for issue in issues:
        ref = IDEA_REF.search(issue.get("body") or "")
        bead = beads.get(ref.group(1)) if ref else None
        if not bead:
            continue
        held = str(bead.get("notes") or "")
        for c in issue.get("comments") or []:
            m = COMMENT.match(c.get("body") or "")
            url = c.get("url") or f"#{issue['number']}"
            if m and url not in held:
                out.append((bead["id"], note_line(int(m.group(1)), (m.group(2) or "").lower() or None,
                                                  m.group(3), url)))
    return out


def idea_beads() -> list[dict]:
    return json.loads(bd(["list", "-l", "idea", "--all", "--json", "--limit", "0"]) or "[]")


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "taste"
    if cmd == "taste":
        print(taste(idea_beads(), project.config().get("owner") or "the owner"), end="")
        return 0
    if cmd == "rate":
        args = argv[1:]
        if len(args) < 3 or not args[1].isdigit() or not 1 <= int(args[1]) <= 5:
            print('usage: ideas.py rate <id> <1-5> [accept|reject] "<why>"')
            return 2
        verdict = args[2].lower() if args[2].lower() in ("accept", "reject") else None
        why = " ".join(args[3:] if verdict else args[2:])
        if not why.strip():
            print("ideas: say why; the reason is what the scouts learn from")
            return 2
        bead = json.loads(bd(["show", args[0], "--json"]) or "[]")
        bead = bead[0] if isinstance(bead, list) and bead else bead
        if "idea" not in (bead or {}).get("labels", []):
            print(f"ideas: {args[0]} is not an idea bead (label idea)")
            return 2
        line = note_line(int(args[1]), verdict, why)
        bd(["note", args[0], line])
        print(f"ideas: {args[0]} {line}")
        return 0
    if cmd == "sync":
        r = subprocess.run(["gh", "issue", "list", "--label", "proposal", "--state", "all", "--limit", "200",
                            "--json", "number,body,comments"], cwd=project.ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            print("ideas: gh issue list failed: " + r.stderr.strip()[:200])
            return 2
        beads = {b["id"]: b for b in idea_beads()}
        todo = from_comments(json.loads(r.stdout or "[]"), beads)
        for bid, line in todo:
            bd(["note", bid, line])
            print(f"ideas: {bid} {line}")
        if not todo:
            print("ideas: no new ratings on proposal issues")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
