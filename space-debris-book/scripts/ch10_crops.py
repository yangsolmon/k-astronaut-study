"""제10장 사진·보고서 그림 준비 스크립트.

* NASA ODQN(퍼블릭 도메인) PDF 페이지를 300 dpi로 렌더링해 그림 부분을 잘라낸다.
* NASA 사진(퍼블릭 도메인)을 오프너/본문용으로 자르고 긴 변 1600px JPEG(품질 82)로 저장한다.
사용법: python3 scripts/ch10_crops.py <원본 폴더>
  원본 폴더에는 ODQNv16i4.pdf, ODQNv26i1.pdf
  (https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ 에서 내려받음)와
  iss064e005231.jpg, NHQ202108250017.jpg, iss074e0149548.jpg
  (https://images.nasa.gov 에서 내려받음)가 있어야 한다.
"""
import os, subprocess, sys, tempfile
from PIL import Image

SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'ch10')
os.makedirs(OUT, exist_ok=True)


def render(pdf, page, dpi=300):
    tmp = tempfile.mkdtemp()
    base = os.path.join(tmp, 'p')
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page),
                    '-png', pdf, base], check=True)
    f = [x for x in os.listdir(tmp) if x.endswith('.png')][0]
    return Image.open(os.path.join(tmp, f)).convert('RGB')


def crop150(img, box):
    """150 dpi 기준 좌표를 300 dpi 이미지에 적용."""
    return img.crop(tuple(2 * v for v in box))


def save_jpg(img, name, longest=1600):
    w, h = img.size
    s = min(1.0, longest / max(w, h))
    if s < 1:
        img = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
    img.save(os.path.join(OUT, name), quality=82, optimize=True)
    print(name, img.size)


def save_png(img, name):
    img.save(os.path.join(OUT, name), optimize=True)
    print(name, img.size)


# ODQN 16-4 p.5 그림 1: LEGEND 폐기 준수율 시나리오 (Liou 2012)
p = render(os.path.join(SRC, 'ODQNv16i4.pdf'), 5)
save_png(crop150(p, (455, 205, 1200, 705)), 'odqn_pmd_legend.png')

# ODQN 26-1 p.1 그림 2: 코스모스 1408 파편 가바드 다이어그램
p = render(os.path.join(SRC, 'ODQNv26i1.pdf'), 1)
save_png(crop150(p, (695, 1048, 1205, 1430)), 'odqn_cosmos1408_gabbard.png')

# 오프너: ISS에서 본 빈의 야경(2020-11-21), 가로로 긴 비율로 자름
im = Image.open(os.path.join(SRC, 'iss064e005231.jpg')).convert('RGB')
w, h = im.size
nh = round(w / 2.2)
top = (h - nh) // 2
save_jpg(im.crop((0, top, w, top + nh)), 'opener.jpg')

# 본문 사진
save_jpg(Image.open(os.path.join(SRC, 'NHQ202108250017.jpg')).convert('RGB'), 'dipippo_nelson_2021.jpg', 1400)
save_jpg(Image.open(os.path.join(SRC, 'iss074e0149548.jpg')).convert('RGB'), 'vienna_bratislava_iss_2026.jpg', 1400)
