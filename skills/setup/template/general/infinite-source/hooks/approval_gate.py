#!/usr/bin/env python3
"""PreToolUse hook on Bash: a spec goes to the owner for approval only when it is ready.

Why: the owner reads an issue's thread in order. A spec sent for approval under the red team's unanswered
DOES NOT HOLD reads as one the team itself thinks is wrong, and a brief that fails its check wastes the owner's
minute. The rule lived in a sentence of infinite-source/BUILD.md; this makes it hold.

What it refuses, in any session: `gh issue edit <n> --add-label ...pending_approval...` while
`python3 infinite-source/tools/spec_brief.py <n>` fails (the brief, and an `ANSWER TO RED TEAM` comment
answering each finding of a DOES NOT HOLD). If the check cannot reach GitHub, the edit passes.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from no_push_main import segments  # noqa: E402

LABEL = "pending_approval"


def issues_sent_for_approval(cmd: str) -> list[str]:
    try:
        segs = segments(cmd)
    except ValueError:
        return []
    out = []
    for seg in segs:
        words = [w for w in seg if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", w)]
        if len(words) < 4 or Path(words[0]).name != "gh" or words[1:3] != ["issue", "edit"]:
            continue
        labels = []
        for i, w in enumerate(words):
            if w in ("--add-label", "-l") and i + 1 < len(words):
                labels += words[i + 1].split(",")
            elif w.startswith("--add-label="):
                labels += w.split("=", 1)[1].split(",")
        number = words[3].lstrip("#").rstrip("/").rsplit("/", 1)[-1]  # a number, or an issue URL's last part
        if number.isdigit() and LABEL in [l.strip() for l in labels]:
            out.append(number)
    return out


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get("tool_name") != "Bash":
        return 0
    numbers = issues_sent_for_approval(str((data.get("tool_input") or {}).get("command") or ""))
    reasons = []
    for n in numbers:
        r = subprocess.run([sys.executable, str(HERE.parent / "tools" / "spec_brief.py"), n], capture_output=True,
                           text=True, timeout=60)
        if r.returncode == 1:
            reasons += [f"#{n}: {l[6:]}" for l in r.stdout.splitlines() if l.startswith("FAIL: ")]
    if reasons:
        print(deny(reasons))
    return 0


def deny(reasons: list[str]) -> str:
    why = ("Refused: the spec is not ready for the owner's approval, so `pending_approval` was not added.\n"
           + "\n".join("- " + r for r in reasons)
           + "\nFix these (infinite-source/BUILD.md step 2), check with `python3 infinite-source/tools/spec_brief.py "
             "<issue>`, then add the label.")
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": why}})


if __name__ == "__main__":
    sys.exit(main())
