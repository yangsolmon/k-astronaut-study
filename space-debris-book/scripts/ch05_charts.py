#!/usr/bin/env python3
"""제5장 「주요 파쇄·충돌 사건」 그래프 생성 스크립트.

자료: data/satcat.csv (CelesTrak SATCAT, 2026-12-02), data/gp_*.tle (CelesTrak 현재 궤도요소)
출력: images/ch05/*.png
실행: python3 scripts/ch05_charts.py
"""
from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch05"
OUT.mkdir(parents=True, exist_ok=True)

for f in font_manager.findSystemFonts():
    if "NanumGothic" in f or "NanumSquare" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = ["NanumGothic", "NanumSquare_ac", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.color"] = "#dfe3e8"
plt.rcParams["grid.linewidth"] = 0.6
DPI = 200
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
MU = 398600.4418
RE = 6378.137
REF = pd.Timestamp("2026-12-02")

sat = pd.read_csv(ROOT / "data" / "satcat.csv", dtype=str)
sat["DECAY"] = pd.to_datetime(sat["DECAY_DATE"], errors="coerce")
for c in ("APOGEE", "PERIGEE", "INCLINATION", "PERIOD"):
    sat[c] = pd.to_numeric(sat[c], errors="coerce")

# (라벨, 국제식별부호 접두, 파편 이름, 사건 일자)
EVENTS = [
    ("펑윈-1C (2007)", "1999-025", "FENGYUN 1C DEB", "2007-01-11"),
    ("USA-193 (2008)", "2006-057", "USA 193 DEB", "2008-02-21"),
    ("코스모스 2251 (2009)", "1993-036", "COSMOS 2251 DEB", "2009-02-10"),
    ("이리듐 33 (2009)", "1997-051", "IRIDIUM 33 DEB", "2009-02-10"),
    ("마이크로샛-R (2019)", "2019-006", "MICROSAT-R DEB", "2019-03-27"),
    ("코스모스 1408 (2021)", "1982-092", "COSMOS 1408 DEB", "2021-11-15"),
    ("CZ-6A 상단 (2022)", "2022-151", "CZ-6A DEB", "2022-11-12"),
    ("CZ-6A 상단 (2024)", "2024-140", "CZ-6A DEB", "2024-08-06"),
    ("NOAA-16 (2015)", "2000-055", "NOAA 16 DEB", "2015-11-25"),
    ("DMSP F13 (2015)", "1995-015", "DMSP 5D-2 F13 DEB", "2015-02-03"),
    ("브리즈-M (2012)", "2012-044", "BREEZE-M DEB", "2012-10-16"),
    ("인텔샛 33e (2024)", "2016-053", "INTELSAT 33E DEB", "2024-10-19"),
]


def debris(prefix, name):
    s = sat[sat["OBJECT_ID"].str.startswith(prefix) & (sat["OBJECT_NAME"] == name)]
    return s


def stats_table():
    rows = []
    for lab, p, n, d in EVENTS:
        s = debris(p, n)
        rows.append((lab, len(s), int(s["DECAY"].isna().sum())))
    return rows


def save(fig, name):
    fig.savefig(OUT / name, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


# ---------------- TLE 읽기 ----------------
def read_tle(fname):
    L = [l.rstrip() for l in open(ROOT / "data" / fname) if l.strip()]
    out = []
    for i in range(0, len(L) - 2, 3):
        name, l1, l2 = L[i].strip(), L[i + 1], L[i + 2]
        if not (l1.startswith("1 ") and l2.startswith("2 ")):
            continue
        inc = float(l2[8:16]); raan = float(l2[17:25])
        ecc = float("0." + l2[26:33].strip())
        n = float(l2[52:63])  # rev/day
        nrad = n * 2 * math.pi / 86400
        a = (MU / nrad ** 2) ** (1 / 3)
        out.append(dict(name=name, l1=l1, l2=l2, inc=inc, raan=raan, ecc=ecc,
                        period=1440.0 / n, apo=a * (1 + ecc) - RE, per=a * (1 - ecc) - RE,
                        alt=a - RE))
    return pd.DataFrame(out)


fy = read_tle("gp_fengyun-1c-debris.tle")
ir = read_tle("gp_iridium-33-debris.tle")
co = read_tle("gp_cosmos-2251-debris.tle")
fy = fy[fy.name.str.contains("DEB")]
ir = ir[ir.name.str.contains("DEB")]
co = co[co.name.str.contains("DEB")]
print("TLE 파편 수: FY-1C", len(fy), "Iridium", len(ir), "Cosmos", len(co))


def gabbard(ax, df, title, parent=None):
    ax.scatter(df.period, df.apo, s=4, c=C2, alpha=0.6, lw=0, label="원지점 고도")
    ax.scatter(df.period, df.per, s=4, c=C3, alpha=0.6, lw=0, label="근지점 고도")
    if parent is not None:
        ax.scatter([parent[0]], [parent[1]], marker="*", s=140, c=C1, zorder=5, label="모체(사건 직전)")
    ax.set_xlabel("궤도 주기 (분)")
    ax.set_ylabel("고도 (km)")
    ax.set_title(title, fontsize=11, color=C1)
    leg = ax.legend(fontsize=8, loc="upper left", frameon=False)
    for h in leg.legend_handles:
        h.set_sizes([30])


# 1. 펑윈-1C 가바드 다이어그램
fig, ax = plt.subplots(figsize=(7.5, 4.6))
# 사건 직전 모체 궤도 865 x 845 km (NASA ODQN 11-2) -> 평균 855 km 주기
a0 = RE + 855
gabbard(ax, fy, f"펑윈-1C 파편 구름 가바드 다이어그램 (현재 궤도요소, {len(fy):,}개)",
        parent=(2 * math.pi * math.sqrt(a0 ** 3 / MU) / 60, 855))
ax.set_ylim(150, 4000)
save(fig, "gabbard_fy1c.png")

# 2. 이리듐 33 / 코스모스 2251 가바드 (2패널)
fig, axs = plt.subplots(1, 2, figsize=(8, 4.0), sharey=True)
a0 = RE + 789
p0 = 2 * math.pi * math.sqrt(a0 ** 3 / MU) / 60
gabbard(axs[0], co, f"코스모스 2251 파편 ({len(co):,}개)", parent=(p0, 789))
gabbard(axs[1], ir, f"이리듐 33 파편 ({len(ir):,}개)", parent=(p0, 789))
axs[1].set_ylabel("")
for ax in axs:
    ax.set_ylim(150, 1800)
fig.tight_layout()
save(fig, "gabbard_iridium_cosmos.png")

# 3. 고도 분포 (평균 고도 히스토그램)
fig, ax = plt.subplots(figsize=(7.5, 3.8))
bins = np.arange(200, 2000, 25)
ax.hist(fy.alt, bins=bins, histtype="stepfilled", alpha=0.55, color=C1, label=f"펑윈-1C ({len(fy):,})")
ax.hist(co.alt, bins=bins, histtype="stepfilled", alpha=0.55, color=C2, label=f"코스모스 2251 ({len(co):,})")
ax.hist(ir.alt, bins=bins, histtype="stepfilled", alpha=0.7, color=C4, label=f"이리듐 33 ({len(ir):,})")
ax.axvline(855, color=C1, ls="--", lw=0.8); ax.text(870, ax.get_ylim()[1] * 0.70, "펑윈-1C 파괴 고도(약 860 km)", fontsize=8, color=C1)
ax.axvline(789, color=C2, ls="--", lw=0.8); ax.text(775, ax.get_ylim()[1] * 0.55, "충돌 고도(약 790 km)", fontsize=8, color=C2, ha="right")
ax.set_xlabel("평균 고도 (km)"); ax.set_ylabel("물체 수 (25 km 구간)")
ax.set_xlim(250, 1800)
ax.legend(frameon=False, fontsize=9)
save(fig, "altdist_clouds.png")

# 4. 경사각-승교점적경 산점도 (궤도면의 확산)
fig, ax = plt.subplots(figsize=(7.5, 4.0))
ax.scatter(fy.raan, fy.inc, s=3, c=C1, alpha=0.5, lw=0, label="펑윈-1C")
ax.scatter(co.raan, co.inc, s=3, c=C2, alpha=0.6, lw=0, label="코스모스 2251")
ax.scatter(ir.raan, ir.inc, s=4, c=C4, alpha=0.8, lw=0, label="이리듐 33")
ax.set_xlabel("승교점 적경 RAAN (도)"); ax.set_ylabel("궤도 경사각 (도)")
ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 60))
ax.set_ylim(70, 110)
ax.legend(frameon=False, fontsize=9, markerscale=4, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12))
save(fig, "raan_inc.png")

