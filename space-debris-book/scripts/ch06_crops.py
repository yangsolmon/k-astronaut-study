"""제6장: NASA ODQN(퍼블릭 도메인) PDF에서 그림을 잘라 저장.
사용: python3 ch06_crops.py <ODQN PDF가 있는 폴더>
  필요 파일: ODQNv30i1.pdf, ODQNv30i3.pdf
  (https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ODQNv30i1.pdf 등에서 내려받음)
좌표는 pdftoppm -r 200 렌더링 기준(페이지 1700x2200 px).
"""
import sys, subprocess, tempfile
from pathlib import Path
from PIL import Image
from ch06_common import OUT

src = Path(sys.argv[1])
jobs = [  # (pdf, page, box(left, top, right, bottom) @200dpi, rotate, out)
    ("ODQNv30i1.pdf", 4, (92, 282, 1512, 974), 0, "ch06_odqn_husir_alt_inc.jpg"),
    ("ODQNv30i1.pdf", 9, (100, 150, 1368, 2068), -90, "ch06_odqn_monthly_number.jpg"),
    ("ODQNv30i3.pdf", 3, (505, 278, 1602, 832), 0, "ch06_odqn_geodss_map.jpg"),
    ("ODQNv30i3.pdf", 2, (98, 1078, 840, 1632), 0, "ch06_odqn_esmcat.jpg"),
]
with tempfile.TemporaryDirectory() as td:
    for pdf, pg, box, rot, out in jobs:
        stem = Path(td) / f"{Path(pdf).stem}_{pg}"
        subprocess.run(["pdftoppm", "-r", "200", "-f", str(pg), "-l", str(pg), "-png", "-singlefile", str(src / pdf), str(stem)], check=True)
        im = Image.open(str(stem) + ".png").convert("RGB").crop(box)
        if rot:
            im = im.rotate(rot, expand=True)
        im.thumbnail((1600, 1600))
        im.save(OUT / out, quality=88)
        print("saved", out, im.size)
