# Infinite Source

## THIS IS AN EXPERIMENTAL ORCHESTRATOR. IT IS GUARANTEED TO MUNCH TOKENS. MAY CAUSE CONFUSION, ANGER, SADNESS, AND SPIKES IN BLOOD PRESSURE.

(But it may also produce something really cool.)

A Claude Code plugin that sets up an agent team in any git repository with one command, `/infinite-source:setup`.

## Why Infinite Source

Most multi-agent tools are orchestrators: they let agents split up work, message each other and share a task list, and they leave you to work out how a request gets from an idea to shipped code. Infinite Source supplies that path, a working process with an owner for every step.

Every request goes through the same steps. You write a sentence in a GitHub issue. A spec writer turns it into a spec whose acceptance anyone can check with a yes or no, and a red team agent that wrote none of it tries to show it is wrong. You approve it by adding one label. Agents build it, the red team tests the evidence, and you get a done comment of at most 150 words. A list in infinite-source/TEAM.md says which decisions are yours and which the lead makes without asking you.

Hooks and tools hold the agents to the process, so it rests on code rather than on agents remembering instructions. Work reaches main only through a landing tool that merges, runs the tests and pushes if they pass. A spawn gate refuses a task that is not ready, and guards block a direct push to main and code edits outside a worktree. When agents make the same mistake twice, the fix is a new hook or test rather than another line of rules.

Each agent does one task and exits. What it learned goes on the task in Beads, so a crash or a context reset loses nothing, and no idle agent pays to rebuild its context while it waits. The rules stay small: a test caps them at 150 lines, and a weekly gardener report shows which ones cost more than they return.

## Why the name

Most of the value is in the process above: a request goes in as one sentence and comes out as tested, reviewed code. The team also does something less common. Every week four scouts propose what the product could become next, and one of them, `way-out-there`, is told to imagine features its user would never have thought of but would use on an ordinary day. The strategist ranks the ideas, the red team tests them, and the best reach you as proposals. You rate them, and the next round learns your taste. Approve one and the same team writes the spec and builds it.