# 5. 3차원 위치 스냅숏 (sgp4)
from sgp4.api import Satrec, jday
jd, fr = jday(2026, 12, 2, 0, 0, 0)


def positions(df):
    P = []
    for _, r in df.iterrows():
        s = Satrec.twoline2rv(r.l1, r.l2)
        e, rr, vv = s.sgp4(jd, fr)
        if e == 0:
            P.append(rr)
    return np.array(P)


Pf, Pc, Pi = positions(fy), positions(co), positions(ir)
fig = plt.figure(figsize=(8, 4.0))
for k, (el, az, ttl) in enumerate([(20, 30, "비스듬히 본 모습"), (89, 0, "북극 위에서 본 모습")]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    u, v = np.mgrid[0:2 * np.pi:40j, 0:np.pi:20j]
    ax.plot_surface(RE * np.cos(u) * np.sin(v), RE * np.sin(u) * np.sin(v), RE * np.cos(v),
                    color="#cfdcec", alpha=0.35, lw=0)
    for P, c, lab, s in [(Pf, C1, "펑윈-1C", 1.5), (Pc, C2, "코스모스 2251", 1.5), (Pi, C4, "이리듐 33", 2)]:
        ax.scatter(P[:, 0], P[:, 1], P[:, 2], s=s, c=c, label=lab, depthshade=False)
    lim = 6200
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-lim, lim)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=el, azim=az)
    ax.set_axis_off()
    ax.set_title(ttl, fontsize=10, color=C1)
    if k == 0:
        ax.legend(fontsize=8, loc="lower left", markerscale=4, frameon=False)
