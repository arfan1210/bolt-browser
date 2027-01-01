#!/usr/bin/env python3
"""beta80 THE SIZE DIET (PNGs) — the arena visual assets vs the 3,000,000 B law.

The arena's launcher/brand artwork shipped as 512px nodpi sources (58-186 KB
each) + gradient-rich 192px mipmap PNGs (40-93 KB each) — the APK landed at
3.42 MB. The diet, in law order (the task's own diet list):

1. ic_launcher_ai_fg.png — a byte-identical duplicate of ic_brand_bolt.png
   (md5 be078cc6... both) referenced NOWHERE in java/res (grep-clean).
   Deleted as pure dead weight (recoverable by name from the identical twin).
2. The nodpi brand art (bolt/frost/neon/pika/wizard, 512x512 RGBA) is
   displayed at <=62dp (<=186 px at xxxhdpi): downscaled to 192px LANCZOS
   and quantized to an adaptive 256-color palette with alpha (FASTOCTREE).
3. Every mipmap ic_launcher* PNG across all densities quantized to an
   adaptive 256-color palette (RGBA-aware), re-saved optimized. Dimensions
   untouched (density law intact — Android scales what it needs).

The vector drawables, adaptive-icon XMLs and the fonts' OFL files are not
touched. Idempotent: quantizing an already-palette PNG re-encodes it.
"""
import sys
from pathlib import Path
from PIL import Image

RES = Path(__file__).resolve().parents[1] / "app/src/main/res"
NODPI = RES / "drawable-nodpi"

# 1. the byte-identical duplicate (verify before deleting)
AI_FG = NODPI / "ic_launcher_ai_fg.png"
BOLT = NODPI / "ic_brand_bolt.png"
import hashlib
def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()
if AI_FG.is_file():
    assert md5(AI_FG) == md5(BOLT), "ai_fg is no longer a byte-identical twin — abort"
    AI_FG.unlink()
    print("dropped ic_launcher_ai_fg.png (byte-identical twin of ic_brand_bolt.png)")

def quantize_png(path: Path, max_w: int | None = None) -> tuple[int, int]:
    before = path.stat().st_size
    im = Image.open(path)
    if max_w is not None and im.width > max_w:
        h = round(im.height * max_w / im.width)
        im = im.resize((max_w, h), Image.LANCZOS)
    if im.mode not in ("P",):
        # FASTOCTREE preserves alpha for RGBA sources; palette size 256
        im = im.convert("RGBA").quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    im.save(path, format="PNG", optimize=True)
    return before, path.stat().st_size

total_before = total_after = 0

# 2. the nodpi brand art — downscale + quantize
for name in ("ic_brand_bolt.png", "ic_brand_frost.png", "ic_brand_neon.png",
             "ic_brand_pika.png", "ic_brand_wizard.png"):
    b, a = quantize_png(NODPI / name, max_w=192)
    total_before += b
    total_after += a
    print(f"nodpi/{name}: {b:,} -> {a:,} B")

# 3. every launcher PNG across densities — quantize (dimensions untouched)
for d in sorted(RES.glob("mipmap-*dpi")):
    for png in sorted(d.glob("ic_launcher*.png")):
        b, a = quantize_png(png)
        total_before += b
        total_after += a
        print(f"{d.name}/{png.name}: {b:,} -> {a:,} B")

print(f"TOTAL: {total_before:,} -> {total_after:,} B (saved {total_before - total_after:,} B)")
assert total_after < total_before * 0.5, "the PNG diet must halve the set"
print("png diet GREEN")
