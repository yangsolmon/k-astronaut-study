#!/usr/bin/env python3
"""제12장 그래프: 한국 소유 우주물체(SATCAT OWNER == 'SKOR') 분석. 자료: data/satcat.csv (2026-12-02).

실행: python3 scripts/ch12_korea.py
"""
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

d = pd.read_csv(ROOT / "data" / "satcat.csv")
k = d[d.OWNER == "SKOR"].copy()
k["LY"] = k.LAUNCH_DATE.str[:4].astype(int)
k["ALT"] = (k.APOGEE + k.PERIGEE) / 2


def cls(r):
    if r.OBJECT_TYPE == "R/B":
        return "발사체 상단(R/B)"
    if pd.isna(r.ALT):
        return "달 궤도(다누리)"
    if r.ALT > 30000:
        return "정지궤도 위성"
    return "저궤도 위성"


k["CLS"] = k.apply(cls, axis=1)
print(k.CLS.value_counts())
print("on orbit:", k.DECAY_DATE.isna().sum(), "of", len(k))
pay = k[k.OBJECT_TYPE == "PAY"]
print("payload on orbit:", pay.DECAY_DATE.isna().sum(), "of", len(pay), "operational(+):", (pay.OPS_STATUS_CODE == "+").sum())

years = list(range(1992, 2027))
fig, ax = plt.subplots(figsize=(7.5, 3.8))
bottom = np.zeros(len(years))
for c, col in [("저궤도 위성", C3), ("정지궤도 위성", C2), ("달 궤도(다누리)", "#d9a441"), ("발사체 상단(R/B)", C5)]:
    v = k[k.CLS == c].LY.value_counts().reindex(years, fill_value=0).values
    ax.bar(years, v, bottom=bottom, color=col, label=c, width=0.8)
    bottom += v
dec = k[k.DECAY_DATE.notna()].LY.value_counts().reindex(years, fill_value=0).values
ax.bar(years, dec, color="none", edgecolor=C1, hatch="////", lw=0, width=0.8, label="그중 이미 재진입")
ax.set_xlabel("발사 연도")
ax.set_ylabel("물체 수 (개)")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
ax.grid(axis="y", alpha=0.25)
ax.set_title(f"한국 소유로 등록된 우주물체의 연도별 발사 수 (총 {len(k)}개)", fontsize=11)
fig.savefig(OUT / "korea_objects_by_year.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# 궤도에 남은 한국 저궤도 물체: 발사 연도-평균 고도 (운용 상태별)
fig, ax = plt.subplots(figsize=(7.5, 4.0))
on = k[k.DECAY_DATE.isna() & (k.ALT < 2000)].copy()
on["LDf"] = pd.to_datetime(on.LAUNCH_DATE).dt.year + pd.to_datetime(on.LAUNCH_DATE).dt.dayofyear / 366
grp = [
    ("운용 중 위성", (on.OBJECT_TYPE == "PAY") & (on.OPS_STATUS_CODE == "+"), C3, "o"),
    ("운용 종료 위성", (on.OBJECT_TYPE == "PAY") & (on.OPS_STATUS_CODE != "+"), "#a33b3b", "X"),
    ("발사체 상단(R/B)", on.OBJECT_TYPE == "R/B", C2, "s"),
]
for lab, m_, col, mk in grp:
    t = on[m_]
    ax.scatter(t.LDf, t.ALT, color=col, marker=mk, s=30, alpha=0.85, label=f"{lab} ({len(t)}개)")
notes = {"KITSAT A (KO-23)": "우리별 1호", "ARIRANG-1 (KOMPSAT-1)": "아리랑 1호", "STSAT-1": "과학기술위성 1호",
         "KITSAT 3": "우리별 3호", "KITSAT B (KO-25)": "우리별 2호", "ARIRANG-2 (KOMPSAT-2)": "아리랑 2호",
         "KOMPSAT-3A": "아리랑 3A호", "CAS500-4": "차세대중형 4호", "KSLV-II R/B": "누리호 3단"}
done = set()
for _, r in on.iterrows():
    if r.OBJECT_NAME in notes and not (r.OBJECT_NAME == "KSLV-II R/B" and r.LDf < 2022.6 and False):
        lab = notes[r.OBJECT_NAME]
        if r.OBJECT_NAME == "KSLV-II R/B":
            lab = f"누리호 3단({int(r.LDf)})"
        ax.annotate(lab, (r.LDf, r.ALT), xytext=(6, 3), textcoords="offset points", fontsize=7.6, color=C1)
ax.set_xlabel("발사 연도")
ax.set_ylabel("현재 평균 고도 (km)")
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
ax.grid(alpha=0.25)
ax.set_title("궤도에 남아 있는 한국 소유 저궤도 물체 (발사 연도별 현재 고도)", fontsize=11)
fig.savefig(OUT / "korea_leo_scatter.png", dpi=200, bbox_inches="tight")
plt.close(fig)
