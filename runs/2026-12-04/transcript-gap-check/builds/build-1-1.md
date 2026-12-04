<!-- builder for explorer-2 approach | tokens 80003, tool uses 8, 67.0 s -->
## Build: Loudness envelope inside transcript gaps, with the threshold set from the speech level
**Files changed**:
- `tools/check_transcript.py` (new): `envelope(audio)` decodes with ffmpeg to mono 16 kHz s16le, reads it with the stdlib `array` module and returns RMS dB per 0.1 s frame. `find_skips(words, db, hop=0.1, pad=0.3, min_gap=2.0, min_loud=1.0, frac=0.25, below=10.0)` sets the threshold at the 90th-percentile frame level minus 10 dB. It checks gaps of 2 s or more, including the stretch before the first word and the stretch after the last word up to the decoded audio length. `check(audio, transcript_dict)` combines the two. The CLI takes `<episode>` or `--transcript/--audio`, prints `start-end s` per span and exits 1 if it finds any, else 0.
- `tools/assemble.py`: new `check_gaps(tr)`, called right after `tr = transcribe()`. It is wrapped in try/except so it never stops the build. For each span it prints `!! transcript may be missing narration at S-E s: transcribe that span in short chunks and patch audio/transcript.json`.
- `CLAUDE.md`: added one line to the Whisper lesson naming `tools/check_transcript.py <ep>` (it also runs in assemble.py).

**How to run**:
`python3 tools/check_transcript.py jaws7`
`python3 tools/check_transcript.py --transcript T.json --audio A.m4a`

**Self-check results** (synthetic inputs in a mktemp dir):
- jaws5, jaws6, jaws7, jaws8: all print OK and exit 0, in 0.29–0.35 s each.
- jaws7 with words between 4 and 30 s removed: `3.8-30.0 s`, exit 1. The explorer claimed 4.1; it is 3.8 because the gap starts at the end of the last word kept. It still overlaps 4–30.
- jaws8 with words after 60 s removed and `duration` set to the last word's end: `60.1-77.6 s`, exit 1.
- jaws6 with 5 s of digital silence (anullsrc) spliced in at 30.5 s and later word times shifted +5: exit 0.
- assemble.py: driving `load_episode` → `check_gaps` → `find_cues` gives cue output identical (diff) to the original assemble.py for jaws5..8. The jaws8 tail case prints the `!!` line and carries on. A missing audio file prints "(transcript gap check skipped: ...)" and the build continues. `ast.parse` passes on both files.

**Deviations from the approach**: none.

**Known gaps**:
- `assemble.py main()` was not run end to end: no renders, and Whisper is not installed. In git-checkout mtimes the cached transcript looks older than the audio, so `transcribe()` tries to import whisper. My driver therefore loaded `transcript.json` directly.
- Threshold margins were only checked on these 4 recordings plus the synthetic cases.
- Nothing committed.
