# Summary: transcript gap check

**Outcome: PASS in round 1** (no backtrack needed). 3 explorers, 1 builder, 1 judge.

**Final approach** (explorer-2): decode the narration with ffmpeg and measure RMS
dB per 0.1 s. Loud = above the speech level (p90) − 10 dB. Flag any word-free
gap of 2 s or more (including the head and the tail, measured to the real audio
length) that holds at least 1 s of loud audio, ≥ 25% of the gap.

**Files changed**: `tools/check_transcript.py` (new), `tools/assemble.py`
(`check_gaps` after `transcribe()`, warning only), `CLAUDE.md` (one line).

**What the judge verified itself**: 8/8 criteria. Three counterfactuals: short
2.5–4 s skips are caught; silence-padded audio with an *unshifted* transcript
is flagged; a bad audio path degrades gracefully. Cue output for jaws5..8 is
byte-identical to HEAD.

**Not verified**: a full `assemble.py` run (no Blender or Whisper in this
container). The threshold is tuned on only 4 recordings, with no noisy-background
test. Untried runner-up kept for backtracking: explorer-3's syllable-rate
check, for if noisy recordings cause false alarms.

**Found on the way** (pre-existing, out of scope): in a fresh git checkout,
`transcribe()` thinks the cached transcript is stale (its mtime is older than
the audio) and tries to rerun Whisper for jaws5/6/8.

## Cost
| Stage | Agents | Tokens | Wall |
|---|---|---|---|
| Explore | 3 (parallel) | 221,011 | ~71 s |
| Build | 1 | 80,003 | 67 s |
| Judge | 1 | 79,160 | 72 s |
| **Total** | 5 | **380,174** (+ lead, unreported) | ~3.5 min |

Observation: explorers 1 and 2 converged on nearly the same design, so on this
easy task, 2 explorers would likely have done. The third (different mechanism)
is insurance for the backtrack path.
