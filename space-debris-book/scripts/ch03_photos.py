"""제3장 사진·보고서 그림 준비 (내려받기 → 자르기/축소 → images/ch03/).

* NASA 사진(퍼블릭 도메인): images-assets.nasa.gov, science.nasa.gov
* NASA ODPO Orbital Debris Quarterly News(퍼블릭 도메인) 페이지를 pdftoppm -r 200 으로 렌더링해 그림 영역을 자름.
사용: python3 scripts/ch03_photos.py [작업폴더]
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "images" / "ch03"
OUT.mkdir(parents=True, exist_ok=True)
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
WORK.mkdir(parents=True, exist_ok=True)

PHOTOS = {
    "opener_aurora.jpg": "https://images-assets.nasa.gov/image/iss066e146457/iss066e146457~large.jpg",
    "airglow_iss073.jpg": "https://images-assets.nasa.gov/image/iss073e0824860/iss073e0824860~large.jpg",
    "progress91_reboost.jpg": "https://images-assets.nasa.gov/image/iss073e0429326/iss073e0429326~large.jpg",
    "sdo_min_max.jpg": "https://science.nasa.gov/wp-content/uploads/2024/10/002-sunspot-comparisonaug.png",
    "swpc_sunspot_cycles.jpg": "https://science.nasa.gov/wp-content/uploads/2024/10/003-solar-cycle-all-e1728685904513.jpg",
}

# (pdf 이름, 쪽, [(출력파일, (x0,y0,x1,y1) @200dpi)])
ODQN = [
    ("odqnv11i2.pdf", 2, [("odqn2007_gabbard.png", (613, 690, 1600, 1360)),
                          ("odqn2007_planes_1month.jpg", (613, 1424, 1600, 2032))]),
    ("odqnv11i3.pdf", 2, [("odqn2007_planes_6month.jpg", (140, 390, 860, 1050))]),   # 300dpi 렌더 기준 (아래 참조)
    ("odqnv28i2.pdf", 2, [("odqn2024_f107.png", (99, 1248, 1002, 1956))]),
    ("odqnv28i2.pdf", 3, [("odqn2024_c1408_remaining.png", (686, 496, 1602, 1145))]),
    ("odqnv29i2.pdf", 1, [("odqn2025_iss_pdam.png", (806, 1220, 1603, 1914))]),
]
DPI = {"odqnv11i3.pdf": 300}


def fetch(url, dest):
    if not dest.exists():
        subprocess.run(["curl", "-s", "-L", "-m", "300", "-o", str(dest), url], check=True)
    return dest


def save_img(im, name):
    im = im.convert("RGB")
    im.thumbnail((1600, 1600))
    if name.endswith(".jpg"):
        im.save(OUT / name, quality=82)
    else:
        im.save(OUT / name, optimize=True)
    print("saved", OUT / name, im.size)


for name, url in PHOTOS.items():
    src = fetch(url, WORK / ("raw_" + name.replace(".jpg", Path(url).suffix)))
    im = Image.open(src)
    if name == "opener_aurora.jpg":
        w, h = im.size                       # 오프너용 가로형 (약 2:1)
        im = im.crop((0, int(h*0.08), w, int(h*0.08) + int(w/2.0)))
    save_img(im, name)

for pdf, page, crops in ODQN:
    src = fetch("https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/" + pdf, WORK / pdf)
    dpi = DPI.get(pdf, 200)
    stem = WORK / f"{pdf[:-4]}_p{page}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", "-png", str(src), str(stem)], check=True)
    pg = Image.open(str(stem) + ".png")
    for name, box in crops:
        save_img(pg.crop(box), name)
