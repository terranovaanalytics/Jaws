#!/usr/bin/env python3
"""Check a Whisper transcript for narration it silently skipped.

    python3 tools/check_transcript.py jaws7
    python3 tools/check_transcript.py --transcript t.json --audio narration.m4a

Whisper can drop a whole stretch of speech (Jaws 7 lost 4-30 s). This decodes
the audio's loudness (ffmpeg, 0.1 s frames) and flags every word-free gap of
2 s or more (including before the first and after the last word) that is
still loud like speech. Real pauses (room noise, digital silence) stay quiet.
The speech level is measured per recording (90th percentile of frame levels),
so phone recordings at different volumes all work.

Exit 0 = OK, 1 = suspect spans (printed as "start-end s"). Stdlib + ffmpeg only.
"""
import argparse
import array
import json
import math
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RATE = 16000


def envelope(audio, hop=0.1):
    """RMS level in dB of each `hop`-second frame of the audio (mono 16 kHz)."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", audio, "-vn", "-ac", "1",
                          "-ar", str(RATE), "-f", "s16le", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    pcm = array.array("h")
    pcm.frombytes(raw[:len(raw) // 2 * 2])
    if sys.byteorder == "big":
        pcm.byteswap()
    n = int(RATE * hop)
    db = []
    for i in range(0, len(pcm) - n + 1, n):
        chunk = pcm[i:i + n]
        ms = sum(x * x for x in chunk) / n
        db.append(10 * math.log10(ms / 32768.0 ** 2) if ms > 0 else -120.0)
    return db


def find_skips(words, db, hop=0.1, pad=0.3, min_gap=2.0, min_loud=1.0, frac=0.25, below=10.0):
    """Word-free gaps (>= min_gap s) that hold speech-loud audio -> [(start, end)]."""
    if not db:
        return []
    srt = sorted(db)
    thresh = srt[int(0.9 * (len(srt) - 1))] - below      # speech level minus 10 dB
    length = len(db) * hop
    times = sorted((w["s"], w["e"]) for w in words)
    gaps, t = [], 0.0
    for s, e in times:
        if s - t >= min_gap:
            gaps.append((t, s))
        t = max(t, e)
    if length - t >= min_gap:
        gaps.append((t, length))
    out = []
    for g0, g1 in gaps:
        a, b = int(math.ceil((g0 + pad) / hop)), int((g1 - pad) / hop)
        frames = db[a:b]
        if not frames:
            continue
        loud = sum(1 for x in frames if x > thresh)
        if loud * hop >= min_loud and loud >= frac * len(frames):
            out.append((round(g0, 1), round(g1, 1)))
    return out


def check(audio, transcript):
    """transcript: the dict from audio/transcript.json -> suspect (start, end) spans."""
    return find_skips(transcript.get("words", []), envelope(audio))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("episode", nargs="?", help="episode folder under episodes/, e.g. jaws7")
    ap.add_argument("--transcript", help="transcript.json (default episodes/<ep>/audio/transcript.json)")
    ap.add_argument("--audio", help="narration audio (default episodes/<ep>/audio/narration.*)")
    a = ap.parse_args()
    tr_path, audio = a.transcript, a.audio
    if a.episode:
        adir = os.path.join(REPO, "episodes", os.path.basename(os.path.normpath(a.episode)), "audio")
        tr_path = tr_path or os.path.join(adir, "transcript.json")
        if not audio:
            found = sorted(f for f in os.listdir(adir) if f.startswith("narration.")) \
                if os.path.isdir(adir) else []
            audio = os.path.join(adir, found[0] if found else "narration.m4a")
    if not tr_path or not audio:
        ap.error("give an episode, or both --transcript and --audio")
    with open(tr_path) as fh:
        spans = check(audio, json.load(fh))
    if not spans:
        print("OK: no narration missing from the transcript")
        return 0
    print("!! transcript may be missing narration at:")
    for s, e in spans:
        print(f"{s:.1f}-{e:.1f} s")
    return 1


if __name__ == "__main__":
    sys.exit(main())
