<!-- lens: different mechanism from the obvious one | tokens 73382, tool uses 3, 46.7 s -->
## Approach: Syllable-rate audit (audio syllable nuclei vs transcript syllables)
**Idea**: Don't look at gaps or silence at all. Count syllable nuclei in the audio (peaks in the 250-2500 Hz energy envelope) and compare them with the syllables the transcript claims (vowel groups per word), window by window. Narration here is continuous, so the audio gives a steady 4-10 peaks per 2 s everywhere and the transcript gives about 1.5 syllables per peak. A skipped stretch shows up as a run of windows with plenty of audio syllables and almost no transcript syllables. Inserted silence has no peaks, so it can't be flagged.
**Plan**:
1. `tools/check_transcript.py`: `envelope(audio)` decodes with `ffmpeg -ac 1 -ar 8000 -af highpass=250,lowpass=2500 -f s16le -`, then computes 10 ms RMS in dB with stdlib `array`, smoothed over 50 ms.
2. `nuclei(env)`: a frame counts as a peak if it is the local max within ±80 ms and sits above floor+12 dB. The floor is the 10th-20th percentile of frames that are not digital silence (frames below about 5 dB are excluded, so inserted silence can't drag the floor down).
3. `syllables(words)`: `max(1, count of [aeiouy]+)`, with each word assigned to its midpoint time.
4. `suspects()`: slide a 3 s window in 0.5 s steps and flag it when peaks ≥ 4 and transcript syllables ≤ 1. Merge flagged windows and keep spans of 2 s or more. The tail is covered automatically because windows run to the audio's own length (ffprobe), not to `duration`. Print each span as `start-end s` and exit 1 if any.
5. Expose `check(transcript, audio) -> spans`. The CLI takes `<episode>` or `--transcript/--audio`.
6. `assemble.py main()`: after `transcribe()`, wrap a call to `check()` in try/except and print `!! Whisper may have skipped narration at A-B s: transcribe that span in short chunks and patch audio/transcript.json`. The build continues.
7. Add one line to the Whisper lesson in CLAUDE.md.
**Test plan**: Run the CLI on jaws5-8 and expect exit 0. Delete jaws7 words with 4-30 s midpoints and expect exit 1 with a span overlapping 4-30. Truncate jaws8 at 60 s and set `duration`, expecting a span overlapping 60-77. Splice 5 s of `anullsrc` into the narration, shift word times by +5 after the splice point, and expect exit 0. Time each run (<15 s). Check that `ast.parse` still parses assemble.py and that the cue lines are unchanged.
**Evidence**:
- A prototype runs in 0.4-0.5 s per episode (decode plus pure-Python envelope).
- On all four real episodes, every 2 s window has 3-10 audio peaks and 3-16 transcript syllables. No window had peaks ≥ 4 with syllables ≤ 1.
- Total peaks vs syllables: jaws5 262/389, jaws6 281/445, jaws7 238/373, jaws8 259/402 (a steady ratio of about 1.5).
- jaws7 4-30 s has 5-8 peaks per 2 s and jaws8 60-77 s has 5-10, so both test skips would clearly fire.
- Real transcripts end within 0.4 s of the audio length and have a maximum word gap of 0.64 s (Whisper stretches words over pauses, so gap-based checks have little signal).
**Risk**: Music, laughter or loud room noise would produce peaks with no words. Whisper hallucinating filler text over a skip would hide it. The floor and threshold are tuned on only four recordings.
**Weakest assumption**: That non-speech noise in phone recordings never produces ≥ 4 envelope peaks per 3 s more than 12 dB above the noise floor.
**Would be wrong if**: A future narration has background music, TV or clatter during a real pause, which would give a run of peaks with no transcript words.
**Alternative**: A coverage check: measure what fraction of voiced audio (frames above the noise floor, plus a spectral-flatness test to reject noise) falls outside any word interval, then flag runs of 2 s or more of uncovered voiced audio, with a separate tail rule (audio voiced after the last word end + 1 s).
**Confidence**: 85
