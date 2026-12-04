#!/usr/bin/env python3
"""제11장 사진·보고서 그림 준비 스크립트.

사용: python3 -I scripts/ch11_photos.py <다운로드 폴더>
다운로드 폴더에는 NASA Image and Video Library(images-assets.nasa.gov, 퍼블릭 도메인)의
아래 원본(…~large.jpg)이 있어야 한다.
  iss056e025305.jpg, iss056e025387.jpg, iss056e025423.jpg   (RemoveDEBRIS, 2018년 6월)
  GSFC_20240828_OSAM1_054511.jpg                             (OSAM-1, 2024년 8월)
  iss072e593737.jpg                                          (Astrobee 도마뱀 접착 그리퍼, 2025년 2월)
ODQN 15권 2호(2011년 4월) PDF는 orbitaldebris.jsc.nasa.gov 에서 임시 폴더로 내려받아
150 dpi로 렌더링한 뒤 그림 영역을 잘라낸다(퍼블릭 도메인).
"""
import subprocess, sys, tempfile, urllib.request
from pathlib import Path
from PIL import Image

src = Path(sys.argv[1])
out = Path(__file__).resolve().parent.parent / "images" / "ch11"
out.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "SpaceDebrisBookBuilder/1.0 (educational)"}


def save(im, name, maxside=1600, q=82):
    im = im.convert("RGB")
    im.thumbnail((maxside, maxside))
    im.save(out / name, "JPEG", quality=q)
    print(name, im.size)


photos = {
    "iss056e025305.jpg": "removedebris_deploy.jpg",
    "iss056e025387.jpg": "removedebris_free1.jpg",
    "iss056e025423.jpg": "removedebris_free2.jpg",
    "GSFC_20240828_OSAM1_054511.jpg": "osam1.jpg",
    "iss072e593737.jpg": "astrobee_gecko.jpg",
}
for a, b in photos.items():
    save(Image.open(src / a), b)

# ODQN v15i2 그림 (150 dpi 렌더링 기준 픽셀 좌표)
CROPS = [
    ("odqn_mass_leo.jpg", 4, (62, 945, 808, 1470)),
    ("odqn_adr_projection.jpg", 5, (470, 212, 1192, 712)),
    ("odqn_top500.jpg", 6, (75, 358, 805, 838)),
]
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pdf = td / "ODQNv15i2.pdf"
    url = "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ODQNv15i2.pdf"
    pdf.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read())
    for name, page, box in CROPS:
        stem = td / f"p{page}"
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(page), "-l", str(page),
                        "-png", "-singlefile", str(pdf), str(stem)], check=True)
        save(Image.open(str(stem) + ".png").crop(box), name, q=88)
