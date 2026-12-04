"""Turn a VTT caption file into plain text, one timestamped paragraph per ~30 s.

YouTube auto-captions roll: each cue repeats the previous line, and 10 ms cues only restate it.
For those, the last line of each real cue is kept and repeats are skipped. Hand-written captions
(no inline word timings) keep every line of each cue.

With `--frames <dir>`, each `mm-ss.png` in that folder is linked as `![](<dir name>/mm-ss.png)`
after the paragraph where its slide appeared.

Usage: python -I vtt_to_text.py <in.vtt> <out.txt> [--every 30] [--frames <dir>]
"""

import argparse
import re
from pathlib import Path

TIMING = re.compile(r"(\d+):(\d+):(\d+)\.(\d+) --> (\d+):(\d+):(\d+)\.(\d+)")
WORD_TIMING = re.compile(r"<\d+:\d+:\d+\.\d+>")
TAG = re.compile(r"<[^>]+>")
FRAME = re.compile(r"(\d+)-(\d\d)\.png")


def seconds(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def paragraphs(src, every):
    content = Path(src).read_text(encoding="utf-8")
    rolling = bool(WORD_TIMING.search(content))
    result, current, start, last = [], [], None, None
    for block in content.split("\n\n"):
        lines = block.strip().splitlines()
        # Hand-written VTT may put a cue id on the line above the timing.
        at = next((i for i, line in enumerate(lines[:2]) if TIMING.match(line)), None)
        if at is None:
            continue
        m = TIMING.match(lines[at])
        begin, end = seconds(*m.groups()[:4]), seconds(*m.groups()[4:])
        text = [t for t in (TAG.sub("", line).strip() for line in lines[at + 1:]) if t]
        if rolling:
            if end - begin < 0.05 or not text or text[-1] == last:
                continue
            text = text[-1:]
        elif not text:
            continue
        last = text[-1]
        if start is None:
            start = begin
        current += text
        if begin - start >= every:
            result.append((start, current))
            current, start = [], None
    if current:
        result.append((start, current))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("vtt")
    p.add_argument("out")
    p.add_argument("--every", type=float, default=30.0)
    p.add_argument("--frames")
    a = p.parse_args()

    paras = paragraphs(a.vtt, a.every)
    images = {i: [] for i in range(len(paras))}
    if a.frames:
        folder = Path(a.frames)
        for f in sorted(folder.glob("*.png")):
            if m := FRAME.fullmatch(f.name):
                t = int(m[1]) * 60 + int(m[2])
                i = max([i for i, (s, _) in enumerate(paras) if s <= t] or [0])
                images[i].append(f"![]({folder.name}/{f.name})")

    with open(a.out, "w", encoding="utf-8") as out:
        for i, (t, words) in enumerate(paras):
            out.write(f"[{int(t // 60):02d}:{int(t % 60):02d}] {' '.join(words)}\n\n")
            for image in images[i]:
                out.write(f"{image}\n\n")


if __name__ == "__main__":
    main()
