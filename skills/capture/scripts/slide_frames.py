"""Grab one frame per slide from a talk video, plus contact sheets to triage them.

Scene detection looks at the whole frame, or only at `--detect-area` when given. A slide beside a
speaker inset needs the area: the slide is a small part of the frame, so its changes score too
low. Dark slides with a shared layout can score as low as 0.06 at a change, hence the low default
threshold. Each frame is taken just before the next change, so a slide that builds up in steps is
caught complete. Segments shorter than `--min` seconds are transitions and are skipped.

Frames go to <out>, saved whole and named `mm-ss.png` by when the slide appeared, which is where
the speaker starts on it. Sheets go to <out> with `_files` swapped for `_sheets`: `sheet-N.png`,
4x4 frames each, labelled with those times. Each run first clears old frames and sheets, but
keeps the overview.

`--overview` writes only `overview.png` to the sheets folder, 36 frames spread over the whole
video, plus `frame.png`, one full-size frame from the middle to measure the slide area on.

Usage: python -I slide_frames.py <video> <out_dir> [--overview] [--detect-area w:h:x:y]
       [--threshold 0.05] [--min 4]
"""

import argparse
import re
import subprocess
from pathlib import Path

# ffmpeg on Windows has no fontconfig, so drawtext needs a font file. Colons are escaped for the
# filter graph.
FONT = "fontfile='C\\:/Windows/Fonts/arial.ttf':" if Path("C:/Windows/Fonts/arial.ttf").exists() else ""


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
    if result.returncode:
        raise SystemExit(f"{args[0]} failed:\n{result.stderr[-2000:]}")
    return result


def clear(folder, pattern="*.png"):
    folder.mkdir(parents=True, exist_ok=True)
    for f in folder.glob(pattern):
        f.unlink()


def sheets(frames, folder):
    for i in range(0, len(frames), 16):
        batch = frames[i:i + 16]
        inputs, labels = [], []
        for j, frame in enumerate(batch):
            inputs += ["-i", str(frame)]
            labels.append(f"[{j}]scale=480:-2,drawtext={FONT}text='{frame.stem}':x=8:y=8:"
                          f"fontsize=28:fontcolor=yellow:box=1:boxcolor=black[v{j}]")
        cells = "".join(f"[v{j}]" for j in range(len(batch)))
        layout = "|".join(f"{(j % 4) * 480}_{(j // 4) * 300}" for j in range(len(batch)))
        graph = ";".join(labels) + f";{cells}xstack=inputs={len(batch)}:layout={layout}:fill=gray"
        if len(batch) == 1:
            graph = labels[0].replace("[v0]", "")
        run("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph,
            str(folder / f"sheet-{i // 16 + 1}.png"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("out")
    p.add_argument("--overview", action="store_true")
    p.add_argument("--detect-area", default="iw:ih:0:0")
    p.add_argument("--threshold", type=float, default=0.05)
    p.add_argument("--min", type=float, default=4.0)
    a = p.parse_args()
    out = Path(a.out)
    sheet_dir = out.with_name(out.name.removesuffix("_files") + "_sheets")

    duration = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "csv=p=0", a.video).stdout)

    if a.overview:
        sheet_dir.mkdir(parents=True, exist_ok=True)
        run("ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-vf",
            f"fps=36/{duration:.0f},scale=480:-2,tile=6x6", "-frames:v", "1",
            str(sheet_dir / "overview.png"))
        run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{duration / 2:.0f}", "-i", a.video,
            "-frames:v", "1", str(sheet_dir / "frame.png"))
        print(f"overview.png and full-size frame.png in {sheet_dir}")
        return

    clear(out)
    clear(sheet_dir, "sheet-*.png")
    log = run("ffmpeg", "-hide_banner", "-i", a.video, "-vf",
              f"fps=2,crop={a.detect_area},select='gt(scene,{a.threshold})',showinfo",
              "-f", "null", "-").stderr
    cuts = [0.0] + [float(t) for t in re.findall(r"pts_time:([\d.]+)", log)] + [duration]

    frames = []
    for start, end in zip(cuts, cuts[1:]):
        if end - start < a.min:
            continue
        frame = out / f"{int(start // 60):02d}-{int(start % 60):02d}.png"
        run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{end - 0.5:.2f}", "-i", a.video,
            "-frames:v", "1", str(frame))
        frames.append(frame)

    sheets(frames, sheet_dir)
    print(f"{len(frames)} frames in {out}, {(len(frames) + 15) // 16} sheets in {sheet_dir}")


if __name__ == "__main__":
    main()