A team of agents that can not only build your product, but imagine new features is why this is called Infinite Source (not to mention that it's a killer Deftones song).

## Requires Beads

**The team requires [Beads](https://github.com/steveyegge/beads), the `bd` task tracker.** Every task is a bead, and the agents, the spawn gate and the planner all read it. Without `bd` the setup stops before changing anything and tells you how to install it (`brew install beads`, or `npm install -g @beads/bd`).

It also needs:
- the GitHub CLI, `gh`, authenticated for the repo (or run with `--no-github` and create the labels later);
- `python3` (the tools and tests use the standard library only) and `jq` (for the agent-brief hook).

## What you get
- **One lead** (`INFINITE_SOURCE_ROLE=lead claude`) that hands out work, decides, and talks to you. **One-shot agents** that each do one bead and exit.
- **Eight roles**, each answering one question, built into `.claude/agents/`: strategist, gardener, spec writer, experience designer, red team, blind checker, product reviewer, fresh-eyes reader.
- **The build flow**: you open a GitHub issue with a sentence; a spec writer drafts a spec and a 200-word brief; the experience designer and red team go over it; you approve with the label `approved_spec`; the lead breaks it into beads; agents build; the red team attacks the evidence; you get a done comment of at most 150 words. Labels: `drafting`, `pending_approval`, `approved_spec`, `proposal`, `in_progress`, `bug`.
- **A weekly idea round** (four scouts, including `way-out-there`, which imagines features its user would never have thought of; the strategist; the red team; at most two proposals), with an idea ledger in Beads so no idea comes back week after week, and your 1-to-5-star ratings of ideas, with your reasons, so each round learns what you like and what you never want to see again, and **a weekly gardener report** on what the rules cost.
- **Mechanisms, not rules**: agents land work only through `infinite-source/tools/land.py` (lock, merge main, fast tests, push only if they pass; a hook refuses a direct push to main); a spawn gate that refuses a bead that is not ready or a role spawned as the wrong agent type; guards on shell writes in worktrees, code edits in the shared checkout, closing past a blocker and email addresses in commands; an approval gate that keeps a spec from reaching you while its brief fails its check or a red-team finding is unanswered; a protected-folders guard (`protected_folders` in infinite-source/project.json, empty by default) that lets only the agent of a bead carrying the folder's label read or list a folder of items that must stay unseen; a check that every generated file matches a fresh build; and `infinite-source/tools/scratch.py`, which lists closed beads' scratch folders for a person to delete.
- **A small rule budget**: the team's rule files carry at most 150 rule lines, and a test holds it there.

## Agent roles
You never call these agents yourself. The lead decides which role each task needs, from the step the work has reached, and spawns that agent; a hook refuses a spawn whose role doesn't match its task. Every agent except the lead does one task and exits.

| Role | What it does | When the lead calls it |
|---|---|---|
| lead | Hands out work, makes the decisions that are its to make, and talks to you. The only long-lived agent. | You start it (see "Start the lead"). |
| worker | A plain one-shot agent: builds or fixes one task, lands it through the tests, and exits. | For every task that needs no special role. |
| spec-writer | Turns your one-sentence request into a spec with yes-or-no acceptance checks and a 200-word brief for you. | When you open a new request on GitHub. |
| experience-designer | Works out the fewest steps the user needs, on screen and through an AI assistant, and writes them into the spec. | On every spec that changes what a user does. |
| red-team | Tries to show that a spec, a feature's evidence or a proposed idea is wrong. It did none of the work. | Before you see a spec, before you see a finished feature, and on the week's ideas. |
| blind-checker | Compares old and new output without knowing which is which. | On every bug fix, and on feature parts that make a judgment. |
| product-reviewer | Uses the product as its user would, on a case it wasn't built on, and files what is wrong. | After a feature reaches the running product, and weekly while features are being built. |
| fresh-eyes-reader | Reads anything about to go to you or the public, knowing only the product's vision. | Before anything is published. |
| strategist | Says whether the work in flight is worth it, ranks the week's feature ideas against your ratings, and keeps the idea ledger. | Weekly, after the four scouts (`outward`, `user`, `evidence`, `way-out-there`), which are plain one-shot agents. |
| gardener | Reports what the team's rules cost and whether agents use them, and proposes cuts. | Weekly. |

## Two layers
The **general layer** is the same in every repo, and each run of the setup brings it up to date (`infinite-source/VERSION` says which version). The **project layer** is yours: your vision, scorecard, product test, the checks every feature passes, your never-do list, the product reviewer's checklist and your glossary. The setup writes it once from eight questions, marks what you did not say as DRAFT, and never overwrites it.

## Install
```
/plugin marketplace add jbdamask/infinite-source
/plugin install infinite-source@infinite-source
```

## Update
```
/plugin marketplace update infinite-source
```
Claude Code doesn't update plugins from this marketplace on its own unless you turn on auto-update for it (`/plugin`, then **Marketplaces**). Run the line above to get the latest version, then `/reload-plugins` or start a new session. If you installed it as `infinite-source@john-claude-skills`, update that marketplace instead: `/plugin marketplace update john-claude-skills`.

After updating the plugin, run `/infinite-source:setup` in each repo that uses it to bring the team's files up to date.

## Use
```
/infinite-source:setup
```
The setup looks before it asks. It reads the repo, its open issues and any spec or PRD it finds, and checks which connectors your session has. Then it asks at most four questions in one message, each with its recommendation, so "yes" accepts all of them:
1. Learn the product from the spec it found, or interview you?
2. No pay-per-use spend without your yes?
3. Send the lead's technical updates to you in a Slack DM?
4. Put the questions and tasks only you can do on a Human Task Board in Notion, Linear or Jira? It creates the board.

If you choose the interview, it asks in short rounds, each question with a recommended answer, until nothing is left to guess. This is adapted from Matt Pocock's "grill me" skill. From the spec or your answers, it writes the project's vision, principles, product test and checklists itself.

Then, whether or not there was a spec, it asks how you will judge the team's progress. Without that, a team can spin up dozens of agents and hundreds of beads and you see only activity, with no way to tell whether the tokens bought anything. It asks what phase 1 is for (something to see and click, one path working end to end, the architecture laid down, or research and data compiled), which two to four measures you would actually check, what each update should lead with, and how many agents may build at once. You don't need ready answers: each question comes with choices written for your product and a recommendation, and "you pick" is a fine reply. The answers go in `infinite-source/SCORECARD.md`; the lead ties every epic to one of its measures, holds back work that moves none, and opens every update with the measure that moved. A repo set up before the scorecard existed gets the same questions on its next update.

It shows you a 14-line summary to confirm, then commits and pushes. It never asks for a test command: `land.py` finds the project's tests from its files, and the first planned bead sets up a test runner if there isn't one.

Run the setup again at any time to update. It keeps your files and says what changed, and asks nothing unless the project has no scorecard yet.

## Start the lead
**Start the lead from the repo root with this command.** A plain `claude` session never gets the lead's runbook, so nothing runs.
```
INFINITE_SOURCE_ROLE=lead claude
```
Optionally, add `--dangerously-skip-permissions` so the lead and its agents work without stopping for permission prompts:
```
INFINITE_SOURCE_ROLE=lead claude --dangerously-skip-permissions
```
The team's guard hooks still run in that mode. Use it only in a repo and on a machine where you accept agents running commands without asking.

The lead runs a check-in as soon as it starts, so an issue that's already open gets picked up straight away. With no issues open, open one with a sentence on what you want to see. Start the lead with the same command whenever you come back to the project; a new session is needed, because the lead's instructions and the team's hooks load only when a session starts.

## Communicating With Your Lead
You talk only to the lead, in its Claude Code session. The agents it spawns report back to the lead, never to you, and the lead passes on what matters. Requests and bugs go in as GitHub issues; the lead picks them up on its own.

The lead doesn't have to wait for you to look at its terminal. During setup you can choose:
- **Slack:** the lead sends its brief technical updates to you in a Slack DM: what landed, what broke.
- **A Human Task Board:** a board in Notion, Linear, Jira or any tracker the lead's session has a connector for. The lead puts there the tasks it can't do itself, such as decisions only you can make, re-authenticating to a third-party service, or reviewing a PR, each with its recommendation.

Without them, updates and questions stay in the lead's terminal. You can add them later in the "Reports" section of `infinite-source/PROJECT.md`.

## Rating ideas
Every idea the team weighs is kept as a closed bead labelled `idea`. Rate them, and each week's idea round learns from it:
- On a `proposal` issue, comment `Rating: 4/5 accept: love it, but keep it to one screen`. Stars are 1 to 5 and always needed. Accept or reject is optional, and so is the reason, though the reason teaches the most. Add `later` for a good idea at the wrong time (`Rating: 3/5 later: not this quarter`): it is never read as a dislike, and it comes back after 12 weeks.
- For an idea in the strategist's weekly report that never became an issue, reply with its id, for example `rate t-u74 1/5 reject: gimmicky; nothing like this again`. The lead records it at its next hourly check-in (ratings left as comments on proposal issues are picked up once a week, just before the next idea round), or you run `python3 infinite-source/tools/ideas.py rate t-u74 1 reject "gimmicky; nothing like this again"`.

How the team learns your taste (the Taste Engine, `infinite-source/tools/ideas.py`):
- **Similar, not recent.** Before a scout hands in an idea, and before the strategist ranks one, `ideas.py similar` finds the rated ideas most like it by the words they share, with your stars and your reasons. A new idea close to one you gave one or two stars is dropped; one close to an idea you loved is favoured. The same check catches an idea the team has proposed before.
- **Guess first, then check.** Before you see an idea, the strategist records its guess of your stars (`ideas.py predict`). Once you rate it, `ideas.py eval` compares the guesses with your ratings and with simply guessing your average rating every time. That line is in every weekly report, so you can see whether the team is actually learning what you like.

No model is retrained; the team gets better because the ratings and words that bear on each new idea are put in front of the agents that judge it.

## Structure
```
.
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json        # this repo is its own marketplace
└── skills/
    ├── setup/                  # /infinite-source:setup
    │   ├── SKILL.md
    │   ├── scripts/setup.py
    │   └── template/
    │       ├── general/            # copied into the repo on every run
    │       ├── project/            # written once, never overwritten
    │       └── settings-hooks.json # merged into .claude/settings.json
    └── plan-issue/             # /infinite-source:plan-issue, run by the lead
        ├── SKILL.md            # breaks an approved spec into beads
        └── scripts/check_plan.py
```

## Working on this repo
Users get new code only when the version in `.claude-plugin/plugin.json` changes. A pre-commit hook bumps the patch version on every commit and keeps `VERSION` in `skills/setup/scripts/setup.py` equal to it (that is the version the setup writes into each repo). For a minor or major release, set the version in `plugin.json` by hand; the hook keeps it and copies it to `setup.py`. Turn the hook on once per clone:
```
git config core.hooksPath .githooks
```
