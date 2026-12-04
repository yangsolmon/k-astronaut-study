#!/usr/bin/env python3
"""제8장: NASA Image and Video Library(퍼블릭 도메인) 사진을 내려받아 images/ch08/ 에 저장."""
import io, json, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch08"; OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "SpaceDebrisBookBuilder/1.0 (educational)"}
PHOTOS = {  # nasa_id: (출력 파일, 잘라낼 비율 박스 또는 None)
    "iss056e201248": ("opener.jpg", (0.0, 0.08, 1.0, 0.80)),
    "sts080-326-010": ("sts80_window.jpg", None),
    "sts070-309-026": ("sts70_window.jpg", None),
    "wstf0507e04048": ("wstf_hvi_test.jpg", None),
    "jsc2010e054445": ("wfpc2_inspection.jpg", None),
    "S32-85-029": ("ldef_retrieval.jpg", None),
    "s32-77-058": ("ldef_trays.jpg", None),
    "iss015e10854": ("zarya_mli.jpg", None),
}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


for nid, (name, box) in PHOTOS.items():
    items = [x["href"] for x in json.loads(get(f"https://images-api.nasa.gov/asset/{nid}"))["collection"]["items"]]
    href = next(h for suf in ("~large.jpg", "~medium.jpg", "~orig.jpg") for h in items if h.endswith(suf))
    im = Image.open(io.BytesIO(get(href.replace("http://", "https://")))).convert("RGB")
    if box:
        W, H = im.size
        im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    im.thumbnail((1600, 1600))
    im.save(OUT / name, quality=82)
    print(name, im.size)
