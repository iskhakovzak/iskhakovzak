"""Renders the moving 3D pictures of the page: python render/make.py [picture ...] (all of them without a name).

Needs Blender 4.5 (in PATH or in BLENDER), an RTX graphics card, ffmpeg, Chrome, and pip install pillow playwright.
A picture takes about five minutes on an RTX 4060. Frames go to render/out. Finished pictures go to assets/3d: AVIF,
WebP for Safari, and the first frame for people who have turned motion off.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

import faces
from plan import FPS, HEADERS, HERE, SCENES

OUT, ASSETS = HERE / "out", HERE.parent / "assets/3d"
PICTURES = HEADERS | SCENES
SRGB = "scale=out_color_matrix=bt709:out_range=full,format={},setparams=range=full:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709"


def render(name):
    script = "header.py" if name in HEADERS else "scene.py"
    last = round(PICTURES[name]["long"] * FPS) - 1
    subprocess.run([os.environ.get("BLENDER", "blender"), "-b", "--factory-startup", "-P", HERE / script, "--", name, "1", "40", "0", str(last)],
                   check=True, stdout=subprocess.DEVNULL)


def corners(name):
    """White with round corners, for the transparency; drawn four times larger and made smaller, so the edge is smooth."""
    size = PICTURES[name]["size"]
    large = [4 * v for v in size]
    mask = Image.new("L", large)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, large[0] - 1, large[1] - 1), 4 * (24 if size[0] > 1000 else 27), fill=255)
    mask = mask.resize(size, Image.LANCZOS)
    mask.save(OUT / f"{name}-corners.png")
    return mask


def encode(name):
    frames, long = OUT / name, PICTURES[name]["long"]
    mask = corners(name)

    def ffmpeg(filters, rate, *options):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", frames / "%03d.png", "-loop", "1", "-framerate", str(FPS),
                        "-i", OUT / f"{name}-corners.png", "-filter_complex", filters, "-frames:v", str(round(long * rate)), *options], check=True)

    ffmpeg(f"[0:v]{SRGB.format('yuv420p')}[c];[1:v]{SRGB.format('gray')}[a]", FPS, "-map", "[c]", "-map", "[a]",
           "-c:v:0", "libsvtav1", "-preset", "4", "-crf:v:0", "40", "-svtav1-params", "tune=0",
           "-c:v:1", "libaom-av1", "-cpu-used:v:1", "8", "-crf:v:1", "20", "-loop", "0", ASSETS / f"{name}.avif")
    # smaller and with fewer frames: WebP needs more bytes than AVIF
    width = 1120 if mask.width > 1000 else 720
    ffmpeg(f"[0:v][1:v]alphamerge,fps=10,scale={width}:-2:flags=lanczos,format=yuva420p", 10,
           "-c:v", "libwebp_anim", "-quality", "36", "-compression_level", "4", "-loop", "0", ASSETS / f"{name}.webp")
    still = Image.open(frames / "000.png").convert("RGB")
    still.putalpha(mask)
    still.save(ASSETS / f"{name}-still.webp", quality=84, method=6)


def main():
    names = sys.argv[1:] or list(PICTURES)
    ASSETS.mkdir(exist_ok=True)
    for name in names:
        (OUT / name).mkdir(parents=True, exist_ok=True)
    faces.everything(names)
    for name in names:
        render(name)
        encode(name)
        print(name, *(f"{f.name} {f.stat().st_size // 1024} KB" for f in sorted(ASSETS.glob(f"{name}[.-]*")) if f.stem in (name, f"{name}-still")))


if __name__ == "__main__":
    main()
