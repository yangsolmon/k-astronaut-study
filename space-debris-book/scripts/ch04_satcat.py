#!/usr/bin/env python3
"""제4장 그래프: CelesTrak SATCAT(2026-12-02) 분석.

생성 파일 (images/ch04/):
  satcat_owner_type.png   소유 주체별 궤도상 물체 유형(탑재체/로켓 본체/파편)
  satcat_rb_owner_orbit.png  궤도상 로켓 본체의 소유 주체 × 궤도 영역
  satcat_rb_decade.png    궤도상 로켓 본체의 발사 연대 분포
  satcat_top_debris.png   궤도상 파편이 가장 많은 발사(국제 식별부호 기준) 상위 15개
  satcat_cz6a_gabbard.png 2022-151(CZ-6A 상단) 파편의 가바드 다이어그램
사용: python3 scripts/ch04_satcat.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch04"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"

d = pd.read_csv(ROOT / "data" / "satcat.csv", low_memory=False)
on = d[d.DECAY_DATE.isna() & (d.ORBIT_CENTER == "EA")].copy()

OWN = {"US": "미국", "CIS": "러시아(구소련)", "PRC": "중국", "FR": "프랑스", "JPN": "일본",
       "IND": "인도", "ESA": "ESA", "ITSO": "인텔샛"}


def regime(r):
    a, p = r.APOGEE, r.PERIGEE
    if pd.isna(a):
        return None
    if a < 2000:
        return "저궤도(LEO)"
    if p < 2000:
        return "LEO 통과 타원궤도(GTO 등)"
    if p > 35000 and a < 37000:
        return "정지궤도 부근"
    if a < 35000:
        return "중궤도(MEO)"
    return "기타 고궤도"


on["reg"] = on.apply(regime, axis=1)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print("저장:", OUT / name)


# 1) 소유 주체별 유형
owners = ["US", "CIS", "PRC", "FR", "JPN", "IND", "ESA"]
tab = on[on.OWNER.isin(owners)].groupby(["OWNER", "OBJECT_TYPE"]).size().unstack(fill_value=0)
tab = tab.loc[owners]
fig, ax = plt.subplots(figsize=(7.5, 3.9))
y = range(len(owners))
left = [0] * len(owners)
for col, lab, c in [("PAY", "탑재체", C3), ("R/B", "로켓 본체", C2), ("DEB", "파편", C1)]:
    v = tab[col].values
    ax.barh(list(y), v, left=left, color=c, label=lab, height=0.62)
    left = [l + x for l, x in zip(left, v)]
for i, tot in enumerate(left):
    ax.text(tot + 150, i, f"{tot:,}", va="center", fontsize=8.5)
ax.set_yticks(list(y)); ax.set_yticklabels([OWN[o] for o in owners])
ax.invert_yaxis(); ax.set_xlabel("궤도상 목록 물체 수(개)")
ax.legend(loc="lower right", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
ax.set_xlim(0, max(left) * 1.12)
save(fig, "satcat_owner_type.png")

# 2) 로켓 본체: 소유 주체 × 궤도 영역
rb = on[on.OBJECT_TYPE == "R/B"].copy()
regs = ["저궤도(LEO)", "LEO 통과 타원궤도(GTO 등)", "중궤도(MEO)", "정지궤도 부근", "기타 고궤도"]
o2 = ["CIS", "US", "PRC", "FR", "JPN", "IND"]
ct = pd.crosstab(rb.OWNER, rb.reg).reindex(index=o2, columns=regs, fill_value=0)
fig, ax = plt.subplots(figsize=(7.5, 3.9))
left = [0] * len(o2)
for reg, c in zip(regs, [C1, C2, C3, C4, C5]):
    v = ct[reg].values
    ax.barh(range(len(o2)), v, left=left, color=c, label=reg, height=0.62)
    left = [l + x for l, x in zip(left, v)]
for i, tot in enumerate(left):
    ax.text(tot + 8, i, f"{tot:,}", va="center", fontsize=8.5)
ax.set_yticks(range(len(o2))); ax.set_yticklabels([OWN[o] for o in o2]); ax.invert_yaxis()
ax.set_xlabel("궤도상 로켓 본체 수(개)")
ax.legend(loc="lower right", frameon=False, fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
ax.set_xlim(0, max(left) * 1.15)
save(fig, "satcat_rb_owner_orbit.png")
print(ct, rb.reg.value_counts(), len(rb))

# 3) 로켓 본체 발사 연대
rb["dec"] = (pd.to_datetime(rb.LAUNCH_DATE).dt.year // 10) * 10
dc = rb.groupby(["dec", "reg"]).size().unstack(fill_value=0).reindex(columns=regs, fill_value=0)
fig, ax = plt.subplots(figsize=(7.5, 3.4))
bottom = [0] * len(dc)
labels = [f"{int(x)}년대" for x in dc.index]
for reg, c in zip(regs, [C1, C2, C3, C4, C5]):
    v = dc[reg].values
    ax.bar(labels, v, bottom=bottom, color=c, label=reg, width=0.7)
    bottom = [b + x for b, x in zip(bottom, v)]
for i, t in enumerate(bottom):
    ax.text(i, t + 8, f"{t}", ha="center", fontsize=8.5)
ax.set_ylabel("궤도상 로켓 본체 수(개)")
ax.legend(frameon=False, fontsize=7.5, ncol=2, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(bottom) * 1.25)
save(fig, "satcat_rb_decade.png")
print(dc.sum(axis=1))

# 4) 파편 상위 발사
deb = on[on.OBJECT_TYPE == "DEB"].copy()
deb["launch"] = deb.OBJECT_ID.str[:8]
top = deb.groupby("launch").size().sort_values(ascending=False).head(15)
NAME = {"1999-025": "펑윈-1C (ASAT, 2007)", "2022-151": "CZ-6A 상단 (2022)",
        "1993-036": "코스모스 2251 (충돌, 2009)", "2024-140": "CZ-6A 상단 (2024, 첸판)",
        "1981-053": "코스모스 1275 배터리 (1981)", "2000-055": "NOAA 16 위성 (2015)",
        "1970-025": "님버스 4 아제나 D 상단 (1970)", "1975-052": "님버스 6 델타 2단 (1991)",
        "2018-079": "AEHF-4 센타우르 상단 (2019)", "1965-027": "SNAPSHOT(OPS 4682) 이상 사건 (1979~)",
        "1973-086": "NOAA 3 델타 2단 (1973)", "1961-015": "트랜싯 4A 에이블스타 (1961)",
        "2011-037": "SL-23(프레가트) 분리 탱크 (2020)", "1976-077": "NOAA 5 델타 2단 (1977)",
        "1992-093": "코스모스 2227 SL-16 상단 (1992)"}
fig, ax = plt.subplots(figsize=(7.5, 4.8))
labs = [f"{NAME.get(k, k)}  [{k}]" for k in top.index]
cols = []
for k in top.index:
    if k in ("1999-025",):
        cols.append(C2)
    elif k in ("1993-036",):
        cols.append(C3)
    else:
        cols.append(C1)
ax.barh(range(len(top)), top.values, color=cols, height=0.65)
for i, v in enumerate(top.values):
    ax.text(v + 15, i, f"{v:,}", va="center", fontsize=8)
ax.set_yticks(range(len(top))); ax.set_yticklabels(labs, fontsize=8)
ax.invert_yaxis(); ax.set_xlabel("현재 궤도에 남은 목록 파편 수(개)")
ax.spines[["top", "right"]].set_visible(False)
ax.set_xlim(0, top.max() * 1.12)
save(fig, "satcat_top_debris.png")
print(top)

# 5) CZ-6A(2022-151) 가바드 다이어그램
cz = d[d.OBJECT_ID.str.startswith("2022-151") & (d.OBJECT_TYPE == "DEB") & d.DECAY_DATE.isna()]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
ax.scatter(cz.PERIOD, cz.APOGEE, s=6, color=C2, label=f"원지점 고도")
ax.scatter(cz.PERIOD, cz.PERIGEE, s=6, color=C3, label=f"근지점 고도")
ax.axhline(847, color=C5, lw=0.8, ls="--")
ax.axhline(813, color=C5, lw=0.8, ls=":")
ax.text(102.6, 700, "회색 선: 파쇄 당시 상단의\n원지점 847 km·근지점 813 km", fontsize=8, color="#444")
ax.set_xlabel("궤도 주기(분)"); ax.set_ylabel("고도(km)")
ax.legend(frameon=False, loc="upper left", markerscale=2, fontsize=8.5, bbox_to_anchor=(0, 0.93))
ax.spines[["top", "right"]].set_visible(False)
save(fig, "satcat_cz6a_gabbard.png")
print("CZ-6A 2022-151 궤도상 파편", len(cz))
