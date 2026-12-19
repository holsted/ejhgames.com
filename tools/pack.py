"""Turn capture.py's frames into web images: uv run --with pillow tools/pack.py CAPDIR"""
import glob, os, sys
from PIL import Image
cap = sys.argv[1]; dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "shots")
for d in sorted(glob.glob(cap + "/loop-*")):
    f = [Image.open(p).convert("RGB") for p in sorted(glob.glob(d + "/*.png"))]
    f[0].save(f"{dst}/{os.path.basename(d)}.webp", save_all=True, append_images=f[1:], duration=50, loop=0, quality=55, method=4)
for p in glob.glob(cap + "/*-title.png"):
    Image.open(p).convert("RGB").save(f"{dst}/{os.path.basename(p)[:-4]}.webp", quality=86, method=6)
