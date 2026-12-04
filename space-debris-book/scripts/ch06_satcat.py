"""제6장: CelesTrak SATCAT(2026-12-02) 분석 그림.
- ch06_catalog_growth.png : 궤도상 목록화 물체 수의 연도별 변화(유형별 누적 면적)
- ch06_rcs_hist.png       : 궤도상 물체의 RCS 분포(유형별) + RCS 크기 등급 경계
- ch06_catnum.png         : 카탈로그 번호 vs 발사일 (5자리 번호 소진 → 100000번대)
"""
import numpy as np
import pandas as pd
from ch06_common import plt, save, DATA, C1, C2, C3, C4, C5

d = pd.read_csv(DATA / "satcat.csv", dtype=str)
d["launch"] = pd.to_datetime(d.LAUNCH_DATE, errors="coerce")
d["decay"] = pd.to_datetime(d.DECAY_DATE, errors="coerce")
d["num"] = pd.to_numeric(d.NORAD_CAT_ID, errors="coerce")
d["rcs"] = pd.to_numeric(d.RCS, errors="coerce")
d = d[d.ORBIT_CENTER.fillna("EA") == "EA"]  # 지구 궤도 물체만

# ---------- 1. 궤도상 물체 수의 시간 변화 ----------
# 파편은 SATCAT에서 '모체의 발사일'을 물려받으므로 발사일로 세면 파편이 실제 생성 전부터
# 궤도에 있는 것으로 잘못 계산된다. 카탈로그 번호는 등재 순서대로 부여되므로,
# 번호 순으로 정렬한 발사일의 누적 최댓값(cummax)을 '등재 시점'의 근사치로 쓴다.
d["seq"] = np.where(d.num >= 100000, d.num - 30001, d.num)   # 69,999 다음에 100,000이 이어지도록
d = d.sort_values("seq")
d["catdate"] = d.launch.cummax()
d["catdate"] = d[["catdate", "launch"]].max(axis=1)
years = np.append(np.arange(1958, 2027), 2026.92)  # 마지막 점 = 2026-12-02
types = [("PAY", "탑재체(위성)", C3), ("R/B", "로켓 상단", C2), ("DEB", "파편·임무관련 물체", C1), ("UNK", "미상", C5)]
rows = []
for y in years:
    t = pd.Timestamp(f"{int(y)}-01-01") if y == int(y) else pd.Timestamp("2026-12-03")
    on = d[(d.catdate < t) & (d.decay.isna() | (d.decay >= t))]
    rows.append([(on.OBJECT_TYPE == k).sum() for k, _, _ in types])
arr = np.array(rows).T
fig, ax = plt.subplots(figsize=(7.6, 4.2))
ax.stackplot(years, arr, labels=[l for _, l, _ in types], colors=[c for *_, c in types], alpha=0.9)
ax.set_xlim(1958, 2027)
ax.set_ylabel("궤도상 목록화 물체 수(개)")
ax.set_xlabel("연도(각 해 1월 1일 기준, 마지막 점은 2026년 12월 2일)")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{int(v):,}"))
def tot_at(yr):
    i = np.where(years == yr)[0][0]
    return arr[:, i].sum()
for yr, txt, dx, dy in [(2008, "2007 펑윈-1C\n위성요격 시험", -22, 5000), (2010, "2009 이리듐-코스모스\n충돌", -14, 9500), (2021, "2020 Space Fence 가동,\n대형 군집 위성 확산", -17, 9000)]:
    ax.annotate(txt, xy=(yr, tot_at(yr)), xytext=(yr + dx, tot_at(yr) + dy), fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#555", lw=0.8), color="#333")
ax.legend(loc="upper left", fontsize=8.5, frameon=False)
ax.grid(axis="y", alpha=0.3)
tot = arr[:, -1].sum()
ax.text(2026.6, tot + 400, f"{tot:,}", ha="right", va="bottom", fontsize=8.5, color=C1, fontweight="bold")
save(fig, "ch06_catalog_growth.png")
print("2026-12-02 on-orbit:", dict(zip([k for k, *_ in types], arr[:, -1])))
for yy in [1970, 1980, 1990, 2000, 2007, 2008, 2010, 2020, 2025, 2026]:
    print(yy, tot_at(yy))

# ---------- 2. RCS 분포 ----------
on = d[d.decay.isna()].copy()
fig, ax = plt.subplots(figsize=(7.6, 4.0))
bins = np.linspace(-4, 3, 57)
for k, lab, c in types[:3]:
    v = np.log10(on.loc[(on.OBJECT_TYPE == k) & on.rcs.notna(), "rcs"])
    ax.hist(v, bins=bins, histtype="stepfilled", alpha=0.45, color=c, label=f"{lab} (n={len(v):,})")
    ax.hist(v, bins=bins, histtype="step", color=c, lw=1.0)
for x, t in [(-1, "0.1 m$^2$"), (0, "1 m$^2$")]:
    ax.axvline(x, color="#333", ls="--", lw=0.8)
ax.text(-2.6, ax.get_ylim()[1] * 0.92, "소형\n(< 0.1 m$^2$)", ha="center", fontsize=8.5)
ax.text(-0.5, ax.get_ylim()[1] * 0.92, "중형\n(0.1~1 m$^2$)", ha="center", fontsize=8.5)
ax.text(1.6, ax.get_ylim()[1] * 0.92, "대형\n(> 1 m$^2$)", ha="center", fontsize=8.5)
ax.set_xticks(range(-4, 4))
ax.set_xticklabels(["0.0001", "0.001", "0.01", "0.1", "1", "10", "100", "1000"])
ax.set_xlabel("레이더 반사 단면적 RCS (m$^2$, 로그 눈금)")
ax.set_ylabel("물체 수(개)")
ax.legend(fontsize=8, frameon=False, loc="center right")
save(fig, "ch06_rcs_hist.png")
# 표용 통계
def cls(r):
    return np.where(r < 0.1, "S", np.where(r <= 1.0, "M", "L"))
on["cls"] = np.where(on.rcs.isna(), "NA", cls(on.rcs.fillna(0)))
print(pd.crosstab(on.OBJECT_TYPE, on.cls, margins=True))

# ---------- 3. 카탈로그 번호 vs 발사일 ----------
fig, ax = plt.subplots(figsize=(7.6, 3.8))
s = d[d.launch.notna()]
for k, lab, c in types[:3]:
    q = s[s.OBJECT_TYPE == k]
    ax.scatter(q.launch, q.num, s=1.2, color=c, alpha=0.5, label=lab, rasterized=True)
ax.axhline(99999, color=C2, ls="--", lw=0.9)
ax.text(pd.Timestamp("2004-01-01"), 101800, "5자리 한계(99,999) → 2026년 7월부터 100,000번대", fontsize=8, color=C2, va="bottom")
ax.axhline(69999, color="#666", ls=":", lw=0.8)
ax.text(pd.Timestamp("1958-01-01"), 71000, "69,999", fontsize=8, color="#666", va="bottom")
ax.set_ylabel("NORAD 카탈로그 번호")
ax.set_xlabel("발사일")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{int(v):,}"))
ax.legend(markerscale=6, fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.86), ncol=3)
ax.set_ylim(0, 112000)
ax.text(pd.Timestamp("2000-01-01"), 60000, "← 1999년 발사\n   펑윈-1C의 파편\n   (2007년 이후 등재)", fontsize=7.5, color="#333", ha="left")
save(fig, "ch06_catnum.png")
big = d[d.num >= 100000]
print("num>=100000:", len(big), "max", d.num.max(), "first launch", big.launch.min(), "max<100000", d[d.num < 100000].num.max())
