<!-- lens: simplest thing that could work | tokens 72438, tool uses 5, 52.5 s -->
## Approach: Word-gap check plus a relative loudness test
**Idea**: Find every stretch of audio that no word covers: before the first word, between words, and from the last word to the audio's real length (from ffprobe, because `duration` in the transcript is just the last word's end). For each stretch over 1.5 s, measure loudness with ffmpeg's `astats` in 0.25 s windows. Flag the stretch if at least 1.0 s of it is louder than the episode's median window level minus 8 dB. The threshold is relative because the recordings have room noise: `silencedetect` at −30/−40 dB finds almost no silence in them.

**Plan**:
1. New `tools/check_transcript.py`:
   - `audio_levels(path)` runs ffmpeg `aresample=16000,asetnsamples=4000,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-` and parses the levels, treating `-inf` as −120 dB.
   - `audio_length()` reads the length with ffprobe.
   - `check(tr, audio) -> [(s, e)]` does the gap and loudness logic above.
   - `main()` handles the `<episode>` argument or `--transcript`/`--audio`, prints each span as `start-end s`, and exits 1 if anything was flagged, 0 otherwise.
2. `tools/assemble.py:main()`: right after `tr = transcribe()`, wrap the call in try/except and run `from check_transcript import check` with `sys.path` set to the tools dir. If spans come back, print `!! transcript may be missing narration at 4.0-30.0 s: transcribe that span in short chunks and patch audio/transcript.json`. Never exit. Nothing else changes.
3. CLAUDE.md: add one line to the Whisper lesson pointing to `tools/check_transcript.py` (assemble.py runs it automatically).

**Test plan**:
- Run it on jaws5..8: each should exit 0.
- Write test transcripts under `mktemp -d`:
  - jaws7 with the words in 4–30 s removed: should exit 1 with a span overlapping 4–30.
  - jaws8 cut at 60 s, with `duration` set to the new last word end: should exit 1 with a span overlapping 60–77.
  - Silence insert: use `ffmpeg` (`atrim`/`anullsrc`/`concat`) to put 5 s of digital silence into the audio and shift the word times to match. Should exit 0.
- Call `check()` directly from assemble.py's context to see the warning.
- Check that `ast.parse` still passes on assemble.py.

**Evidence**:
- Largest gap between words in the real transcripts: 0.52, 0.60, 0.48 and 0.64 s for jaws5..8. All start at 0.0 and end 0.35–0.92 s before the audio does. So no stretch over 1.5 s exists and the real episodes can't trigger the check.
- Audio lengths are 83.3, 86.4, 74.0 and 77.6 s.
- Window levels inside words have a median of about −19 to −20 dB (10th percentile about −26). Stretches outside words have a median of −34 to −41 dB.
- The threshold works out to about −28 dB. Measured on the test cases: jaws7 4–30 s has 24.5 of 26 s loud; jaws8 60–77.6 s has 16.0 of 17.5 s loud.
- ffmpeg takes about 0.3 s per episode.

**Risk**:
- A loud non-speech noise (music, wind) inside a real pause longer than 1.5 s would be flagged. That is a false alarm the user sees, but the build still runs.
- A future recording with long noisy pauses would be flagged the same way.

**Weakest assumption**: that "louder than median minus 8 dB" separates speech from room noise in every future recording.

**Would be wrong if**: a recording's noise floor sits within about 8 dB of speech (for example a noisy street), or its pauses are longer than 1.5 s and noisy. Either would show up as a span flagged on a transcript we know is complete.

**Alternative**: Skip the loudness model. Pick the noise floor as the 5th-percentile window level and flag only gaps whose average level is more than 10 dB above it. Or go simpler still: flag any gap over 3 s, but exempt gaps that `silencedetect` finds mostly silent at a threshold of floor + 6 dB. That covers the digital-silence case without assuming anything about what speech looks like.

**Confidence**: 85
