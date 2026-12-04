#!/usr/bin/env python3
"""제1장 그래프: CelesTrak SATCAT(data/satcat.csv, 2026-12-02 기준) 분석.

만드는 그림 (images/ch01/):
  satcat_types.png    궤도상 물체의 유형별 구성 + 탑재체의 운용 상태
  satcat_altitude.png 저궤도(고도 2,000 km 이하) 물체의 평균고도 분포(유형별 누적)
  satcat_owner.png    소유 국가·기관별 상위 12개(유형별 누적)
분석 기준: DECAY_DATE가 비어 있고 ORBIT_TYPE이 ORB 또는 DOC이며 지구 궤도(ORBIT_CENTER=EA
또는 도킹 대상 번호)인 물체. 운용 중(active) = OPS_STATUS_CODE가 +, P, B, S, X (CelesTrak 정의).
실행: python3 scripts/ch01_satcat_charts.py  (수치 요약을 표준출력에 인쇄)
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch01"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C_MAIN, C_ACC, C_BLUE, C_LBLUE, C_GREY = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
ACTIVE = ["+", "P", "B", "S", "X"]


def load():
    d = pd.read_csv(ROOT / "data" / "satcat.csv", low_memory=False)
    on = d[d.DECAY_DATE.isna() & d.ORBIT_TYPE.isin(["ORB", "DOC"])]
    e = on[(on.ORBIT_CENTER == "EA") | on.ORBIT_CENTER.astype(str).str.isnumeric()].copy()
    e["ACTIVE"] = e.OPS_STATUS_CODE.isin(ACTIVE)
    # 유형 세분: 탑재체(운용/비운용·미상), 로켓 동체, 기타 파편(DEB), 미상
    def cat(r):
        if r.OBJECT_TYPE == "PAY":
            return "운용 중 탑재체" if r.ACTIVE else "비운용·상태 미상 탑재체"
        return {"R/B": "로켓 동체", "DEB": "파편·임무관련 물체", "UNK": "미분류"}[r.OBJECT_TYPE]
    e["CAT"] = e.apply(cat, axis=1)
    return d, e


def regime(r):
    a, p = r.APOGEE, r.PERIGEE
    if np.isnan(a) or np.isnan(p):
        return "궤도정보 없음"
    if a <= 2000:
        return "LEO"
    if p < 2000:
        return "LEO 통과 타원궤도\n(GTO·몰니야 등)"
    if p >= 35586 and a <= 35986:
        return "GEO 영역\n(±200 km)"
    if p >= 34786 and a <= 36786:
        return "GEO 인근\n(±1,000 km)"
    if a < 35586:
        return "MEO"
    return "고궤도·기타"


CATS = ["운용 중 탑재체", "비운용·상태 미상 탑재체", "로켓 동체", "파편·임무관련 물체", "미분류"]
COLS = [C_BLUE, C_LBLUE, C_ACC, C_MAIN, C_GREY]


def fig_types(e):
    cnt = e.CAT.value_counts().reindex(CATS).fillna(0).astype(int)
    fig, ax = plt.subplots(figsize=(7.5, 2.7), dpi=200)
    left = 0
    for c, col in zip(CATS, COLS):
        v = cnt[c]
        ax.barh([0], [v], left=left, color=col, edgecolor="white", height=0.55)
        if v > 900:
            ax.text(left + v / 2, 0, f"{v:,}\n({v / len(e) * 100:.1f}%)", ha="center", va="center",
                    color="white", fontsize=9, fontweight="bold")
        left += v
    ax.set_xlim(0, len(e))
    ax.set_yticks([])
    ax.set_xlabel("물체 수")
    ax.set_title(f"지구 궤도에 남아 있는 목록화 물체 {len(e):,}개의 구성", fontsize=11, color=C_MAIN)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLS]
    ax.legend(handles, [f"{c} ({cnt[c]:,})" for c in CATS], loc="upper center",
              bbox_to_anchor=(0.5, -0.45), ncol=3, frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(OUT / "satcat_types.png")
    plt.close(fig)
    return cnt


def fig_altitude(e):
    leo = e[(e.APOGEE <= 2000) & e.APOGEE.notna()].copy()
    leo["H"] = (leo.APOGEE + leo.PERIGEE) / 2
    bins = np.arange(150, 2025, 25)
    fig, ax = plt.subplots(figsize=(7.5, 2.6), dpi=200)
    bottom = np.zeros(len(bins) - 1)
    for c, col in zip(CATS, COLS):
        h, _ = np.histogram(leo[leo.CAT == c].H, bins=bins)
        ax.bar(bins[:-1], h, width=25, align="edge", bottom=bottom, color=col, label=c, edgecolor="none")
        bottom += h
    ax.set_xlim(150, 2000)
    ax.set_xlabel("평균 고도 (근지점·원지점 평균, km)")
    ax.set_ylabel("25 km 구간당 물체 수")
    ax.set_title("저궤도 물체의 고도 분포", fontsize=11, color=C_MAIN)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(OUT / "satcat_altitude.png")
    plt.close(fig)
    return leo


ORDER = ["LEO", "LEO 통과 타원궤도\n(GTO·몰니야 등)", "MEO", "GEO 영역\n(±200 km)", "GEO 인근\n(±1,000 km)",
         "고궤도·기타", "궤도정보 없음"]


def table_regime(e):
    """표 1-4용 궤도 영역별 집계(그림은 만들지 않음)."""
    e["REG"] = e.apply(regime, axis=1)
    return pd.crosstab(e.REG, e.CAT).reindex(index=ORDER, columns=CATS).fillna(0).astype(int)


NAMES = {"US": "미국", "CIS": "러시아(구소련)", "PRC": "중국", "UK": "영국", "FR": "프랑스", "JPN": "일본",
         "IND": "인도", "ITSO": "인텔샛(ITSO)", "TBD": "미확정(TBD)", "ESA": "유럽우주국", "IT": "이탈리아",
         "GER": "독일", "SKOR": "대한민국", "GLOB": "글로벌스타", "CA": "캐나다"}


def fig_owner(e):
    top = e.OWNER.value_counts().head(12).index.tolist()
    if "SKOR" not in top:
        top.append("SKOR")
    ct = pd.crosstab(e.OWNER, e.CAT).reindex(index=top, columns=CATS).fillna(0).astype(int)
    fig, ax = plt.subplots(figsize=(7.5, 3.4), dpi=200)
    y = np.arange(len(top))[::-1]
    left = np.zeros(len(top))
    for c, col in zip(CATS, COLS):
        ax.barh(y, ct[c].values, left=left, color=col, label=c, height=0.75)
        left += ct[c].values
    for yy, t in zip(y, left):
        ax.text(t + 150, yy, f"{int(t):,}", va="center", fontsize=8.5, color=C_MAIN)
    ax.set_yticks(y)
    ax.set_yticklabels([NAMES.get(o, o) for o in top], fontsize=9)
    ax.set_xlabel("궤도상 목록화 물체 수")
    ax.set_xlim(0, left.max() * 1.12)
    ax.set_title("소유 국가·기관별 궤도상 물체 (상위 12개 + 대한민국)", fontsize=11, color=C_MAIN)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT / "satcat_owner.png")
    plt.close(fig)
    return ct


if __name__ == "__main__":
    d, e = load()
    print("SATCAT 전체 항목:", len(d), " 재진입(DECAY_DATE 있음):", d.DECAY_DATE.notna().sum())
    print("지구 궤도 잔류 물체:", len(e))
    print(e.OBJECT_TYPE.value_counts().to_string())
    print("운용 중 탑재체:", int(e.ACTIVE.sum()))
    print(fig_types(e).to_string())
    leo = fig_altitude(e)
    print("LEO(원지점<=2000km):", len(leo))
    for lo, hi in [(450, 600), (700, 900), (900, 1100)]:
        print(f"  평균고도 {lo}-{hi} km:", ((leo.H >= lo) & (leo.H < hi)).sum())
    print(table_regime(e).assign(합계=lambda x: x.sum(axis=1)).to_string())
    print(fig_owner(e).assign(합계=lambda x: x.sum(axis=1)).to_string())
    s = e[e.OBJECT_NAME.str.startswith("STARLINK", na=False)]
    print("STARLINK 궤도상:", len(s), " 운용:", int(s.ACTIVE.sum()))
    print("RCS 있는 물체:", e.RCS.notna().sum(), " RCS<0.1 m2:", (e.RCS < 0.1).sum())
