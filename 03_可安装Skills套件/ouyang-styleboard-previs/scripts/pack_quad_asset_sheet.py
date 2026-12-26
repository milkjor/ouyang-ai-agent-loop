#!/usr/bin/env python3
"""Pack up to 4 visual assets (Character Turnaround, Scene, Props, Extra/FX) into a single 16:9 2x2 Reference Sheet
for single-image / first-frame video models (e.g., Kling 4.5 Preview), following Ouyang's #6170-#6175 technique.
Requires Pillow (`pip install pillow`).
"""
import argparse
import os
from PIL import Image, ImageOps


def load_fit(path: str, size: tuple[int, int]) -> Image.Image:
    if not path or not os.path.exists(path):
        return Image.new("RGB", size, (24, 26, 32))
    img = Image.open(path).convert("RGB")
    return ImageOps.pad(img, size, color=(24, 26, 32))


def main():
    parser = argparse.ArgumentParser(description="Pack 4 assets into a single 1920x1080 2x2 reference image")
    parser.add_argument("--tl", required=True, help="Top-Left image (Primary Character / Turnaround)")
    parser.add_argument("--tr", required=True, help="Top-Right image (Main Environment / Scene)")
    parser.add_argument("--bl", default="", help="Bottom-Left image (Props / Weapons)")
    parser.add_argument("--br", default="", help="Bottom-Right image (Secondary Character / FX)")
    parser.add_argument("--out", default="quad_asset_first_frame.png", help="Output PNG path")
    args = parser.parse_args()

    cell_w, cell_h = 960, 540
    canvas = Image.new("RGB", (cell_w * 2, cell_h * 2), (18, 20, 24))
    canvas.paste(load_fit(args.tl, (cell_w, cell_h)), (0, 0))
    canvas.paste(load_fit(args.tr, (cell_w, cell_h)), (cell_w, 0))
    canvas.paste(load_fit(args.bl, (cell_w, cell_h)), (0, cell_h))
    canvas.paste(load_fit(args.br, (cell_w, cell_h)), (cell_w, cell_h))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    canvas.save(args.out, format="PNG")
    print(f"[OK] Saved 2x2 asset reference sheet: {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
