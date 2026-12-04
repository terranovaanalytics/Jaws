# Task: automatic check for narration Whisper silently skipped

**Goal**: `assemble.py` warns loudly when the cached/new transcript is missing
a stretch of narration (CLAUDE.md lesson: "Whisper can silently skip a stretch
... Jaws 7 lost 4-30 s"), instead of relying on a manual comparison.

## Acceptance criteria
1. A standalone check runs as `python3 tools/check_transcript.py <episode>`
   (episode folder under `episodes/`), and also accepts
   `--transcript PATH --audio PATH` to check arbitrary files. Exit code 0 =
   OK, 1 = suspected missing narration, with each suspect span printed as
   `start-end s` (seconds).
2. **No false alarms** on the four real episodes: `jaws5`..`jaws8` all exit 0.
3. **Catches a mid skip**: jaws7's transcript with every word between 4 s and
   30 s removed -> exit 1 and a reported span overlapping 4-30 s.
4. **Catches a tail skip**: jaws8's transcript with every word after 60 s
   removed (and `duration` set to the last remaining word's end, as
   `transcribe()` would) -> exit 1, span overlapping 60-77 s.
5. **Doesn't flag real silence**: a span where the audio itself is silent is
   not flagged (e.g. narration with 5 s of digital silence inserted and the
   transcript times shifted to match -> exit 0).
6. `assemble.py` runs the check after transcription and prints a clear `!!`
   warning with the spans and a hint (transcribe that span in short chunks,
   patch `audio/transcript.json`), but does not stop the build. Existing
   behaviour is otherwise unchanged (`python3 -c "import ast; ..."` parses,
   and the jaws5..8 cue lines still print the same).
7. Uses only what's installed: python3 stdlib + ffmpeg/ffprobe (no new pip
   packages; Whisper is not needed to run the check). Runs in < 15 s per
   episode.
8. CLAUDE.md's Whisper lesson mentions the new check (one line).

## Context
- Transcript format (`episodes/<ep>/audio/transcript.json`, written by
  `tools/assemble.py:transcribe()`): `{"text", "words": [{"w","s","e"}],
  "duration"}`. `duration` = last word end (not audio length).
- Audio: `episodes/<ep>/audio/narration.m4a` (74-87 s, phone recordings with
  room noise). Real transcripts start at 0 s, end within ~1 s of the audio,
  max word gap 0.6 s.
- Blender is NOT installed here; don't run renders. `assemble.py` without
  `--render` still needs rendered shots to concat; for criterion 6, test the
  check's integration (e.g. call the function / run up to timing) rather
  than a full assembly.
- Don't commit. Project rules in CLAUDE.md.

## Settings
explorers 3, builders 1, backtrack rounds 2, critic off.
