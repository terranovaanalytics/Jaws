<!-- independent judge, build 1-1 | tokens 79160, tool uses 9, 71.9 s -->
## Verdict: PASS
| # | Criterion | Result | Evidence (command -> key output) |
|---|---|---|---|
| 1 | CLI: `<episode>` and `--transcript/--audio`, exit 0/1, spans printed as `start-end s` | PASS | `check_transcript.py jaws7` -> "OK", exit 0; `--transcript $T/j7mid.json --audio ...` -> "3.8-30.0 s", exit 1 |
| 2 | No false alarms on jaws5..8 | PASS | all four -> "OK: no narration missing", exit 0 |
| 3 | Catches a mid skip (jaws7, 4–30 s removed) | PASS | -> `3.8-30.0 s`, exit 1. Shorter skips are also caught: 20–24 -> `20.0-24.4`, 40–43 -> `39.7-43.0`, 10–12.5 -> `9.8-12.8` |
| 4 | Catches a tail skip (jaws8, >60 s removed, duration set to the new last word end) | PASS | -> `59.9-77.6 s`, exit 1 |
| 5 | Real silence not flagged | PASS | Put 5 s of digital silence (anullsrc) at a word boundary and shifted the transcript times to match: jaws7 @30 s, jaws5 @40.5 s, jaws8 @40.0 s -> exit 0 each |
| 6 | assemble.py warns with `!!` + hint, doesn't stop, otherwise unchanged | PASS | `ast.parse` OK. Harness (load_episode + check_gaps + find_cues) on the broken jaws7 transcript -> `!! transcript may be missing narration at 3.8-30.0 s: transcribe that span in short chunks and patch audio/transcript.json`, then cue matching continues. Missing audio -> "(transcript gap check skipped: ...)", continues. For jaws5..8, output is byte-identical to HEAD's assemble.py (15/17/17/13 `@` lines, 0 `!!`). `check_gaps(tr)` is called right after `transcribe()` in main |
| 7 | stdlib + ffmpeg only, < 15 s | PASS | imports: argparse, array, json, math, os, subprocess, sys; ~0.3–0.36 s per episode. The envelope length matches ffprobe (73.9 vs 73.97 s) |
| 8 | CLAUDE.md one-line mention | PASS | diff adds "`tools/check_transcript.py <ep>` flags loud word-free gaps (also runs in assemble.py)." under the Whisper lesson |

**Counterfactual checks**:
- Broken transcripts (mid skip, tail skip, three short 2.5–4 s skips) were all flagged with the correct spans.
- Silence-padded audio checked against the *unshifted* real transcript was flagged (`73.6-78.9 s`, exit 1). So the silence test passes because the transcript matches, not because the check never fires.
- A bad audio path makes assemble's check fall back to "skipped" without crashing.

**Regressions**: none. The cue output for jaws5..8 is identical to HEAD. Tested by calling the functions with the cached transcripts, not a full assembly: Blender isn't installed, and running `main` would overwrite timing.json.

Pre-existing issue, not caused by this change: `transcribe()` only uses the cache when transcript.json is newer than the audio. In this checkout, jaws5, jaws6 and jaws8 fail that test, so `transcribe()` tries to `import whisper`, which isn't installed. The old and new assemble.py behave the same way here.

**Reasons for FAIL**: none.