fig.tight_layout()
save(fig, "cloud3d.png")

# 7. 사건별 목록 등재 파편 수 vs 현재 궤도 잔존 수
rows = stats_table()
lab = [r[0] for r in rows][::-1]
cat = np.array([r[1] for r in rows])[::-1]
onb = np.array([r[2] for r in rows])[::-1]
fig, ax = plt.subplots(figsize=(7.6, 4.6))
y = np.arange(len(lab))
ax.barh(y, cat, color=C5, label="목록 등재 파편 (누적)")
ax.barh(y, onb, color=C1, label="2026-12-02 현재 궤도 잔존")
for yi, c_, o_ in zip(y, cat, onb):
    ax.text(c_ + 30, yi, f"{c_:,} / {o_:,}", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=9)
ax.set_xlabel("파편 수 (개)"); ax.set_xlim(0, 4200)
ax.grid(axis="y", visible=False)
ax.legend(frameon=False, fontsize=9, loc="lower right")
save(fig, "event_counts.png")

# 8. 잔존율 곡선 (사건 후 경과 연수)
fig, ax = plt.subplots(figsize=(7.6, 4.3))
sel = [0, 1, 2, 3, 4, 5, 6, 8]
cols = [C1, C5, C2, C4, "#7d4fa0", "#b03030", "#2e8b57", "#d4a017"]
for k, c in zip(sel, cols):
    lab_, p, n, d = EVENTS[k]
    s = debris(p, n)
    t0 = pd.Timestamp(d)
    yrs_max = (REF - t0).days / 365.25
    t = np.linspace(0, yrs_max, 400)
    dec = ((s["DECAY"] - t0).dt.days / 365.25).dropna().values
    frac = [100 * (1 - (dec <= tt).sum() / len(s)) for tt in t]
    ax.plot(t, frac, color=c, lw=1.6, label=f"{lab_}")
ax.set_xlabel("사건 후 경과 연수"); ax.set_ylabel("궤도에 남아 있는 비율 (%)")
ax.set_ylim(0, 102); ax.set_xlim(0, 20)
ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.15))
save(fig, "survival.png")

# 9. 연도별 재진입(소멸) 파편 수
fig, axs = plt.subplots(2, 2, figsize=(8, 5.2), sharex=False)
for ax, k, c in zip(axs.flat, [0, 2, 3, 5], [C1, C2, C4, "#b03030"]):
    lab_, p, n, d = EVENTS[k]
    s = debris(p, n)
    yrs = s["DECAY"].dt.year.dropna().astype(int)
    vc = yrs.value_counts().sort_index()
    ax.bar(vc.index, vc.values, color=c)
    ax.set_title(f"{lab_}: 등재 {len(s):,} · 소멸 {len(yrs):,}", fontsize=9.5, color=C1)
    ax.set_ylabel("재진입 수", fontsize=8)
    ax.tick_params(labelsize=8)
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, nbins=6))
    ax.grid(axis="x", visible=False)
fig.tight_layout()
save(fig, "decay_per_year.png")

