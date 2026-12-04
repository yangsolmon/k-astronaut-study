#!/usr/bin/env python3
"""제8장: NASA 공개 보고서(퍼블릭 도메인) PDF에서 그림을 잘라 images/ch08/ 에 저장.

PDF는 NTRS·NASA ODPO에서 내려받는다(이미 있으면 재사용). 잘라낼 영역은 페이지 크기 대비 비율.
사용: python3 scripts/ch08_crops.py [PDF 저장 폴더]
"""
import subprocess, sys, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch08"
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/ch08_pdfs")
OUT.mkdir(parents=True, exist_ok=True); CACHE.mkdir(parents=True, exist_ok=True)

PDFS = {
    "handbook2009.pdf": "https://ntrs.nasa.gov/api/citations/20090010053/downloads/20090010053.pdf",
    "ODQNv11i3.pdf": "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ODQNv11i3.pdf",
    "ODQNv14i1.pdf": "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ODQNv14i1.pdf",
    "ODQNv29i2.pdf": "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ODQNv29i2.pdf",
}
# (출력 파일, PDF, 쪽, (x0, y0, x1, y1) 비율)
CROPS = [
    ("hvi_debris_cloud.jpg", "handbook2009.pdf", 22, (0.11, 0.09, 0.93, 0.39)),
    ("hvi_damage_modes.jpg", "handbook2009.pdf", 56, (0.14, 0.392, 0.88, 0.80)),
    ("bumper_iss_model.jpg", "handbook2009.pdf", 28, (0.10, 0.53, 0.92, 0.822)),
    ("wstf_lgg.jpg", "handbook2009.pdf", 32, (0.24, 0.604, 0.76, 0.832)),
    ("sts115_rear.jpg", "ODQNv11i3.pdf", 3, (0.515, 0.13, 0.975, 0.39)),
    ("sts115_front.jpg", "ODQNv11i3.pdf", 3, (0.53, 0.42, 0.975, 0.70)),
    ("wfpc2_crater.jpg", "ODQNv14i1.pdf", 3, (0.33, 0.383, 0.965, 0.835)),
    ("iss_cam_history.png", "ODQNv29i2.pdf", 1, (0.495, 0.553, 0.975, 0.895)),
]


def fetch(name):
    p = CACHE / name
    if not p.exists():
        req = urllib.request.Request(PDFS[name], headers={"User-Agent": "SpaceDebrisBookBuilder/1.0 (educational)"})
        p.write_bytes(urllib.request.urlopen(req, timeout=300).read())
    return p


for out, pdf, page, (x0, y0, x1, y1) in CROPS:
    src = fetch(pdf)
    stem = CACHE / f"{src.stem}_p{page}"
    png = Path(f"{stem}.png")
    if not png.exists():
        subprocess.run(["pdftoppm", "-r", "200", "-f", str(page), "-l", str(page), "-png", "-singlefile", str(src), str(stem)], check=True)
    im = Image.open(png).convert("RGB")
    W, H = im.size
    c = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    if out.endswith(".png"):
        c.save(OUT / out, optimize=True)
    else:
        c.save(OUT / out, quality=85)
    print(out, c.size)
