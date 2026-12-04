#!/usr/bin/env python3
"""제1장 사진·보고서 그림 준비 스크립트.

원본을 내려받아(또는 --cache 폴더에 이미 받아 둔 파일을 사용해) 긴 변 1600px 이하 JPEG(품질 82)로
images/ch01/ 에 저장하고, NASA ODQN PDF의 차트 페이지를 150 dpi로 렌더링해 잘라 낸다.

사용: python3 scripts/ch01_photos.py [--cache 폴더]
필요: curl, pdftoppm(poppler), Pillow
"""
import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch01"
UA = "SpaceDebrisBookBuilder/1.0 (educational)"
ODPO = "https://orbitaldebris.jsc.nasa.gov/photo-gallery/_images/fullsize/"
NIA = "https://images-assets.nasa.gov/image/"
SVS = "https://svs.gsfc.nasa.gov/vis/a000000/a005200/a005258/"
COM = "https://upload.wikimedia.org/wikipedia/commons/thumb/"

# (저장 이름, 캐시 파일명, URL, 잘라내기 상자(비율 l,t,r,b) 또는 None)
PHOTOS = [
    ("opener.jpg", "iss051e043291.jpg", NIA + "iss051e043291/iss051e043291~large.jpg", (0, 0.08, 1, 0.92)),
    ("odpo_leo.jpg", "graphics-leo.jpg", ODPO + "graphics-leo.jpg", None),
    ("odpo_geo.jpg", "graphics-geo.jpg", ODPO + "graphics-geo.jpg", None),
    ("esa_sat_vs_debris.jpg", "esa_sat_vs_debris.jpg",
     COM + "5/55/Satellites_vs_Debris_ESA23139354.jpg/1280px-Satellites_vs_Debris_ESA23139354.jpg", None),
    ("srm_slag.jpg", "impacts-slag.jpg", ODPO + "impacts-slag.jpg", None),
    ("paint_flakes.jpg", "impacts-odc-paint-flake.jpg", ODPO + "impacts-odc-paint-flake.jpg", None),
    ("svs_cosmos_iridium.jpg", "svs_cos_ir_deb_2024.03750_print.jpg", SVS + "cos_ir_deb_2024.03750_print.jpg",
     (0.3, 0, 0.95, 1)),
    ("svs_starlink.jpg", "svs_starlink.02600_print.jpg", SVS + "starlink.02600_print.jpg", (0.05, 0, 0.7, 1)),
    ("sts7_window.jpg", "impacts-sts7crack.jpg", ODPO + "impacts-sts7crack.jpg", None),
    ("hst_antenna.jpg", "impacts-hst-antenna.jpg", ODPO + "impacts-hst-antenna.jpg", None),
    ("ldef_orbit.jpg", "impacts-ldef.jpg", ODPO + "impacts-ldef.jpg", None),
    ("ldef_panel.jpg", "impacts-ldef-panel.jpg", ODPO + "impacts-ldef-panel.jpg", None),
    ("hst_sm3a.jpg", "impacts-hst-sm3a.jpg", ODPO + "impacts-hst-sm3a.jpg", None),
    ("hst_cell_sem.jpg", "hst_cell.png",
     COM + "1/13/HST_solar_cell_impact_ESA376136.png/1280px-HST_solar_cell_impact_ESA376136.png", None),
    ("perseid.jpg", "perseid.jpg", NIA + "NHQ202108100009/NHQ202108100009~large.jpg", None),
    ("iss_reentry.jpg", "iss_reentry.jpg", NIA + "iss074e0540224/iss074e0540224~large.jpg", (0.15, 0.2, 1, 0.85)),
]

# (저장 이름, PDF URL, 쪽, 잘라내기 상자(150 dpi 픽셀), 회전)
ODQN = "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/"
CROPS = [
    ("odqn_number.png", ODQN + "ODQNv30i1.pdf", 9, (72, 150, 1032, 1558), -90),
    ("odqn_mass.png", ODQN + "ODQNv30i3.pdf", 8, (72, 150, 1032, 1558), -90),
    ("odqn_effective.png", ODQN + "ODQNv30i3.pdf", 9, (72, 150, 1032, 1558), -90),
]


def fetch(url, dest):
    subprocess.run(["curl", "-sL", "-m", "180", "-A", UA, url, "-o", str(dest)], check=True)


def save_jpg(src, dest, box):
    im = Image.open(src).convert("RGB")
    if box:
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    im.thumbnail((1600, 1600), Image.LANCZOS)
    im.save(dest, "JPEG", quality=82, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    cache = Path(a.cache) if a.cache else tmp
    for name, cname, url, box in PHOTOS:
        src = cache / cname
        if not src.exists():
            fetch(url, src)
        save_jpg(src, OUT / name, box)
        print("saved", name)
    for name, url, page, box, rot in CROPS:
        pdf = cache / Path(url).name
        if not pdf.exists():
            fetch(url, pdf)
        stem = tmp / f"p{page}_{pdf.stem}"
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(page), "-l", str(page), "-png", "-singlefile",
                        str(pdf), str(stem)], check=True)
        im = Image.open(str(stem) + ".png").convert("RGB").crop(box).rotate(rot, expand=True)
        im.save(OUT / name, optimize=True)
        print("saved", name, im.size)


if __name__ == "__main__":
    main()
