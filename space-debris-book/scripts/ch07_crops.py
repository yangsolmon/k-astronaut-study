#!/usr/bin/env python3
"""제7장: NASA ODPO 문서(퍼블릭 도메인)의 그림을 잘라 images/ch07/ 에 저장.
입력 PDF는 https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ 에서 내려받아
SRC 디렉터리에 둔다. 페이지는 pdftoppm -r 150 으로 렌더링한다."""
import subprocess, sys, os
from pathlib import Path
from PIL import Image, ImageChops

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/odqn")
OUT = Path(__file__).resolve().parent.parent / "images" / "ch07"
OUT.mkdir(parents=True, exist_ok=True)

def page(pdf, n):
    stem = f"/tmp/ch07_{pdf}_{n}"
    subprocess.run(["pdftoppm", "-r", "150", "-f", str(n), "-l", str(n), "-png", "-singlefile",
                    str(SRC / f"{pdf}.pdf"), stem], check=True)
    return Image.open(stem + ".png").convert("RGB")

def trim(im, pad=8):
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda p: 255 if p > 25 else 0)
    box = diff.getbbox()
    if not box:
        return im
    l, t, r, b = box
    return im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))

# (출력 파일, PDF, 쪽, 자르기 상자(150 dpi 픽셀))
JOBS = [
    ("odqn_legend2006.png", "ODQNv10i2", 1, (382, 1000, 1205, 1520)),
    ("odqn_legend2009_nfl.png", "ODQNv14i1", 8, (8, 326, 800, 838)),
    ("odqn_legend2009_coll.png", "ODQNv14i1", 8, (8, 950, 822, 1492)),
    ("odqn_ordem32_size.png", "ODQNv26i2", 3, (446, 206, 1196, 786)),
    ("odqn_ordem32_time.png", "ODQNv26i2", 3, (446, 868, 1196, 1446)),
    ("odqn_adr2008.png", "ODQNv12i4", 6, (72, 452, 812, 952)),
]

if __name__ == "__main__":
    import json
    boxes = json.loads(os.environ.get("CH07_BOXES", "{}"))
    for name, pdf, n, box in JOBS:
        box = tuple(boxes.get(name, box)) if boxes.get(name, box) else None
        if box is None:
            continue
        im = trim(page(pdf, n).crop(box))
        im.save(OUT / name)
        print(name, im.size)
