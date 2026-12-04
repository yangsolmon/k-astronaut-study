#!/usr/bin/env python3
"""표지 그림 생성: NASA Blue Marble 텍스처 + CelesTrak 궤도 데이터(2026-12-02)로 계산한 실제 우주 물체 분포.

* 궤도요소(TLE)가 있는 물체(active, 주요 파쇄 구름)는 SGP4로 같은 시각의 위치를 계산.
* 나머지 궤도상 물체는 SATCAT의 원지점·근지점·경사각으로 궤도를 만들고 승교점 적경·근지점 인수·평균 근점 이각을 무작위로 둔다(통계적 표현).
"""
import csv, math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from sgp4.api import Satrec, jday

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "cover"
RE = 6378.137
rng = np.random.default_rng(7)
random.seed(7)


def load_tles():
    sats = {}
    for f in (ROOT / "data").glob("gp_*.tle"):
        lines = [l.rstrip() for l in f.read_text().splitlines() if l.strip()]
        for i in range(0, len(lines) - 2, 3):
            n, l1, l2 = lines[i], lines[i + 1], lines[i + 2]
            if l1.startswith("1 ") and l2.startswith("2 "):
                sats[int(l1[2:7])] = (n.strip(), l1, l2)
    return sats


def positions():
    tles = load_tles()
    jd, fr = jday(2026, 12, 2, 12, 0, 0)
    pts, kinds = [], []
    seen = set()
    for nid, (name, l1, l2) in tles.items():
        s = Satrec.twoline2rv(l1, l2)
        e, r, v = s.sgp4(jd, fr)
        if e == 0:
            pts.append(r); seen.add(nid)
            kinds.append("DEB" if "DEB" in name else ("RB" if "R/B" in name else "PAY"))
    rows = list(csv.DictReader(open(ROOT / "data" / "satcat.csv")))
    for r in rows:
        if r["DECAY_DATE"] or r["ORBIT_CENTER"] != "EA" or not r["APOGEE"] or not r["PERIGEE"]:
            continue
        nid = int(r["NORAD_CAT_ID"])
        if nid in seen:
            continue
        ap, pe, inc = float(r["APOGEE"]), float(r["PERIGEE"]), math.radians(float(r["INCLINATION"] or 0))
        if pe < 100 or ap > 60000:
            continue
        a = RE + (ap + pe) / 2
        e = (ap - pe) / (2 * a)
        raan, argp, M = rng.uniform(0, 2 * np.pi, 3)
        E = M
        for _ in range(8):
            E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))
        rr = a * (1 - e * math.cos(E))
        u = argp + nu
        x = rr * (math.cos(raan) * math.cos(u) - math.sin(raan) * math.sin(u) * math.cos(inc))
        y = rr * (math.sin(raan) * math.cos(u) + math.cos(raan) * math.sin(u) * math.cos(inc))
        z = rr * (math.sin(u) * math.sin(inc))
        pts.append((x, y, z))
        t = r["OBJECT_TYPE"]
        kinds.append({"DEB": "DEB", "R/B": "RB", "PAY": "PAY"}.get(t, "DEB"))
    return np.array(pts) / RE, np.array(kinds)


