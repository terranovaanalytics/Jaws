---
description: Decide whether a change to an agent/prompt/command is real or noise. Reruns the same task 3x with the old and new versions and keeps the change only if it wins clearly.
argument-hint: <changed file, e.g. .claude/agents/judge.md> [task slug from runs/, default: latest PASS]
---

A change was made to: $ARGUMENTS

Most prompt "improvements" don't survive a rerun (Shi et al. 2026: 22% held
up). Test before keeping it.

1. **Pick the benchmark task**: the given `runs/<date>/<slug>/task.md`, or the
   latest run in `runs/index.md`. Reuse its acceptance criteria unchanged.
   Prefer a task whose outcome isn't certain (one that needed a backtrack or
   whose judge found something).
2. **Versions**: `old` = the file at `git show HEAD:<file>`, `new` = working
   copy. If the change is already committed, `old` = `HEAD~1`.
3. **Runs**: run the affected stage 3x with old and 3x with new, same inputs
   (e.g. a judge change: rerun the judge on the same saved builds, including
   one known-bad build made by reverting a key part of the fix, the
   counterfactual; an explorer change: rerun explore+select; a whole-workflow
   change: rerun `/orchestrate` in worktrees). Use `general-purpose` with the
   pasted agent text so old and new can run in the same session.
4. **Score** each run on a fixed metric decided BEFORE looking at results
   (e.g. verdict correct on good+bad build, criteria-pass count, rounds to
   PASS, tokens). Write `runs/<date>/eval-<slug>/scores.md`: a 2x3 table,
   mean, min, max per version, tokens per version.
5. **Keep rule**: keep `new` only if its **worst** run is at least as good as
   `old`'s **mean**, AND it wins on mean, AND it catches the counterfactual
   in all 3 runs. Otherwise revert (`git checkout -- <file>`) and say
   "no clear win, reverted". Ties go to the cheaper version.
6. Append to `runs/index.md` and report the table and the decision.
