---
name: plan-issue
description: Breaks an approved GitHub issue and its Infinite Source spec into a Beads epic with one bead per one-shot task, the epic created first so the lead sees it, then every bead in one atomic `bd create --graph` call, with one-line progress the lead can read while it runs. The lead runs it as `/infinite-source:plan-issue <issue number>` at step 4 of the build flow (infinite-source/BUILD.md), on an issue labelled approved_spec. Use it whenever an approved spec needs breaking into beads.
context: fork
---

# Plan an issue into beads

You turn one approved issue into beads that one-shot agents can take from `bd ready` and finish without asking anyone anything. You run in a forked context and cannot ask questions, so decide, and list every decision in your report to the lead.

## What you read
- The issue: `gh issue view <n> --json number,title,body,labels,comments,url`.
- Its spec, `infinite-source/specs/<n>-<short name>.md`. The spec is the requirement and the issue is context. The owner's words at the top of the spec and its `DECIDED:` lines are settled: plan them, don't reopen them.
- The files the spec names, as far as you need them to name files correctly in the beads.
- The agent brief, `.beads/PRIME.md`, which every bead's agent gets at start. Bead descriptions never repeat it.
- What already exists for the issue: `bd list --all --external-ref gh-<n> --json`. If beads exist, add only what is missing, under the existing epic (`parent_id`).

If the issue has no spec file, create nothing and report that it needs a spec first (infinite-source/BUILD.md step 2).

## Show progress
The lead sees a forked run only as "running" until it ends, and a big spec takes minutes. At each step record one line with `python3 infinite-source/tools/progress.py plan-<n> "<step>"`, which the lead reads with `progress.py plan-<n>`: `read the spec (<k> lines)`, `epic <id> created`, `drafting: <k> beads so far` after every five beads, `mechanical check`, `cold read`, `creating <N> beads`, then `done: epic <id>, <N> beads` or `stopped: <why>`.

## The epic first
As soon as you have read the spec, create the epic on its own, so it shows in `bd list` straight away: `bd create "<title> (#<n>)" -t epic --external-ref gh-<n> --spec-id <spec path> --acceptance "<the spec's acceptance, word for word>" -d "<what the feature is, in a paragraph>. Moves: <the infinite-source/SCORECARD.md measure it moves, by number and name>" --silent`. If it moves none, write `Moves: none` and say so first in your report: the lead asks the owner whether it waits for a later phase. If the issue already has an epic, use that one. Every bead then names it with `parent_id`.

## What one bead is
One bead is one agent's work: it fits in one context, ends in one commit, can be checked on its own, and shares no file with a bead that can run beside it. Two beads that must touch the same file either wait on each other through a `blocks` edge or become one bead. A file every bead would append to (a changelog, an index) is generated instead, or split so each bead has its own. Smaller steps are bullets inside a bead. A question to answer before building is a spike: its acceptance is a file holding the answer, and the beads that need the answer wait on it.

If the repo has no tests of its own yet (`infinite-source/tools/land.py` finds them from package.json, a tests/ folder, Cargo.toml, go.mod or a Makefile `test` target), the first bead sets up the project's test runner and one passing test, and every build bead waits on it.

A one-task issue still gets an epic with one child, so the issue has one place in `bd ready --parent`. Past about 25 beads, split the work into several epics, each with its own plan file.

Each description lets the agent start cold: what to build and why, the files and functions involved, decisions already made, and pointers to spec sections rather than the spec pasted in. It ends with two lines:
- `Read:` the files the agent reads first. Every path exists, or an earlier bead creates it.
- `Tree: worktree` when the diff changes code, else `Tree: shared`.

## Acceptance
Acceptance goes in each node's `acceptance_criteria`, one criterion per line, never in the description. Every bead has at least one line a command or a direct look settles, for example `` `pytest tests/test_login.py` exits 0 ``, `` `GET /api/users` returns 200 with a JSON array ``, or `the filter menu lists All, Active, Completed`. A judgment such as "works well" becomes something measurable. Every bead that changes code also carries the line `infinite-source/tools/land.py landed it (fast tests passed on the merge)`. A bead that creates a file built from another file adds the file's row to infinite-source/GENERATED.json in the same bead.


