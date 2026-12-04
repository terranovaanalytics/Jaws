<!-- lens: most robust on the real noisy recordings | tokens 75191, tool uses 5, 71.4 s -->
## Approach: Loudness envelope inside transcript gaps, with the threshold set from the speech level

**Idea**: Decode the narration with ffmpeg to mono 16 kHz s16le and read it with the stdlib `array` module. Compute RMS dB in 0.1 s frames. The loudness threshold comes from the recording itself: the 90th percentile of the frame levels (the speech level) minus 10 dB. Next, list the gaps of at least 2 s that have no words. That includes the stretch before the first word and the stretch after the last word up to the real audio length (the decoded length, not `duration`). A gap is flagged when, after trimming 0.3 s off each end, it holds at least 1.0 s of loud frames and loud frames make up at least 25% of it. Digital silence or room-noise pauses fall below the threshold, so they are never flagged.

**Plan**:
1. Write a new file, `tools/check_transcript.py`, with three functions:
   - `envelope(audio)` builds the frame levels (ffmpeg pipe, stdlib only).
   - `find_skips(words, db, hop=0.1, pad=0.3, min_gap=2.0, min_loud=1.0, frac=0.25)` returns a list of `(start, end)` spans.
   - `check(audio, transcript_dict)` combines them.
2. The CLI takes either `<episode>` (which resolves to `episodes/<ep>/audio/narration.m4a` and `transcript.json`) or `--transcript --audio`. It prints `start-end s` for each span and exits 1 if there are any spans, 0 otherwise.
3. In `tools/assemble.py:main()`, right after `tr = transcribe()` (line ~332), import the check and run it inside `try/except`. If it finds spans, print `!! transcript may be missing narration at 4.1-30.0 s: transcribe that span in short chunks and patch audio/transcript.json`, then carry on. The cue printing stays as it is.
4. Add one line to the Whisper lesson in CLAUDE.md naming `tools/check_transcript.py` (it also runs inside `assemble.py`).

**Test plan**: Run the CLI on jaws5..8 and expect exit 0. Build the edited cases in a temp dir and pass them with `--transcript/--audio`:
- jaws7 with the 4–30 s words removed: expect exit 1.
- jaws8 with the words after 60 s removed and `duration` reset: expect exit 1.
- jaws6 with 5 s of `anullsrc` silence spliced in at 30.5 s and the word times shifted: expect exit 0.

Check that `assemble.py` passes `ast.parse`, and diff its cue output before and after the change. Time each run.

**Evidence** (from my scratch prototype):
- Frame levels: the 10th percentile (noise floor) is −35 to −38.5 dB and the 90th (speech) is −13.5 to −14.5 dB. That puts the threshold at −23.5 to −24.5 dB, at least 10 dB above the room noise on all four recordings.
- jaws5..8: no word gap reaches 2 s and nothing is flagged.
- jaws7 with 4–30 s removed: flagged span 4.1–30.0 s (16.5 s loud, 64% of the gap). jaws8 with the tail after 60 s removed: flagged span 60.1–77.6 s (11.7 s loud, 67%).
- jaws6 with 5 s of silence inserted: the 30.7–35.7 s gap has 0.0 s loud, so it is not flagged.
- Sensitivity: every 5 s skip was caught on all four episodes. 3 s skips: 96 of 100 caught.
- Runtime is about 0.35 s per episode.

**Risk**: A loud non-speech sound inside a real pause of 2 s or more (phone handling, a laugh, a TV in the room) could trigger a false alarm. The existing recordings have no gaps that long, so this is untested.

**Weakest assumption**: The 90th percentile minus 10 dB separates speech from everything else in every future phone recording.

**Would be wrong if**: A new recording has steady loud background (music, wind, traffic) within 10 dB of the voice, so real pauses count as loud and get flagged. Or a very quiet, distant voice would fall under the threshold, so real skips get missed.

**Alternative**: Look for speech, not just loudness. Band-pass to 300–3400 Hz with ffmpeg, then measure frame-to-frame level variation (speech goes up and down at syllable rate, about 4 Hz). Or apply the same rule with `silencedetect`, setting its noise level from the measured noise floor (10th percentile + 6 dB). Either way, steady background noise does not register as narration.

**Confidence**: 85
