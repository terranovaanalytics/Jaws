# Orchestrator runs

Every `/orchestrate` run saves its stages here so earlier states can be
revisited (backtracking) and runs compared (`/eval-change`).

```
runs/
  index.md                     one line per run: outcome, rounds, agents, tokens
  <YYYY-MM-DD>/<slug>/
    task.md                    goal, acceptance criteria, context, settings
    explore/explorer-N.md      independent approaches (+ weakest assumption, alternative)
    selection.md               ranking, pick, runner-ups kept for backtracking
    builds/build-R-N.md/.diff  builder summary + the diff
    verdicts/verdict-R-N.md    judge PASS/FAIL with evidence
    backtrack/round-K.md       which saved state, which ONE assumption changed
    summary.md                 outcome + cost table
    log.md, cost.json          per-agent tokens / tool uses / seconds
```

## Agents (`.claude/agents/`)

| Agent | Sees | Can edit | Returns |
|---|---|---|---|
| explorer | task only, never peers | no | approach + weakest assumption + alternative |
| builder | task + one chosen approach | yes | files changed, how to run, self-check |
| judge | task, criteria, changed files, how to run | no | PASS/FAIL table, counterfactual checks |
| critic (opt.) | same as judge | no | edge cases, demonstrated |

## Why it's built this way

From "Agent Management Science" (Shi et al., Dec 2026): on hard math, a
phased explore → prove → judge system with backtracking solved 78% vs 35% for a
swarm, same model. Takeaways encoded here:

- **Decouple exploration** (explorers can't see each other): peers reading each
  other raised wrong-answer agreement from 11% to 33%.
- **Share results, not chatter**: hand-offs are final summaries only.
- **Independent judge** with counterfactual checks (cut undetected bad edits
  52% → 27%).
- **Backtrack** from a saved state, changing one assumption.
- **Rerun before keeping a prompt change** (`/eval-change`): only 22% of
  apparent improvements held up.
- Caveats: 23 problems, one model, no cost reported; these are starting
  hypotheses. Defaults (3 explorers, 1 builder) keep cost down; every run
  logs tokens.

## Usage

```
/orchestrate add X so that Y; acceptance: ...      # defaults: 3 explorers, 1 builder, 2 rounds
/orchestrate <task> --builders 2 --critic --rounds 3
/eval-change .claude/agents/judge.md
```
Custom agent types load at session start: in the session where they were
created, the lead uses `general-purpose` with the agent file pasted in.

## Using it in other projects

Nothing in the agents or commands is specific to Jaws. Install the kit with:

```
.claude/install-orchestrator.sh /path/to/repo   # copies agents, commands, runs/README.md
.claude/install-orchestrator.sh --user          # ~/.claude: available in every project
```
Project files take precedence over user-level ones, so a repo can override one
agent (say, a stricter judge) and keep the rest.