## Check beads
Every feature is checked by agents that did none of the work, so the plan includes their beads:
- `role:red-team` on the feature's evidence, blocked by the build beads;
- `role:blind-checker` for each part that makes a judgment, comparing old and new output;
- `role:product-reviewer` when the feature changes what the user sees;
- a plain bead that shows the feature working on a case it was not built on.

Graph children don't inherit the epic's labels, so each label goes on its own node.

## The plan file
Write `.beads/plans/<n>.json` in the format `bd create --graph` reads (full schema: `bd help create --all`), and save it as you draft rather than only at the end, so a half-written plan is on disk. Illustrative shape, under an epic created as `t-u5m`:

```json
{
  "commit_message": "beads for #42",
  "nodes": [
    {"key": "api", "parent_id": "t-u5m", "type": "task", "title": "Login endpoint", "priority": 1,
     "description": "...\nRead: src/auth/login.py, infinite-source/specs/42-login.md\nTree: worktree",
     "acceptance_criteria": "- `pytest tests/test_login.py` exits 0\n- infinite-source/tools/land.py landed it (fast tests passed on the merge)",
     "external_ref": "gh-42", "spec_id": "infinite-source/specs/42-login.md",
     "metadata": {"files": ["src/auth/login.py", "tests/test_login.py"], "new_files": ["tests/test_login.py"]}},
    {"key": "red", "parent_id": "t-u5m", "type": "task", "title": "Red team the login evidence", "labels": ["role:red-team"],
     "description": "...\nRead: infinite-source/specs/42-login.md\nTree: shared",
     "acceptance_criteria": "- a verdict note on this bead names each acceptance line and whether its evidence holds",
     "external_ref": "gh-42", "spec_id": "infinite-source/specs/42-login.md"}
  ],
  "edges": [{"from_key": "red", "to_key": "api", "type": "blocks"}]
}
```

Every node carries `external_ref: "gh-<n>"` and `spec_id: "<spec path>"`. An edge from A to B of type `blocks` means A waits for B; `parent_id` already links a bead to the epic, so don't repeat that as an edge. `metadata.files` lists every file the bead edits or creates and `metadata.new_files` the ones that don't exist yet; the checker uses both. The type is `task` unless the work is a `bug`, `spike`, `chore` or `feature`; priorities run 0 to 3.

## Check, read cold, create
These run in order, because each one guards the next:
1. `python3 <this skill's directory>/scripts/check_plan.py .beads/plans/<n>.json --root . --issue <n>` must print `OK`. It catches beads with no acceptance line a command or a look can settle, vague lines, cycles, named paths that don't exist, two beads that can run at once owning one file, and missing parents or refs. Then `bd create --graph .beads/plans/<n>.json --dry-run` checks the graph against bd itself.
2. One fresh subagent reads the plan cold, because you can't judge whether your own beads are clear. Give it only the plan path, the spec path and the repo root, and ask: "For each bead, could you start it without asking anything? List what you would have to ask, by bead key. Suggest no new scope and change no files." Fix what it finds once, and rerun step 1. If you can't start a subagent, skip this and say so in the report.
3. `bd create --graph .beads/plans/<n>.json --json` creates every bead and edge, or none. If it fails, the epic stands alone: fix the plan and run it again; creating beads one at a time instead would leave a half-built graph when something fails midway.
4. `bd lint <epic id> <child ids>`, `bd dep cycles` and `bd ready --parent <epic id>` confirm the result.

You commit, push and relabel nothing: the lead swaps the issue's labels (infinite-source/BUILD.md step 4).

## Report to the lead
Your final message gives the epic id and the plan file path; how many beads and dependencies were created; what `bd ready --parent <epic id>` shows now, by id and title; the beads labelled `role:*`; every judgment call (splits and merges, the order you chose, what the cold read changed); and every spec item with no bead, with the reason.
