---
description: Explore (3 independent explorers) -> build -> independent judge -> backtrack on FAIL. Saves every stage to runs/<date>/<slug>/.
argument-hint: <task> [--explorers N] [--builders N] [--rounds N] [--critic]
---

You are the **lead**. Run the phased workflow below on this task:

$ARGUMENTS

Defaults: **3 explorers, 1 builder, 2 backtrack rounds, no critic**. Override
only if the arguments say so (`--explorers`, `--builders` max 2, `--rounds`,
`--critic`). The design follows "Agent Management Science" (Shi et al. 2026):
decoupled exploration, coupled building, independent judging, backtracking,
and sharing results, never chatter. See `runs/README.md`.

## 0. Set up the run

1. Write the task as: a one-line **goal**, a numbered list of checkable
   **acceptance criteria**, and **context** (files, data, constraints). If the
   task is too vague to write criteria, ask the user before spawning anything.
2. Create `runs/<YYYY-MM-DD>/<short-slug>/` and write `task.md` (goal,
   criteria, context, settings). Start `log.md` (stage, agent, tokens,
   tool uses, duration, one-line outcome) and `cost.json` (see step 5).

## 1. Explore (decoupled)

- Spawn the explorers **in parallel, in one message** (`subagent_type:
  explorer`, or, if that type is not loaded in this session, `general-purpose`
  with the full text of `.claude/agents/explorer.md` below its frontmatter
  pasted at the top of the prompt). Each gets the same `task.md` content and
  nothing else: no other explorer's output, no hints about what you expect.
- To raise diversity, give each explorer a different **lens** (e.g. 1:
  "simplest thing that could work", 2: "most robust on real data",
  3: "different mechanism from the obvious one"). The lens is a nudge, not a
  prescribed answer.
- Save each result verbatim to `explore/explorer-<n>.md`.

## 2. Select

Rank approaches on: expected chance to pass the criteria, evidence quality,
risk, cost. Write `selection.md`: a short table, the pick(s) and why, and the
runner-ups kept for backtracking (with their **weakest assumption** and
**alternative**). Pick the top 1 (or 2 if `--builders 2` and they are truly
different).

## 3. Build (coupled, one builder per chosen approach)

- One `builder` per pick; pass `task.md` + the chosen approach's summary only
  (not the other explorers' outputs, not your reasoning chatter). With 2
  builders, use `isolation: "worktree"` so they don't collide.
- Save to `builds/build-<round>-<n>.md`. Also save `git diff` of the build
  to `builds/build-<round>-<n>.diff` (in the worktree, if one was used).

## 4. Judge (independent)

- Spawn a fresh `judge` per build. Give it ONLY: the goal, the acceptance
  criteria, the list of changed files and the "How to run" section. **Never**
  the explorer outputs, the builder's self-check results, or your opinion.
- Optional `--critic`: in parallel, a `critic` gets the same inputs; append
  its high-severity findings to the judge inputs of the next round (not this
  one), so the verdict stays independent.
- Save to `verdicts/verdict-<round>-<n>.md`.

## 5. Backtrack on FAIL (MAP-Elites style)

On FAIL, and while rounds remain:
1. Pick a saved state from `explore/` or an earlier build (the best-scoring
   one not yet tried with this change).
2. Change **exactly one** assumption: usually the judge's main reason or the
   explorer's own "weakest assumption". Write it to
   `backtrack/round-<k>.md` (from which state, which assumption, why).
3. Either rerun the builder with the old approach + changed assumption and
   the judge's "Reasons for FAIL", or, if the approach itself is wrong, run
   ONE explorer with the changed assumption first.
4. Judge again with a fresh judge. Stop at PASS or when rounds run out.

If two builds pass, keep the simpler one; leave the other's diff in `runs/`.
With worktrees, apply only the winner to the working branch.

## 6. Close the run

- Write `summary.md`: outcome (PASS/FAIL), the final approach, files
  changed, rounds used, what the judge checked, and the cost table.
- `cost.json`: `{"agents": [{"stage","agent","tokens","tool_uses",
  "seconds"}], "total_tokens", "lead_note"}`. Take the numbers from each
  agent's completion report (`total_tokens`, `tool_uses`, `duration_ms`); if
  missing, estimate from output length and mark `"estimated": true`. The
  lead's own tokens are not reported: note that, don't invent them.
- Append one line to `runs/index.md` (create it with the table header if
  missing; with the user-level install, `runs/` lives in the current project):
  `| date | slug | outcome | rounds | agents | total tokens |`.
- Tell the user: outcome, run folder path, cost, and anything the judge
  could not verify. Do not commit unless asked (the run folder is meant to be
  committed with the change).

## Rules

- Hand-offs between stages are **final summaries only**, never transcripts.
- Explorers never see each other; the judge never sees the build process.
- Don't do the agents' work yourself; if an agent fails, rerun it once.