def render(W, H, cam_dist, look_off, fov_deg, tex, P, K, earth_rot=0.0, tilt=0.35, star_seed=3,
           elev=0.32, point_scale=1.0, sun=(-0.55, 0.45, 0.70)):
    # camera basis (camera on +z after rotation, Earth at origin)
    def rotx(a): return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    def rotz(a): return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    R = rotx(-(math.pi / 2 - elev)) @ rotz(tilt)   # world->camera
    cam = np.array([0, 0, cam_dist])
    f = 0.5 * H / math.tan(math.radians(fov_deg) / 2)
    cx, cy = W / 2 + look_off[0], H / 2 + look_off[1]

    img = np.zeros((H, W, 3), np.float32)
    # stars
    sr = np.random.default_rng(star_seed)
    n = int(W * H / 2500)
    xs, ys = sr.integers(0, W, n), sr.integers(0, H, n)
    br = sr.power(6, n) * 0.9
    img[ys, xs] += br[:, None] * np.array([0.85, 0.9, 1.0])

    # earth ray-trace
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.stack([(xx - cx) / f, -(yy - cy) / f, -np.ones_like(xx)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    b = (d @ cam)
    c = cam @ cam - 1.0
    disc = b * b - c
    hit = disc > 0
    t = -b - np.sqrt(np.where(hit, disc, 0))
    p = cam + t[..., None] * d               # camera-frame hit point
    pw = p @ R                               # to world frame (R orthonormal: world = R^T cam -> cam@R)
    lon = np.arctan2(pw[..., 1], pw[..., 0]) + earth_rot
    lat = np.arcsin(np.clip(pw[..., 2], -1, 1))
    th, tw = tex.shape[:2]
    u = ((lon / (2 * np.pi) + 0.5) % 1.0) * (tw - 1)
    v = (0.5 - lat / np.pi) * (th - 1)
    col = tex[v.astype(int).clip(0, th - 1), u.astype(int).clip(0, tw - 1)] / 255.0
    sunv = np.array(sun) / np.linalg.norm(sun)
    lam = np.clip((p * sunv).sum(-1), 0, 1)
    shade = 0.06 + 0.94 * lam ** 0.8
    earth = col * shade[..., None]
    # atmosphere rim
    ndotv = np.clip(-(p * d).sum(-1), 0, 1)
    rim = (1 - ndotv) ** 3
    earth += rim[..., None] * np.array([0.25, 0.5, 1.0]) * (0.25 + 0.75 * lam[..., None])
    img = np.where(hit[..., None], earth, img)
    # outer glow
    dist_c = np.sqrt(np.maximum(c - (c - disc), 0))
    perp = np.sqrt(np.maximum(cam @ cam - b * b, 0))   # distance of ray from center
    halo = np.exp(-np.maximum(perp - 1.0, 0) / 0.035) * (~hit)
    img += halo[..., None] * np.array([0.18, 0.42, 0.95]) * 0.9

    # points
    pc = P @ R.T                                  # world->camera
    rel = pc - cam
    z = -rel[:, 2]
    ok = z > 0.1
    sx = cx + f * rel[:, 0] / np.where(ok, z, 1)
    sy = cy - f * rel[:, 1] / np.where(ok, z, 1)
    # occlusion by Earth
    dd = rel / np.linalg.norm(rel, axis=1, keepdims=True)
    bb = dd @ cam
    disc2 = bb * bb - (cam @ cam - 1)
    tt = -bb - np.sqrt(np.where(disc2 > 0, disc2, 0))
    occl = (disc2 > 0) & (tt < np.linalg.norm(rel, axis=1)) & (tt > 0)
    vis = ok & ~occl & (sx >= 1) & (sx < W - 1) & (sy >= 1) & (sy < H - 1)
    colors = {"PAY": np.array([0.55, 0.85, 1.0]), "RB": np.array([1.0, 0.62, 0.25]), "DEB": np.array([1.0, 0.35, 0.30])}
    layer = np.zeros_like(img)
    for k, cc in colors.items():
        m = vis & (K == k)
        ix, iy = sx[m].astype(int), sy[m].astype(int)
        w = (point_scale * 1.6 * (cam_dist / z[m]) ** 1.0)[:, None]
        np.add.at(layer, (iy, ix), w * cc)
    glow = np.stack([np.array(Image.fromarray(np.clip(layer[..., i] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.0))) for i in range(3)], -1) / 255.0
    img = img + layer * 1.1 + glow * 3.2
    img = 1 - np.exp(-img * 1.25)                 # tone map
    return Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.05) * 255).astype(np.uint8))


def main():
    tex = np.array(Image.open(OUT / "bm2048.png").convert("RGB")).astype(np.float32)
    P, K = positions()
    print("물체 수:", len(P), {k: int((K == k).sum()) for k in ("PAY", "RB", "DEB")})
    W, H = 1654, 2339   # A4 @ 200 dpi
    front = render(W, H, cam_dist=3.0, look_off=(0, 820), fov_deg=58, tex=tex, P=P, K=K,
                   earth_rot=2.0, tilt=0.55, elev=0.22, point_scale=1.0)
    front.save(OUT / "front.jpg", quality=90)
    back = render(W, H, cam_dist=10.5, look_off=(0, -120), fov_deg=56, tex=tex, P=P, K=K,
                  earth_rot=-0.6, tilt=-0.9, elev=0.20, point_scale=3.0, star_seed=11, sun=(0.6, 0.3, 0.75))
    back.save(OUT / "back.jpg", quality=90)
    # 장 오프너/책등용 가로형
    wide = render(2000, 1000, cam_dist=5.0, look_off=(0, 330), fov_deg=40, tex=tex, P=P, K=K,
                  earth_rot=0.9, tilt=0.2, elev=0.5, point_scale=0.9, star_seed=5)
    wide.save(OUT / "wide.jpg", quality=88)


if __name__ == "__main__":
    main()
