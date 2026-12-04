#!/usr/bin/env python3
"""제2장 사진·보고서 그림 준비 스크립트.

NASA Image Library(퍼블릭 도메인), Wikimedia Commons(라이선스 캡션에 명시),
NASA ODPO 보고서(ODQN, HOOSF 16판; 퍼블릭 도메인) PDF 페이지를 내려받아
잘라내고 images/ch02/ 에 JPEG(긴 변 ≤1600 px, 품질 82)로 저장한다.

사용: python3 scripts/ch02_photos.py [작업폴더]
"""
import subprocess, sys, time, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch02"
OUT.mkdir(parents=True, exist_ok=True)
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/ch02_work")
WORK.mkdir(parents=True, exist_ok=True)
UA = "SpaceDebrisBookBuilder/1.0 (educational)"


def fetch(url, dest):
    dest = WORK / dest
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    for i in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            dest.write_bytes(urllib.request.urlopen(req, timeout=120).read())
            time.sleep(1.5)
            return dest
        except Exception as e:  # 재시도 (Commons 429 등)
            print("retry", url, e)
            time.sleep(4 + 4 * i)
    raise SystemExit("download failed: " + url)


def save(img, name, maxside=1600):
    img = img.convert("RGB")
    w, h = img.size
    s = min(1.0, maxside / max(w, h))
    if s < 1:
        img = img.resize((int(w * s), int(h * s)), Image.LANCZOS)
    img.save(OUT / name, "JPEG", quality=82, optimize=True)
    print("saved", name, img.size)


def pdfpage(pdf, page, dpi=150):
    prefix = WORK / f"{pdf.stem}_p{page}_{dpi}"
    png = Path(f"{prefix}.png")
    if not png.exists():
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page),
                        "-png", "-singlefile", str(pdf), str(prefix)], check=True)
    return Image.open(png)


def crop_frac(img, l, t, r, b):
    w, h = img.size
    return img.crop((int(l * w), int(t * h), int(r * w), int(b * h)))


NASA = "https://images-assets.nasa.gov/image/{0}/{0}~{1}.jpg"
COMMONS = "https://upload.wikimedia.org/wikipedia/commons/"

# --- NASA 사진 (퍼블릭 도메인) ---
for nid, size, name in [
    ("S32-85-029", "large", "ldef_namib.jpg"),          # 오프너: LDEF 회수(1990)
    ("s32-541-008", "large", "ldef_grapple.jpg"),       # RMS에 잡힌 LDEF
    ("41c-02-0067", "large", "ldef_deploy.jpg"),        # 1984 LDEF 배치
    ("sl4-143-4707", "large", "skylab.jpg"),            # 스카이랩(1974)
    ("jsc2010e054443", "orig", "hubble_wfpc2_crater.jpg"),
]:
    save(Image.open(fetch(NASA.format(nid, size), nid + ".jpg")), name)

# --- Wikimedia Commons ---
for path, name in [
    ("b/be/Sputnik_asm.jpg", "sputnik1.jpg"),                                   # PD (NSSDC, NASA)
    ("thumb/c/c1/Vanguard_1_satellite_%28flight_backup%29_-_Udvar-Hazy_Center.JPG/1920px-Vanguard_1_satellite_%28flight_backup%29_-_Udvar-Hazy_Center.JPG", "vanguard1.jpg"),  # PD (Daderot)
    ("thumb/3/34/Starlink_5_train_-_21st_April_2020_21-19_BST.jpg/1920px-Starlink_5_train_-_21st_April_2020_21-19_BST.jpg", "starlink_train.jpg"),  # CC BY-SA 2.0 Steve Elliott
]:
    save(Image.open(fetch(COMMONS + path, name.replace(".jpg", "_src"))), name)

# 뱅가드 1호 사진은 가로로 긴 원본에서 위성 부분만
v = Image.open(OUT / "vanguard1.jpg")
w, h = v.size
save(v.crop((int(0.22 * w), int(0.08 * h), int(0.80 * w), int(0.80 * h))), "vanguard1.jpg")

# 오프너: 스카이랩 사진을 가로로 긴 비율로 자르기
sk = Image.open(OUT / "skylab.jpg")
w, h = sk.size
save(sk.crop((0, int(0.02 * h), w, int(0.02 * h + w * 0.56))), "opener_skylab.jpg")

# --- NASA ODPO 보고서 그림 (퍼블릭 도메인) ---
ODQN = "https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/"
hoosf = fetch("https://ntrs.nasa.gov/api/citations/20220019160/downloads/HOOSF_16e_all_for_STRIVES.pdf", "hoosf16.pdf")
# HOOSF 16판 p.11(PDF 27쪽) 그림 2.0-1 연도별 파쇄 건수
save(crop_frac(pdfpage(hoosf, 27, 200), 0.155, 0.21, 0.845, 0.597), "hoosf_breakups_per_year.jpg")
# HOOSF 16판 p.23(PDF 39쪽) 그림 2.1-10 누적 파쇄 건수
save(crop_frac(pdfpage(hoosf, 39, 200), 0.12, 0.095, 0.885, 0.527), "hoosf_cumulative.jpg")
# HOOSF 16판 p.51(PDF 67쪽) 트랜싯 4A 상단 파편 구름 (가바드 도표)
save(crop_frac(pdfpage(hoosf, 67, 200), 0.14, 0.085, 0.85, 0.795), "transit4a_gabbard.jpg")

v17 = fetch(ODQN + "odqnv17i4.pdf", "odqnv17i4.pdf")
pg = pdfpage(v17, 3, 300)
save(crop_frac(pg, 0.522, 0.296, 0.943, 0.517), "westford_needles_stamp.jpg")
save(crop_frac(pg, 0.522, 0.587, 0.943, 0.835), "westford_orbit.jpg")

v13 = fetch(ODQN + "odqnv13i2.pdf", "odqnv13i2.pdf")
pg = pdfpage(v13, 3, 300)
save(crop_frac(pg, 0.592, 0.627, 0.943, 0.838), "sts126_window.jpg")

v30 = fetch(ODQN + "odqnv30i1.pdf", "odqnv30i1.pdf")
pg = pdfpage(v30, 9, 200)
save(crop_frac(pg, 0.058, 0.09, 0.812, 0.94).rotate(-90, expand=True), "odqn_monthly_2026.jpg")
