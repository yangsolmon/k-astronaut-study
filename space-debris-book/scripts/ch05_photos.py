#!/usr/bin/env python3
"""제5장 사진 내려받기·축소 (NASA 퍼블릭 도메인, Wikimedia Commons)."""
import io, time, urllib.request
from pathlib import Path
from PIL import Image
OUT = Path(__file__).resolve().parent.parent / "images" / "ch05"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "SpaceDebrisBookBuilder/1.0 (educational)"}
PHOTOS = {
    # NASA (퍼블릭 도메인)
    "opener.jpg": "https://images-assets.nasa.gov/image/iss066e080432/iss066e080432~large.jpg",
    "exp66_crew.jpg": "https://images-assets.nasa.gov/image/iss066e077280/iss066e077280~large.jpg",
    "soyuz_ms19.jpg": "https://images-assets.nasa.gov/image/iss066e010716/iss066e010716~large.jpg",
    # Wikimedia Commons
    "iridium_nasm.jpg": "https://upload.wikimedia.org/wikipedia/commons/b/b6/Iridium_Satellite.jpg",  # Cliff, CC BY 2.0
    "usa193_intercept.jpg": "https://upload.wikimedia.org/wikipedia/commons/9/9c/USA_193_explodes_following_SM-3_interception-20080220.jpg",  # U.S. DoD, PD
    "briz_m_model.jpg": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1f/Maquettes_%C3%A9tages_Briz_M_et_KM.jpg/1280px-Maquettes_%C3%A9tages_Briz_M_et_KM.jpg",  # Pline, CC BY-SA 4.0
}
import sys
only = set(sys.argv[1:])
for name, url in PHOTOS.items():
    if only and name not in only:
        continue
    data = None
    for i in range(8):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
            break
        except Exception as e:
            print("retry", name, e); time.sleep(10 * (i + 1))
    if data is None:
        print("FAILED", name); continue
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((1600, 1600))
    im.save(OUT / name, "JPEG", quality=82)
    print(name, im.size)
    time.sleep(8)
