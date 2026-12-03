---
name: setup
description: Sets up an agent team in the current git repository (requires Beads, the bd task tracker, plus the gh command). Installs one long-lived lead and one-shot agents that each do one bead, eight role agents (strategist, gardener, spec writer, experience designer, red team, blind checker, product reviewer, fresh-eyes reader), the build flow from a GitHub issue to a finished feature, the guard hooks, the landing tool and their tests, all under infinite-source/, and writes the project's vision, principles and product test from its spec or a short interview. Use when the user says "/infinite-source:setup", "set up Infinite Source", "install the agent team", "set up the team in this repo", or wants to update a repo's Infinite Source to the latest version, or to move a repo from hive (this plugin's old name) to Infinite Source.
---

# Set up Infinite Source

**The team requires Beads, the `bd` task tracker** (https://github.com/steveyegge/beads), and the `gh` command. Say so in one line first. If `bd` is missing, the script stops, says how to install it, and changes nothing.

The user should finish setup having answered a few decisions and nothing else. Finding facts is your job: anything you can look up (the repo, its issues, its docs, which connectors this session has, whether a Slack channel exists), look up instead of asking. The script does the copying; you ask, write the project's documents, and run it.

## An update
If `infinite-source/project.json` or `hive/project.json` exists, ask nothing: run `python3 <this skill's directory>/scripts/setup.py --push` from the repo root and show what it printed. A `hive/` repo is moved over to Infinite Source by the script. If the "Reports" section of infinite-source/PROJECT.md still sends everything to the terminal, add one line recommending a Slack DM for updates and a task board for the user's questions.

## A first install
### 1. Look before asking
Gather, without asking the user: the repo's name and GitHub remote, and whether `gh auth status` passes; the open issues and their titles, and whether one holds a spec or PRD; files that read like a spec, PRD or product description (README, docs/, anything named spec, prd or brief); the user's name from `git config user.name`; and which connectors this session has (Slack, Notion, Linear, Jira tools). With a Slack connector, find the user's own handle.

### 2. One round of decisions
Ask in ONE message, numbered, each with your recommendation, worded so that "yes" accepts it, in this format:

```
**Q1 - <title>**: <question, with the choices>
➡️ <your recommendation>
```

Ask only these, and skip any the facts already settle:
1. **How to learn the product.** If you found a spec: "Shall I learn the product from <issue #1 / the file>?" Otherwise recommend an interview: rounds of questions, each with your recommended answer. A paragraph from the user now is the third choice.
2. **Money.** "No pay-per-use spend (paid APIs, cloud bills) without your yes?"
3. **Updates.** With a Slack connector: "Shall the lead DM you (<handle>) its short technical updates?" Without one: recommend adding the Slack connector later, and the lead's terminal until then.
4. **Questions and tasks only the user can do** (decisions that are theirs, re-authenticating a service, a key to add). With a Notion, Linear or Jira connector: "Shall I create a Human Task Board in <tool> for these?" Otherwise the lead's terminal.

End the message with what you'll do without asking: name the project <name> (from the repo or the spec), create the GitHub labels (when `gh` is signed in and there's a remote), and commit and push the setup to <branch>.

Check what the user names before using it: a Slack channel or handle with the Slack search tools, a board link by fetching it with its connector. A near miss (`#ultamegaboard` when `#ultramegaboard` exists) becomes one yes question; never leave a warning for later. When the user says yes to a board, create it, with a title, status (to do, done) and a link back to the bead or issue.

### 3. Learn the product
From the spec: read it whole. From an interview: ask in rounds in the same format. A round holds every question whose answer doesn't depend on another open question; the next round follows from the answers. Cover who the user is and the moment they reach for the product, the problem and what they do today instead, the main jobs, what "working" would look like after a week of use (this becomes the product test), what matters most when two goods conflict, and what agents must never do. Look facts up yourself, with a subagent if it takes reading; ask only for decisions. Stop when nothing is left that you would otherwise guess.

### 4. Install, write the project, confirm
1. Write the answers to a JSON file in your scratch folder: `name`, `user` (who the product is for and what it is for, two sentences), `spend`, `updates` (e.g. "a Slack DM to @jane"), `human_tasks` (e.g. "the Notion board at <link>"), `labels` (true or false). Leave a key out to keep its default.
2. Run `python3 <this skill's directory>/scripts/setup.py --answers <file> --no-commit` from the repo root (add `--no-github` with no remote or no `gh` sign-in). If it stops, show its message as is and stop.
3. Rewrite the project files the script created, from the spec or the interview: infinite-source/VISION.md (half a page: who, the moment, the problem, what they get), PRINCIPLES.md (five or six, in priority order), strategy/PRODUCT-TEST.md (the test a real user takes after a week, and the result that changes the plan), PROJECT.md "Checks every feature passes" and "Never", REVIEW-CHECKLIST.md (what the product reviewer checks on every case), and DEFINITIONS.jsonl (the product's own terms, one JSON line each, as the file's lines show). Delete each DRAFT line you replace; keep one only where neither the spec nor the user said enough, and say what's missing on it.
4. Show the user a summary of at most 12 lines: who it's for, the product test, the top three principles, the never list. "Yes" keeps it; apply any correction.
5. Run `python3 <this skill's directory>/scripts/setup.py --push`. It runs the team's tests, commits and pushes. If the tests fail, show the output and stop.

### 5. The ending
Your final message is this, filled in, and nothing more:

> Infinite Source is set up for <name> and pushed to <remote>/<branch> (<short sha>).
>
> **Start the team in a new Claude session**: quit this one and run `INFINITE_SOURCE_ROLE=lead claude` in this folder. A new session is needed because the lead's instructions and the team's hooks load only when a session starts. Use the same command whenever you come back to this project.
>
> <With open issues: "The lead starts on issue #<n>, <title>, as soon as it boots." Without: "Then open a GitHub issue with one sentence on what you want to see; the lead picks it up within the hour.">
>
> Updates: <where>. Questions and tasks for you: <where>.

Add one line only when something chosen isn't working yet, with the exact step to fix it (for example, the Slack connector to add in the lead's session).

The script commits only its own paths, with a plain message and no attribution lines.
