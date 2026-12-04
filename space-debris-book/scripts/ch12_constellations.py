#!/usr/bin/env python3
"""제12장 그래프: 메가 컨스텔레이션 관련 (자료: data/satcat.csv, data/gp_active.tle; 2026-12-02 기준).

실행: python3 scripts/ch12_constellations.py  (책 루트에서)
출력: images/ch12/*.png
"""
import re
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch12"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = ["NanumGothic", "Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"

sat = pd.read_csv(ROOT / "data" / "satcat.csv")
sat["LD"] = pd.to_datetime(sat.LAUNCH_DATE, errors="coerce")
sat["DD"] = pd.to_datetime(sat.DECAY_DATE, errors="coerce")
sat["ALT"] = (sat.APOGEE + sat.PERIGEE) / 2


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def prefix(p):
    return sat[sat.OBJECT_NAME.str.startswith(p, na=False) & (sat.OBJECT_TYPE == "PAY")]


star = prefix("STARLINK")

# 1. Starlink 궤도 껍질: 평균고도-경사각 산점도 (궤도상 물체)
on = star[star.DD.isna() & star.ALT.notna()]
fig, ax = plt.subplots(figsize=(7.5, 4.6))
yr = on.LD.dt.year
cmap = plt.get_cmap("viridis")
years = sorted(yr.unique())
for i, y in enumerate(years):
    s = on[yr == y]
    ax.scatter(s.INCLINATION, s.ALT, s=5, alpha=0.6, color=cmap(i / max(1, len(years) - 1)), label=f"{y}년 발사 ({len(s):,})")
ax.set_xlabel("궤도 경사각 (도)")
ax.set_ylabel("평균 고도 (km) = (원지점+근지점)/2")
ax.set_ylim(150, 650)
ax.set_xlim(30, 100)
for inc, txt in [(30.5, "약 30°"), (43, "43°"), (53.1, "53°"), (70, "70°"), (97.6, "약 97.6°\n(태양동기)")]:
    ax.text(inc, 625, txt, ha="center", va="top", fontsize=8.5, color=C1)
ax.legend(fontsize=7.5, markerscale=3, loc="lower left", ncol=2, frameon=False)
ax.set_title(f"궤도상 스타링크 위성 {len(on):,}기의 고도·경사각 분포", fontsize=11)
ax.grid(alpha=0.25)
save(fig, "starlink_shells.png")

# 2. 스타링크 누적 발사 수, 궤도상 수, 재진입 누적 수 (월별)
months = pd.period_range("2019-05", "2026-11", freq="M")
lm = star.LD.dt.to_period("M").value_counts().reindex(months, fill_value=0).cumsum()
dm = star.DD.dt.to_period("M").value_counts().reindex(months, fill_value=0).cumsum()
x = months.to_timestamp()
fig, ax = plt.subplots(figsize=(7.5, 4.0))
ax.plot(x, lm.values, color=C1, lw=2, label="누적 발사(목록 등재)")
ax.plot(x, (lm - dm).values, color=C3, lw=2, ls="--", label="궤도상 잔존")
ax.fill_between(x, 0, dm.values, color=C2, alpha=0.35, label="누적 재진입")
ax.set_ylabel("위성 수 (기)")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
ax.legend(frameon=False, loc="upper left")
ax.grid(alpha=0.25)
ax.text(x[-1], lm.values[-1], f" {lm.values[-1]:,}", va="center", fontsize=8.5, color=C1)
ax.text(x[-1], (lm - dm).values[-1], f" {(lm - dm).values[-1]:,}", va="center", fontsize=8.5, color=C3)
ax.text(x[-1], dm.values[-1], f" {dm.values[-1]:,}", va="center", fontsize=8.5, color=C2)
ax.set_title("스타링크 위성의 누적 발사·궤도상 잔존·재진입 (2019년 5월~2026년 11월)", fontsize=11)
save(fig, "starlink_cumulative.png")

# 3. 연도별 스타링크 재진입 수
dy = star.DD.dt.year.value_counts().sort_index()
fig, ax = plt.subplots(figsize=(7.0, 3.3))
ax.bar(dy.index.astype(int).astype(str), dy.values, color=C2)
for i, v in enumerate(dy.values):
    ax.text(i, v + 10, f"{v:,}", ha="center", fontsize=8.5)
