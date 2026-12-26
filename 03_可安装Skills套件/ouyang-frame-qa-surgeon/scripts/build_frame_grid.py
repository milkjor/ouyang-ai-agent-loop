#!/usr/bin/env python3
"""Extract timestamped video frames and assemble them into a single low-token Contact Sheet / Sakuga Timesheet (动画律表).
Supports:
  - 1fps full-video overview (~1000 tokens per composite image, Ouyang #5253-#5255, #5537)
  - 12fps high-speed action Sakuga Timesheet for 2-3s slices (Ouyang #679-#682)
Uses `ffmpeg` from system PATH (or imageio-ffmpeg / TraceMemo unpacked ffmpeg if available).
"""
import argparse
import glob
import math
import os
import shutil
import subprocess
import tempfile
from PIL import Image, ImageDraw


def find_ffmpeg() -> str:
    p = shutil.which("ffmpeg")
    if p:
        return p
    # Fallback common paths on Windows
    candidates = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Programs\**\ffmpeg.exe"), recursive=True)
    if candidates:
        return candidates[0]
    raise RuntimeError("ffmpeg executable not found in PATH. Please install ffmpeg.")


def main():
    parser = argparse.ArgumentParser(description="Build timestamped frame grid / Sakuga timesheet from video")
    parser.add_argument("--video", required=True, help="Input video file path")
    parser.add_argument("--fps", type=float, default=1.0, help="Frames per second to sample (1 for overview, 12 for action timesheet)")
    parser.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    parser.add_argument("--duration", type=float, default=0.0, help="Duration in seconds (0 = until end)")
    parser.add_argument("--cols", type=int, default=5, help="Columns in contact sheet")
    parser.add_argument("--thumb-width", type=int, default=384, help="Width of each frame tile in pixels")
    parser.add_argument("--max-frames", type=int, default=60, help="Maximum frames to pack into one sheet")
    parser.add_argument("--out", default="frame_qa_grid.jpg", help="Output composite JPEG path")
    args = parser.parse_args()

    ffmpeg_bin = find_ffmpeg()
    with tempfile.TemporaryDirectory() as tmpdir:
        cmd = [ffmpeg_bin, "-hide_banner", "-loglevel", "error"]
        if args.start > 0:
            cmd += ["-ss", f"{args.start:.3f}"]
        if args.duration > 0:
            cmd += ["-t", f"{args.duration:.3f}"]
        cmd += [
            "-i", args.video,
            "-vf", f"fps={args.fps},scale={args.thumb_width}:-1",
            "-frames:v", str(args.max_frames),
            os.path.join(tmpdir, "frame_%04d.jpg"),
        ]
        subprocess.run(cmd, check=True)

        frame_files = sorted(glob.glob(os.path.join(tmpdir, "frame_*.jpg")))
        if not frame_files:
            raise RuntimeError("No frames extracted from video.")

        sample_im = Image.open(frame_files[0]).convert("RGB")
        tw, th = sample_im.size
        cols = max(1, min(args.cols, len(frame_files)))
        rows = math.ceil(len(frame_files) / cols)
        label_h = 22
        cell_h = th + label_h

        sheet = Image.new("RGB", (cols * tw, rows * cell_h), (15, 17, 21))
        draw = ImageDraw.Draw(sheet)

        for idx, fp in enumerate(frame_files):
            r, c = divmod(idx, cols)
            x, y = c * tw, r * cell_h
            im = Image.open(fp).convert("RGB")
            sheet.paste(im, (x, y + label_h))
            ts = args.start + (idx / args.fps)
            draw.text((x + 6, y + 4), f"#{idx+1:02d} | {ts:05.2f}s", fill=(230, 235, 245))

        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        sheet.save(args.out, format="JPEG", quality=88)
        print(f"[OK] Built {len(frame_files)}-frame QA grid ({cols}x{rows} @ {args.fps}fps): {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