# 10. 현재 궤도 물체의 고도 분포에서 4대 사건 파편이 차지하는 몫
on = sat[sat["DECAY"].isna() & sat["APOGEE"].notna() & (sat["ORBIT_CENTER"] == "EA")].copy()
on["alt"] = (on["APOGEE"] + on["PERIGEE"]) / 2
on = on[(on.alt > 200) & (on.alt < 2000)]
groups = {
    "펑윈-1C 파편": (on.OBJECT_ID.str.startswith("1999-025") & (on.OBJECT_NAME == "FENGYUN 1C DEB")),
    "이리듐 33·코스모스 2251 파편": ((on.OBJECT_ID.str.startswith("1997-051") & (on.OBJECT_NAME == "IRIDIUM 33 DEB")) |
                               (on.OBJECT_ID.str.startswith("1993-036") & (on.OBJECT_NAME == "COSMOS 2251 DEB"))),
    "CZ-6A 상단 파편(2022·2024)": ((on.OBJECT_ID.str.startswith("2022-151") | on.OBJECT_ID.str.startswith("2024-140")) & (on.OBJECT_NAME == "CZ-6A DEB")),
}
other = ~(groups["펑윈-1C 파편"] | groups["이리듐 33·코스모스 2251 파편"] | groups["CZ-6A 상단 파편(2022·2024)"])
bins = np.arange(200, 2001, 20)
fig, ax = plt.subplots(figsize=(7.6, 4.0))
data = [on.alt[other]] + [on.alt[m] for m in groups.values()]
labs = ["그 밖의 모든 목록 물체"] + list(groups.keys())
ax.hist(data, bins=bins, stacked=True, color=["#c9d1da", C1, C2, "#2e8b57"], label=labs)
ax.set_yscale("log")
ax.set_xlabel("평균 고도 (km)"); ax.set_ylabel("물체 수 (20 km 구간, 로그)")
ax.legend(frameon=False, fontsize=8.5)
save(fig, "share_altitude.png")
share = {k: int(m.sum()) for k, m in groups.items()}
band = on[(on.alt >= 700) & (on.alt <= 1000)]
print("on-orbit 200-2000 km:", len(on), share)
print("700-1000 km band:", len(band), "debris of 4 events:",
      int(sum(m[(on.alt >= 700) & (on.alt <= 1000)].sum() for m in groups.values())))

# 11. 인텔샛 33e 파편 (SATCAT 원지점·근지점)
s = debris("2016-053", "INTELSAT 33E DEB")
fig, ax = plt.subplots(figsize=(7.2, 3.6))
GEO = 35786
ax.scatter(s.PERIOD, s.APOGEE - GEO, s=22, c=C2, label="원지점 고도 − 35,786 km")
ax.scatter(s.PERIOD, s.PERIGEE - GEO, s=22, c=C3, marker="v", label="근지점 고도 − 35,786 km")
ax.axhline(0, color=C1, lw=0.8, ls="--"); ax.text(1480, -400, "정지궤도 고도", fontsize=8, color=C1)
ax.set_xlabel("궤도 주기 (분)"); ax.set_ylabel("정지궤도 대비 고도 차 (km)")
ax.legend(frameon=False, fontsize=8.5)
save(fig, "is33e.png")
print("IS-33E deb", len(s), "inc range", s.INCLINATION.min(), s.INCLINATION.max(),
      "apo-geo", (s.APOGEE - GEO).min(), (s.APOGEE - GEO).max(), "per-geo", (s.PERIGEE - GEO).min(), (s.PERIGEE - GEO).max())

# 12. 연표 그림
ev = [
    (1973.99, "델타 2단 폭발\n(NOAA-3 R/B)", 1.0),
    (1985.70, "P-78 솔윈드\nASAT 시험", -1.0),
    (1986.87, "아리안 1 상단\n(SPOT 1) 폭발", 2.3),
    (1996.56, "세리즈 충돌\n(첫 사고 충돌 확인)", -1.0),
    (2007.03, "펑윈-1C\nASAT 시험", 1.0),
    (2007.13, "브리즈-M\n(아랍샛 4A) 폭발", -2.3),
    (2008.14, "USA-193\n요격", -1.0),
    (2009.11, "이리듐 33·\n코스모스 2251 충돌", 2.3),
    (2012.79, "브리즈-M\n(텔콤 3) 폭발", -1.0),
    (2015.10, "DMSP F13\n배터리 폭발", 1.0),
    (2015.90, "NOAA-16\n파쇄", -2.3),
    (2019.24, "미션 샥티\n(마이크로샛-R)", 2.3),
    (2021.87, "코스모스 1408\nASAT 시험", -1.0),
    (2022.87, "CZ-6A 상단\n파쇄", 1.0),
    (2024.60, "CZ-6A 상단\n(첸판) 파쇄", -2.3),
    (2024.80, "인텔샛 33e\n파쇄(정지궤도)", 3.4),
]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.axhline(0, color=C1, lw=1.5)
for x, t, lvl in ev:
    ax.plot([x, x], [0, lvl * 0.92], color=C5, lw=0.8)
    hot = ("ASAT" in t) or ("요격" in t) or ("샥티" in t)
    ax.plot(x, 0, "o", color=C2 if hot else C1, ms=5)
    ax.text(x, lvl * 0.95, t, ha="center", va="bottom" if lvl > 0 else "top", fontsize=7,
            color=C2 if hot else "#222")
ax.set_xlim(1971, 2028); ax.set_ylim(-3.5, 4.4)
ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.grid(False)
ax.set_xticks(range(1975, 2026, 5))
save(fig, "timeline.png")
