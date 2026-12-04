#!/usr/bin/env python3
"""제5장: NASA ODQN(퍼블릭 도메인) PDF 페이지에서 그림 영역을 잘라 images/ch05/ 에 저장.

PDF는 https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ 에서 임시 폴더로 내려받는다.
좌표는 60 dpi 렌더링 기준 픽셀(가로 510 × 세로 660)로 지정하고 200 dpi에서 자른다.
"""
import subprocess, tempfile, urllib.request
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "images" / "ch05"
BASE = "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/"
UA = {"User-Agent": "SpaceDebrisBookBuilder/1.0 (educational)"}
DPI = 200
K = DPI / 60.0
CROPS = [
    # (출력 파일, 호, 쪽, (x0, y0, x1, y1) @60dpi)
    ("odqn_fy1c_planes.jpg", "ODQNv11i2", 2, (205, 424, 482, 597)),
    ("odqn_usa193_gabbard.jpg", "ODQNv12i2", 1, (228, 432, 488, 600)),
    ("odqn_iridium_planes.jpg", "ODQNv13i2", 1, (312, 318, 488, 438)),
    ("odqn_iridium_gabbard.jpg", "ODQNv13i2", 2, (28, 84, 308, 276)),
    ("odqn_collisions.jpg", "ODQNv13i2", 2, (172, 440, 480, 591)),
    ("odqn_microsat_gabbard.jpg", "ODQNv23i3", 2, (28, 78, 486, 348)),
    ("odqn_c1408_gabbard.jpg", "ODQNv26i1", 1, (272, 421, 478, 572)),
    ("odqn_catalog_history.jpg", "ODQNv26i1", 2, (28, 270, 482, 578)),
    ("odqn_c1408_decay.jpg", "ODQNv26i1", 3, (180, 82, 478, 281)),
    ("odqn_cz6a_gabbard.jpg", "ODQNv28i4", 1, (300, 412, 482, 552)),
    ("odqn_battery_gabbards.jpg", "ODQNv25i4", 6, (28, 362, 370, 600)),
    ("odqn_brizm_distribution.jpg", "ODQNv17i1", 2, (190, 76, 482, 312)),
]

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    cache = {}
    for name, issue, page, box in CROPS:
        pdf = td / f"{issue}.pdf"
        if not pdf.exists():
            data = urllib.request.urlopen(urllib.request.Request(BASE + issue + ".pdf", headers=UA), timeout=120).read()
            pdf.write_bytes(data)
        key = (issue, page)
        if key not in cache:
            stem = td / f"{issue}_p{page}"
            subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(page), "-l", str(page),
                            "-png", "-singlefile", str(pdf), str(stem)], check=True)
            cache[key] = Image.open(str(stem) + ".png").convert("RGB")
        im = cache[key]
        x0, y0, x1, y1 = [int(round(v * K)) for v in box]
        c = im.crop((x0, y0, x1, y1))
        c.thumbnail((1600, 1600))
        c.save(OUT / name, "JPEG", quality=88)
        print(name, c.size)