ax.set_ylabel("재진입 위성 수 (기)")
ax.set_xlabel("재진입 연도 (2026년은 12월 2일까지)")
ax.set_title("연도별 스타링크 위성 재진입 수", fontsize=11)
ax.grid(axis="y", alpha=0.25)
save(fig, "starlink_reentries.png")

# 4. 운용 중 위성의 운영자/컨스텔레이션 구성 (gp_active.tle 이름 기준)
names = [l.strip() for i, l in enumerate(open(ROOT / "data" / "gp_active.tle")) if i % 3 == 0]
groups = Counter()
for n in names:
    if n.startswith("STARLINK"):
        groups["스타링크(SpaceX)"] += 1
    elif n.startswith("ONEWEB"):
        groups["원웹(Eutelsat OneWeb)"] += 1
    elif n.startswith("KUIPER"):
        groups["카이퍼(Amazon)"] += 1
    elif n.startswith("QIANFAN"):
        groups["첸판(千帆)"] += 1
    elif n.startswith("HULIANWANG DIGUI"):
        groups["궈왕(国网)"] += 1
    else:
        groups["그 밖의 모든 위성"] += 1
total = sum(groups.values())
order = ["스타링크(SpaceX)", "원웹(Eutelsat OneWeb)", "카이퍼(Amazon)", "첸판(千帆)", "궈왕(国网)", "그 밖의 모든 위성"]
vals = [groups[k] for k in order]
fig, ax = plt.subplots(figsize=(7.5, 3.4))
cols = [C1, C3, C2, "#a33b3b", "#d9a441", C5]
yy = np.arange(len(order))[::-1]
ax.barh(yy, vals, color=cols)
for y, v in zip(yy, vals):
    ax.text(v + 120, y, f"{v:,}기 ({v / total * 100:.1f}%)", va="center", fontsize=9)
ax.set_yticks(yy)
ax.set_yticklabels(order)
ax.set_xlim(0, max(vals) * 1.25)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
ax.set_xlabel(f"궤도요소가 공개된 운용 위성 수 (총 {total:,}기)")
ax.grid(axis="x", alpha=0.25)
ax.set_title("운용 중인 위성의 컨스텔레이션별 구성 (2026년 12월 초)", fontsize=11)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
save(fig, "active_by_constellation.png")
print(dict(groups), total)

# 5. 운용 위성 고도 분포 (2,000 km 이하, 10 km 간격): 스타링크 vs 기타
pay = sat[(sat.OBJECT_TYPE == "PAY") & sat.DD.isna() & sat.OPS_STATUS_CODE.isin(["+", "P", "B", "S", "X"]) & (sat.ALT < 1400)]
isS = pay.OBJECT_NAME.str.startswith("STARLINK")
bins = np.arange(150, 1410, 10)
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.hist([pay[isS].ALT, pay[~isS].ALT], bins=bins, stacked=True, color=[C1, C2], label=["스타링크", "그 밖의 운용 위성"])
ax.set_xlabel("평균 고도 (km)")
ax.set_ylabel("위성 수 (10 km 구간당)")
ax.legend(frameon=False)
ax.grid(alpha=0.25)
ax.set_title("저궤도 운용 위성의 고도 분포 (평균 고도 1,400 km 이하)", fontsize=11)
save(fig, "active_altitude_hist.png")
print("active <1400:", len(pay), "starlink", isS.sum(), "below500", (pay.ALT < 500).sum())

# 6. 주요 컨스텔레이션 고도-경사각 비교
fig, ax = plt.subplots(figsize=(7.5, 4.4))
spec = [("ONEWEB", "원웹", C3, "o"), ("KUIPER", "카이퍼", C2, "s"), ("QIANFAN", "첸판", "#a33b3b", "^"), ("HULIANWANG DIGUI", "궈왕", "#d9a441", "D")]
s = on.sample(min(3000, len(on)), random_state=1)
ax.scatter(s.INCLINATION, s.ALT, s=3, color=C5, alpha=0.4, label="스타링크(무작위 3,000기 표본)")
for p, lab, c, m in spec:
    t = sat[sat.OBJECT_NAME.str.startswith(p, na=False) & (sat.OBJECT_TYPE == "PAY") & sat.DD.isna()]
    ax.scatter(t.INCLINATION, t.ALT, s=10, color=c, marker=m, alpha=0.8, label=f"{lab} ({len(t):,}기)")
