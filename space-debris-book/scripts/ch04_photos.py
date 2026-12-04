#!/usr/bin/env python3
"""제4장 사진·보고서 그림 준비 스크립트.

NASA 사진(퍼블릭 도메인)과 NASA 보고서(ODQN, NTRS) PDF 페이지를 내려받아
잘라 내고 긴 변 1600px 이하 JPEG(품질 82)로 images/ch04/ 에 저장한다.
필요: curl, pdftoppm(poppler), Pillow.  사용: python3 scripts/ch04_photos.py [작업폴더]
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch04"
OUT.mkdir(parents=True, exist_ok=True)
TMP = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
TMP.mkdir(parents=True, exist_ok=True)

NASA_IMG = "https://images-assets.nasa.gov/image/{0}/{0}~large.jpg"
ODPO = "https://orbitaldebris.jsc.nasa.gov/photo-gallery/_images/fullsize/{}.jpg"
ODQN = "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/{}.pdf"
NTRS = "https://ntrs.nasa.gov/api/citations/{0}/downloads/{0}.pdf"


def fetch(url, name):
    p = TMP / name
    if not p.exists() or p.stat().st_size == 0:
        subprocess.run(["curl", "-sL", "-o", str(p), url], check=True)
    return p


def save(im, name, crop=None, maxside=1600):
    im = im.convert("RGB")
    if crop:
        im = im.crop(crop)
    s = maxside / max(im.size)
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(OUT / name, quality=82)
    print("저장:", OUT / name, im.size)


def pdf_page(pdf, page, dpi=200):
    stem = TMP / f"{pdf.stem}_p{page}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", "-f", str(page), "-l", str(page),
                    str(pdf), str(stem)], check=True)
    return Image.open(str(stem) + ".png")


# --- NASA 사진
p = fetch(NASA_IMG.format("as07-03-1545"), "as07.jpg")
im = Image.open(p)
save(im, "opener_apollo7_sivb.jpg", crop=(0, 420, im.width, 420 + int(im.width * 0.56)))
for nid, name in [("s66-37923", "gemini9_atda.jpg"), ("KSC-07PD-0128", "delta2_second_stage.jpg"),
                  ("KSC-00padig028", "proton_launch.jpg"), ("sts082-325-034", "hst_mli_patch.jpg")]:
    save(Image.open(fetch(NASA_IMG.format(nid), nid + ".jpg")), name)
for gid, name in [("reentry-delta", "delta2_tank_georgetown.jpg"), ("reentry-delta-tank", "delta2_pressurant_seguin.jpg"),
                  ("impacts-slag", "srm_slag.jpg"), ("impacts-odc-paint-flake", "meep_paint_flake.jpg"),
                  ("impacts-sts7crack", "sts7_window_pit.jpg")]:
    save(Image.open(fetch(ODPO.format(gid), gid + ".jpg")), name)

# --- NASA 보고서 그림 (200 dpi 기준 좌표)
v17i4 = fetch(ODQN.format("ODQNv17i4"), "ODQNv17i4.pdf")
save(pdf_page(v17i4, 3), "westford_needles.jpg", crop=(889, 654, 1601, 1148))
v17i1 = fetch(ODQN.format("ODQNv17i1"), "ODQNv17i1.pdf")
save(pdf_page(v17i1, 1), "brizm_odqn.jpg", crop=(493, 1560, 1613, 1955))
v26i4 = fetch(ODQN.format("ODQNv26i4"), "ODQNv26i4.pdf")
save(pdf_page(v26i4, 8), "rb_mrd_subclass.jpg", crop=(66, 253, 1000, 864))
rc = fetch(NTRS.format("20190033947"), "20190033947.pdf")
save(pdf_page(rc, 4), "breakups_cumulative_soz.jpg", crop=(200, 813, 1480, 1773))
nak = fetch(NTRS.format("20190033494"), "20190033494.pdf")
save(pdf_page(nak, 3), "nak_husir.jpg", crop=(266, 586, 1506, 1266))
