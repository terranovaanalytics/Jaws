# Selection

| # | Approach | Evidence | Risk | Cost/complexity | Score |
|---|---|---|---|---|---|
| 2 | Loudness envelope in gaps, threshold = p90 speech − 10 dB | prototype passed all 3 synthetic cases + sensitivity sweep (5 s skips 100%, 3 s 96/100) | noisy future recordings | stdlib + ffmpeg pipe, ~0.35 s | **pick** |
| 1 | Gaps + astats, threshold = median − 8 dB | measured levels on both test cases | same as 2; median shifts with speech density | parses ffmpeg metadata text | runner-up |
| 3 | Syllable-rate audit (audio nuclei vs transcript syllables) | full-episode window stats, never near threshold | hallucinated filler hides skips; more tuning knobs | more code | runner-up, different mechanism |

**Pick: #2.** Strongest evidence (prototype numbers on every acceptance case
plus a sensitivity sweep), simplest robust rule, threshold anchored on the
speech level rather than a fixed dB.

Note on agreement: explorers 1 and 2 converged independently (gap + relative
loudness), which is a mild confidence signal, not proof (correlated errors).

## Kept for backtracking
- **#2 weakest assumption**: p90 − 10 dB separates speech from noise in all
  future recordings. Alt: band-pass 300–3400 Hz + syllable-rate modulation,
  or silencedetect at floor + 6 dB.
- **#1** alt: floor = p5, flag gaps averaging > floor + 10 dB.
- **#3** (independent mechanism): use if a FAIL comes from noise being
  mistaken for speech, or switch the selection to #3 if gaps prove unreliable.