ax.set_xlabel("궤도 경사각 (도)")
ax.set_ylabel("평균 고도 (km)")
ax.set_ylim(150, 1350)
ax.set_xlim(25, 100)
ax.legend(fontsize=8, frameon=False, loc="upper left")
ax.grid(alpha=0.25)
ax.set_title("주요 메가 컨스텔레이션의 궤도 분포 비교 (궤도상 위성)", fontsize=11)
save(fig, "constellations_compare.png")

# 7. 컨스텔레이션별 연간 발사 위성 수 (누적 막대)
fig, ax = plt.subplots(figsize=(7.5, 3.8))
yrs = list(range(2019, 2027))
bottom = np.zeros(len(yrs))
for p, lab, c in [("STARLINK", "스타링크", C1), ("ONEWEB", "원웹", C3), ("KUIPER", "카이퍼", C2), ("QIANFAN", "첸판", "#a33b3b"), ("HULIANWANG DIGUI", "궈왕", "#d9a441")]:
    t = sat[sat.OBJECT_NAME.str.startswith(p, na=False) & (sat.OBJECT_TYPE == "PAY")]
    v = t.LD.dt.year.value_counts().reindex(yrs, fill_value=0).values
    ax.bar([str(y) for y in yrs], v, bottom=bottom, color=c, label=lab)
    bottom += v
allpay = sat[sat.OBJECT_TYPE == "PAY"].LD.dt.year.value_counts().reindex(yrs, fill_value=0).values
ax.plot([str(y) for y in yrs], allpay, color="black", marker="o", ms=4, lw=1.2, label="전 세계 발사 위성 전체")
for i, v in enumerate(allpay):
    ax.text(i, v + 80, f"{v:,}", ha="center", fontsize=8)
ax.set_ylabel("발사된 위성 수 (기)")
ax.set_xlabel("발사 연도 (2026년은 12월 2일까지)")
ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper left")
ax.grid(axis="y", alpha=0.25)
ax.set_title("연도별 발사 위성 수와 메가 컨스텔레이션의 비중", fontsize=11)
save(fig, "launches_by_constellation.png")
print("all pay by year", dict(zip(yrs, allpay)))
for p in ["STARLINK", "ONEWEB", "KUIPER", "QIANFAN", "HULIANWANG DIGUI"]:
    t = sat[sat.OBJECT_NAME.str.startswith(p, na=False) & (sat.OBJECT_TYPE == "PAY")]
    print(p, dict(t.LD.dt.year.value_counts().sort_index()))

# 8. 첸판 발사(2024-140) 장정6A 상단 파쇄 파편 가버드 다이어그램
q = sat[sat.OBJECT_ID.str.startswith("2024-140", na=False)]
deb = q[q.OBJECT_TYPE == "DEB"]
debon = deb[deb.DD.isna()]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.scatter(debon.PERIOD, debon.APOGEE, s=6, color=C2, label="원지점 고도")
ax.scatter(debon.PERIOD, debon.PERIGEE, s=6, color=C3, label="근지점 고도")
rb = q[q.OBJECT_TYPE == "R/B"].iloc[0]
ax.scatter([rb.PERIOD], [rb.APOGEE], marker="D", s=50, color=C1, label="상단(CZ-6A R/B) 원지점·근지점")
ax.scatter([rb.PERIOD], [rb.PERIGEE], marker="D", s=50, color=C1)
ax.set_xlabel("궤도 주기 (분)")
ax.set_ylabel("고도 (km)")
ax.legend(frameon=False, fontsize=8.5)
ax.grid(alpha=0.25)
ax.set_title(f"첸판 1차 발사 상단 파쇄 파편의 가버드 다이어그램 (궤도상 {len(debon):,}개)", fontsize=11)
save(fig, "qianfan_cz6a_gabbard.png")
print("2024-140 DEB total", len(deb), "on orbit", len(debon))
