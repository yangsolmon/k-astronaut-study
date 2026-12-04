#!/usr/bin/env python3
"""제9장 사진·보고서 그림 준비 스크립트.

사용: python3 scripts/ch09_photos.py <다운로드 폴더>
다운로드 폴더에는 아래 원본이 있어야 한다(출처는 각 항목 주석 참조).
  NASA Image and Video Library (images-api.nasa.gov, 퍼블릭 도메인):
    sl4-143-4707.jpg, KSC-03pd0390.jpg, sts071-744-030.jpg, iss064e041512.jpg,
    iss033e009232.jpg, PIA03668.jpg, iss066e081311.jpg
  NASA ODPO 사진 갤러리(orbitaldebris.jsc.nasa.gov/photo-gallery):
    delta_tank.jpg (reentry-delta.jpg), delta_sphere.jpg (reentry-delta-tank.jpg)
  NASA ODPO ODQN PDF를 pdftoppm -r 150 으로 렌더링한 페이지:
    h15-01.png (ODQN v15 i4 p.1), h29-04.png (ODQN v29 i2 p.4)
"""
import sys
from pathlib import Path
from PIL import Image

src = Path(sys.argv[1])
out = Path(__file__).resolve().parent.parent / "images" / "ch09"
out.mkdir(parents=True, exist_ok=True)


def save(im, name, maxside=1600):
    im = im.convert("RGB")
    im.thumbnail((maxside, maxside))
    im.save(out / name, "JPEG", quality=82)
    print(name, im.size)


photos = {
    "sl4-143-4707.jpg": "opener_skylab.jpg",
    "KSC-03pd0390.jpg": "columbia_debris.jpg",
    "sts071-744-030.jpg": "mir.jpg",
    "iss064e041512.jpg": "iss_pallet.jpg",
    "iss033e009232.jpg": "atv3_reentry.jpg",
    "PIA03668.jpg": "stardust_fireball.jpg",
    "iss066e081311.jpg": "iss_2021.jpg",
    "delta_tank.jpg": "delta2_tank.jpg",
    "delta_sphere.jpg": "delta2_sphere.jpg",
}
for a, b in photos.items():
    im = Image.open(src / a)
    if b == "opener_skylab.jpg":       # 가로로 긴 오프너용으로 위아래를 조금 자름
        W, H = im.size
        im = im.crop((0, int(H * 0.12), W, int(H * 0.88)))
    save(im, b)

# ODQN 보고서 그림 잘라내기 (페이지 비율 좌표)
im = Image.open(src / "h15-01.png"); W, H = im.size
save(im.crop((int(.312 * W), int(.565 * H), int(.975 * W), int(.905 * H))), "odqn_uars_orbit.jpg")
im = Image.open(src / "h29-04.png"); W, H = im.size
save(im.crop((int(.02 * W), int(.565 * H), int(.64 * W), int(.838 * H))), "odqn_dragon_trunk.jpg")
