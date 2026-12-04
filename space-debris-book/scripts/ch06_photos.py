"""제6장 사진 처리: 내려받은 원본(스크래치 폴더)을 긴 변 1600 px 이하, JPEG q82로 저장한다.
사용법: python3 scripts/ch06_photos.py <원본 폴더>
원본 출처(모두 퍼블릭 도메인 또는 CC0/CC BY-SA, 본문 src-note에 표기):
  pano2.jpg      Commons "The Mighty Watchful Eye- Space Force Team Operates and Maintains Upgraded GEODSS System (9863594).jpg" (USSF/Dave Grim, PD)
  geodss_dg.jpg  Commons "GEODSS Diego Garcia 2006-05-01.jpg" (USAF, PD)
  goldstone.jpg  NASA/JPL-Caltech PIA26150 (PD)
  eglin_c6.jpg   Commons "2008 Eglin AFB Site C-6 phased array building.jpg" (USAF, PD)
  haystack.jpg   Commons "Haystack Radio Telescope - Haystack Observatory - DSC04026.JPG" (Daderot, CC0)
  odpo_modest-telescope.png  NASA ODPO 웹(Optical Measurements), Credit: NASA ODPO
  tira.jpg       Commons "Radome Wachtberg.jpeg" (Gunther, CC BY-SA 3.0) - 있을 때만
"""
import sys, os
from PIL import Image
SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', 'images', 'ch06')
JOBS = [
    ('pano2.jpg', 'ch06_opener_geodss.jpg', None),
    ('geodss_dg.jpg', 'ch06_photo_geodss_dg.jpg', None),
    ('goldstone.jpg', 'ch06_photo_goldstone.jpg', None),
    ('eglin_c6.jpg', 'ch06_photo_eglin.jpg', None),
    ('haystack.jpg', 'ch06_photo_haystack.jpg', None),
    ('odpo_modest-telescope.png', 'ch06_photo_modest.jpg', None),
    ('tira.jpg', 'ch06_photo_tira.jpg', (0, 330, 1920, 1300)),
]
for src, dst, box in JOBS:
    p = os.path.join(SRC, src)
    try:
        im = Image.open(p)
    except Exception as e:
        print('skip', src, e); continue
    im = im.convert('RGB')
    if box: im = im.crop(box)
    im.thumbnail((1600, 1600), Image.LANCZOS)
    im.save(os.path.join(OUT, dst), 'JPEG', quality=82, optimize=True)
    print('saved', dst, im.size)
