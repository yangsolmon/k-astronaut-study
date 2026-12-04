#!/usr/bin/env python3
"""제10장 「경감 가이드라인과 국제 법·규범」 그래프·개념도 생성 스크립트.

사용: python3 scripts/ch10_charts.py   (책 루트에서 실행)
출력: images/ch10/*.png

자료 출처(본문 캡션에도 명시):
 - UNOOSA, Status of International Agreements relating to activities in outer space
   (A/AC.105/C.2/2016/CRP.3, 2017/CRP.7, 2018/CRP.3, 2019/CRP.3, 2021/CRP.10,
    2023/CRP.3, 2024/CRP.3, 2025/CRP.9, 2026/CRP.9) 의 'Total R' 행
 - IADC-02-01 Rev.4 (2025) 보호 영역 정의와 GEO 폐기 궤도 식
 - ESA Space Environment Report 2025/2026 웹 요약 (www.esa.int)
 - UN 총회 결의 A/RES/77/41 표결 결과, 각국 ASAT 시험 중단 선언 보도
 - ESA 제로 데브리 헌장 관련 발표(2024-05-22, 2024-10-14)
 - COPUOS Compendium of Space Debris Mitigation Standards (2 May 2025)
 - data/satcat.csv (CelesTrak SATCAT, 2026-12-02)
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Wedge, Circle, Rectangle

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch10"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


# ---------------------------------------------------------------- 1. 조약 비준 추이
def treaty_trend():
    years = [2016, 2017, 2018, 2019, 2021, 2023, 2024, 2025, 2026]
    data = {
        "우주조약(1967)": [104, 105, 107, 109, 111, 112, 114, 116, 118],
        "구조협정(1968)": [94, 95, 96, 98, 98, 99, 100, 100, 100],
        "책임협약(1972)": [92, 94, 95, 96, 98, 98, 100, 100, 100],
        "등록협약(1975)": [62, 63, 67, 69, 70, 75, 75, 76, 77],
        "달 협정(1979)": [16, 17, 18, 18, 18, 18, 17, 17, 17],
    }
    cols = [C1, C4, C2, C3, C5]
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    for (k, v), c in zip(data.items(), cols):
        ax.plot(years, v, marker="o", ms=4, lw=2, color=c, label=k)
        ax.annotate(f"{v[-1]}", (years[-1], v[-1]), xytext=(6, -3), textcoords="offset points",
                    color=c, fontsize=9, fontweight="bold")
    ax.set_xlim(2015.5, 2027)
    ax.set_ylim(0, 130)
    ax.set_xticks(years)
    ax.set_xlabel("기준 시점(각 연도 1월 1일)")
    ax.set_ylabel("비준·가입 등(R) 국가 수")
    ax.grid(alpha=0.3)
    ax.legend(loc="center left", bbox_to_anchor=(0.01, 0.42), fontsize=9, frameon=True)
    ax.set_title("UN 우주 5대 조약의 당사국 수 추이", fontsize=12, color=C1)
    save(fig, "treaty_trend.png")


# ---------------------------------------------------------------- 2. 규범 체계 개념도
def norm_layers():
    fig, ax = plt.subplots(figsize=(7.8, 5.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    layers = [
        (8.2, "국제 조약 (경성법, hard law)", "우주조약·구조협정·책임협약·등록협약·달 협정\n→ 당사국에 법적 구속력, 국가 책임·배상 책임의 근거", C1, "white"),
        (6.1, "UN 총회 결의·COPUOS 가이드라인 (연성법, soft law)", "우주 잔해 경감 가이드라인(2007), LTS 가이드라인(2019),\nASAT 시험 중단 결의(2022) → 자발적·비구속", C3, "white"),
        (4.0, "기술 기준·표준", "IADC 경감 가이드라인(2002~2025), ISO 24113:2023,\nITU-R S.1003, 기관 표준(NASA·ESA·JAXA) → 수치 기준 제공", C4, C1),
        (1.9, "국내법·인허가 (운용자에게 구속력)", "미국 FCC·FAA·NOAA, 프랑스 우주활동법(2008), 영국 우주법(1986),\n일본 우주활동법(2016), 한국 우주개발 진흥법(2005) 등", C2, "white"),
    ]
    widths = [6.2, 7.4, 8.4, 9.4]
    for (y, title, body, fc, tc), w in zip(layers, widths):
        x0 = 5 - w / 2
        box = FancyBboxPatch((x0, y - 0.85), w, 1.7, boxstyle="round,pad=0.05,rounding_size=0.15",
                             fc=fc, ec="none", alpha=0.95)
        ax.add_patch(box)
        ax.text(5, y + 0.42, title, ha="center", va="center", fontsize=10.5, fontweight="bold", color=tc)
        ax.text(5, y - 0.3, body, ha="center", va="center", fontsize=8.6, color=tc, linespacing=1.4)
    for y in (7.25, 5.15, 3.05):
        ax.annotate("", xy=(5, y - 0.18), xytext=(5, y + 0.18),
                    arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.4))
    ax.text(0.05, 0.1, "※ 위에서 아래로 갈수록 내용이 구체적·정량적이 되고,\n   국내법을 거쳐야 비로소 개별 운용자에게 강제된다.",
            fontsize=8.5, color="#333", va="bottom")
    save(fig, "norm_layers.png")


# ---------------------------------------------------------------- 3. 연표
def timeline():
    ev = [
        ("1967", "우주조약 발효(10월 10일)", "조약"),
        ("1972", "책임협약 발효(9월 1일)", "조약"),
        ("1976", "등록협약 발효(9월 15일)", "조약"),
        ("1978", "코스모스 954 캐나다 추락 → 1981년 배상 합의", "조약"),
        ("1993", "기관 간 우주 잔해 조정위원회(IADC) 결성", "기술"),
        ("1999", "COPUOS 과학기술소위 「우주 잔해 기술 보고서」 채택", "기술"),
        ("2001", "미국 정부 궤도 잔해 경감 표준 관행(ODMSP) 제정", "기술"),
        ("2002", "IADC 우주 잔해 경감 가이드라인 초판(2007 개정)", "기술"),
        ("2005", "한국 「우주개발 진흥법」 제정(법률 제7538호)", "강화"),
        ("2007", "COPUOS 우주 잔해 경감 가이드라인, UN 총회 결의 62/217로 지지", "기술"),
        ("2008", "프랑스 우주활동법(LOS) 제정 — 2011년 기술규정", "강화"),
        ("2010", "ISO 24113 초판(2011·2019·2023 개정)", "기술"),
        ("2016", "일본 「우주활동법」 제정", "강화"),
        ("2019", "COPUOS 장기지속가능성(LTS) 가이드라인 21개 채택 · 미국 ODMSP 개정", "강화"),
        ("2022", "FCC 5년 규칙(9월) · UN 총회 ASAT 시험 중단 결의 77/41(12월)", "강화"),
        ("2023", "ISO 24113:2023(5월) · ESA 경감 정책·요건과 제로 데브리 헌장(11월)", "강화"),
        ("2025", "IADC 가이드라인 Rev.4 — 대형 컨스텔레이션 절 신설", "강화"),
    ]
    colmap = {"조약": C1, "기술": C3, "강화": C2}
    n = len(ev)
    fig, ax = plt.subplots(figsize=(7.6, 6.4))
    ax.set_xlim(0, 10); ax.set_ylim(-1.3, n + 0.2); ax.axis("off")
    ax.plot([1.55, 1.55], [0, n - 1], color=C1, lw=2.5)
    for i, (yr, lab, k) in enumerate(ev):
        y = n - 1 - i
        c = colmap[k]
        ax.plot(1.55, y, "o", ms=9, color=c, mec="white", mew=1.5)
        ax.text(1.2, y, yr, ha="right", va="center", fontsize=10.5, fontweight="bold", color=c)
        ax.text(1.95, y, lab, ha="left", va="center", fontsize=9.2, color="#222")
    for j, (k, lab) in enumerate([("조약", "UN 조약 체제"), ("기술", "기술 가이드라인·표준"), ("강화", "국내법 강화·규범 확장")]):
        ax.plot(2.0 + j * 2.7, -1.0, "s", ms=8, color=colmap[k])
        ax.text(2.2 + j * 2.7, -1.0, lab, va="center", fontsize=8.8, color=colmap[k])
    save(fig, "timeline.png")


# ---------------------------------------------------------------- 4. IADC 보호 영역
def protected_regions():
    Re = 6378.0
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 4.2), gridspec_kw=dict(width_ratios=[1, 1.15]))
    # (a) 축척대로
    ax = axs[0]
    ax.set_aspect("equal")
    R = Re + 35786
    ax.add_patch(Circle((0, 0), Re + 2000, color=C4, alpha=0.55, lw=0))
    ax.add_patch(Circle((0, 0), Re, color=C1, lw=0))
    for sgn in (1, -1):
        th1, th2 = (-15, 15) if sgn == 1 else (165, 195)
        ax.add_patch(Wedge((0, 0), R + 200, th1, th2, width=400, color=C2, lw=0))
    ax.add_patch(Circle((0, 0), R, fill=False, ls=":", color="#777", lw=0.8))
    ax.set_xlim(-46000, 46000); ax.set_ylim(-48000, 46000)
    ax.axis("off")
    ax.set_title("(a) 축척대로 그린 단면", fontsize=10, color=C1)
    ax.annotate("영역 A (LEO)\n지표~고도 2,000 km", xy=(-1500, Re + 1800), xytext=(-45000, -44000),
                fontsize=8.5, color=C3, arrowprops=dict(arrowstyle="-", color=C3),
                bbox=dict(fc="white", ec="none", pad=1))
    ax.annotate("영역 B (GEO)\n35,786±200 km\n위도 ±15°", xy=(R - 300, 6000), xytext=(14000, 36000),
                fontsize=8.5, color=C2, arrowprops=dict(arrowstyle="-", color=C2),
                bbox=dict(fc="white", ec="none", pad=1))
    # (b) 개념도(비축척)
    ax = axs[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("(b) 개념도 (축척 무시)", fontsize=10, color=C1)
    ax.add_patch(Rectangle((0.5, 0.6), 9, 0.5, color=C1))
    ax.text(5, 0.85, "지구 표면 (적도 반지름 6,378 km 기준)", color="white", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((0.5, 1.1), 9, 2.2, color=C4, alpha=0.6))
    ax.text(5, 2.2, "보호 영역 A: 고도 0 ~ 2,000 km\n폐기: 직접 재진입 또는 잔존 궤도수명 ≤ 25년\n(가능한 한 짧게, 성공 확률 ≥ 90%)",
            ha="center", va="center", fontsize=8.3, color=C1, linespacing=1.6)
    ax.text(5, 4.7, "중궤도(MEO)·전이궤도 — 별도 보호 영역 아님\n(항법위성 고도 등은 국가 기준에서 별도 고려)",
            ha="center", va="center", fontsize=8, color="#444", linespacing=1.6)
    ax.add_patch(Rectangle((2.0, 6.6), 6, 1.2, color=C2, alpha=0.85))
    ax.text(5, 7.2, "보호 영역 B: 35,586 ~ 35,986 km, 위도 ±15°", ha="center", va="center", fontsize=8.3, color="white")
    ax.add_patch(Rectangle((0.7, 8.35), 8.6, 0.8, fill=False, ec=C2, ls="--", lw=1.2))
    ax.text(5, 8.75, "폐기 궤도 근지점 ≥ GEO+235 km+1,000·C_R·A/m", ha="center", va="center", fontsize=7.6, color=C2)
    ax.annotate("", xy=(5, 8.32), xytext=(5, 7.85), arrowprops=dict(arrowstyle="-|>", color=C2))
    fig.tight_layout()
    save(fig, "protected_regions.png")


# ---------------------------------------------------------------- 5. GEO 재궤도 최소 근지점 상승량
def geo_reorbit():
    am = np.linspace(0, 0.06, 200)
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    for cr, c in ((1.2, C3), (1.5, C2)):
        ax.plot(am, 235 + 1000 * cr * am, lw=2.2, color=c, label=f"C_R = {cr}")
    ax.axhline(200, color=C5, ls="--", lw=1)
    ax.text(0.0605, 202, "보호 영역 상한(+200 km)", fontsize=8, color="#555", ha="right", va="bottom")
    ax.axvspan(0.005, 0.03, color=C4, alpha=0.12)
    ax.text(0.0175, 318, "일반적인 GEO 위성의\nA/m 범위(예시)", ha="center", fontsize=8, color=C3)
    ax.set_xlabel("단면적 대 건조질량 비 A/m (m²/kg)")
    ax.set_ylabel("GEO 대비 최소 근지점 상승량 (km)")
    ax.set_xlim(0, 0.06); ax.set_ylim(150, 340)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left")
    ax.set_title("IADC 권고 GEO 폐기 궤도: ΔH = 235 km + 1,000 × C_R × A/m  (이심률 ≤ 0.003)",
                 fontsize=10, color=C1)
    save(fig, "geo_reorbit_formula.png")


# ---------------------------------------------------------------- SATCAT 공통
def load_satcat():
    d = pd.read_csv(ROOT / "data" / "satcat.csv", low_memory=False)
    d["ly"] = pd.to_datetime(d.LAUNCH_DATE, errors="coerce").dt.year
    d["dy"] = pd.to_datetime(d.DECAY_DATE, errors="coerce").dt.year
    return d


# ---------------------------------------------------------------- 6. GEO 폐기 실태
def geo_disposal(d):
    g = d[(d.OBJECT_TYPE == "PAY") & d.DECAY_DATE.isna() & (d.PERIOD > 1300) & (d.PERIOD < 1600)
          & ((d.APOGEE - d.PERIGEE) < 1500) & (d.OPS_STATUS_CODE == "-")].copy()
    Z = 35786
    g["cat"] = np.where(g.PERIGEE > Z + 200, "above", np.where(g.APOGEE < Z - 200, "below", "inside"))
    g = g[g.cat != "below"]
    g["coh"] = (g.ly // 5) * 5
    ct = pd.crosstab(g.coh, g.cat).reindex(range(1965, 2025, 5), fill_value=0)
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.9), gridspec_kw=dict(width_ratios=[1.35, 1]))
    ax = axs[0]
    x = np.arange(len(ct))
    ax.bar(x, ct["inside"], color=C2, label="보호 영역(±200 km)에 걸쳐 남음")
    ax.bar(x, ct["above"], bottom=ct["inside"], color=C3, label="보호 영역 위로 재궤도")
    ax.set_xticks(x); ax.set_xticklabels([f"{c}–{str(c+4)[2:]}" for c in ct.index], rotation=60, fontsize=7.5)
    ax.set_ylabel("운용 종료 GEO 위성 수(현재 궤도상)")
    ax.set_xlabel("발사 연도(5년 단위)")
    ax.legend(fontsize=7.8, loc="upper right")
    ax.set_ylim(0, 178)
    ax.grid(axis="y", alpha=0.3)
    ax.set_title("(a) 발사 시기별 폐기 상태", fontsize=10, color=C1)
    share = ct["above"] / (ct["above"] + ct["inside"]).replace(0, np.nan) * 100
    for xi, s, tot in zip(x, share, ct.sum(axis=1)):
        if tot >= 8:
            ax.text(xi, tot + 2, f"{s:.0f}%", ha="center", fontsize=7, color=C3)
    ax = axs[1]
    off = (g.PERIGEE - Z).clip(-400, 1200)
    ax.hist(off, bins=np.arange(-400, 1210, 25), color=C4, edgecolor="white")
    ax.axvline(200, color=C2, ls="--", lw=1.3)
    ax.axvline(-200, color=C2, ls="--", lw=1.3)
    ax.axvline(300, color=C1, ls=":", lw=1.3)
    ax.text(205, ax.get_ylim()[1] * 0.92, "+200 km", color=C2, fontsize=7.5)
    ax.text(305, ax.get_ylim()[1] * 0.80, "≈+300 km\n(IADC 식의\n대표값)", color=C1, fontsize=7.2)
    ax.set_xlabel("근지점 고도 - 35,786 km (km)")
    ax.set_ylabel("위성 수")
    ax.set_title("(b) 근지점 분포", fontsize=10, color=C1)
    fig.tight_layout()
    save(fig, "geo_disposal_satcat.png")
    print("GEO dead payloads:", ct.sum().to_dict())


# ---------------------------------------------------------------- 7. LEO 로켓 동체 잔존
def leo_rb(d):
    r = d[(d.OBJECT_TYPE == "R/B") & d.DECAY_DATE.isna() & (d.APOGEE < 2000)].copy()
    r["dec"] = (r.ly // 10) * 10
    r["hi"] = r.PERIGEE > 600
    ct = pd.crosstab(r.dec, r.hi)
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = np.arange(len(ct))
    ax.bar(x, ct[True], color=C1, label="근지점 600 km 초과 (자연 감쇠에 수십 년 이상)")
    ax.bar(x, ct[False], bottom=ct[True], color=C4, label="근지점 600 km 이하")
    ax.set_xticks(x); ax.set_xticklabels([f"{int(c)}년대" for c in ct.index])
    for xi, tot in zip(x, ct.sum(axis=1)):
        ax.text(xi, tot + 3, str(tot), ha="center", fontsize=8.5)
    ax.set_ylabel("궤도에 남아 있는 로켓 동체 수")
    ax.set_xlabel("발사 시기")
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)
    ax.set_title("원지점 2,000 km 미만 궤도에 남은 로켓 동체(발사 연대별)", fontsize=10.5, color=C1)
    save(fig, "leo_rb_satcat.png")
    print("LEO R/B", len(r), ct.to_dict())


# ---------------------------------------------------------------- 8. 연도별 재진입
def reentries(d):
    yrs = range(2000, 2026)
    p = d[(d.OBJECT_TYPE == "PAY")].dy.value_counts().reindex(yrs, fill_value=0)
    r = d[(d.OBJECT_TYPE == "R/B")].dy.value_counts().reindex(yrs, fill_value=0)
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    x = np.array(list(yrs))
    ax.bar(x - 0.2, p.values, width=0.4, color=C3, label="탑재체(위성)")
    ax.bar(x + 0.2, r.values, width=0.4, color=C2, label="로켓 동체")
    ax.set_xlabel("재진입(궤도 이탈) 연도")
    ax.set_ylabel("재진입한 물체 수")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    ax.set_xticks(range(2000, 2026, 5))
    ax.set_title("연도별 재진입한 온전한 물체 수 (2000~2025)", fontsize=10.5, color=C1)
    save(fig, "reentries_satcat.png")
    print("reentries 2025: PAY", p[2025], "R/B", r[2025])


# ---------------------------------------------------------------- 9. ESA 보고서 수치
def esa_compliance():
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.5), gridspec_kw=dict(width_ratios=[1, 1]))
    ax = axs[0]
    vals = [90, 80]
    b = ax.bar(["25년 기준\n(2023년 이전 표준)", "5년 기준\n(ESA 2023 표준)"], vals, color=[C3, C2], width=0.55)
    for bb, v in zip(b, vals):
        ax.text(bb.get_x() + bb.get_width() / 2, v + 2, f"약 {v}%", ha="center", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 105)
    ax.set_ylabel("기준을 충족한 비율 (%)")
    ax.set_title("(a) LEO 로켓 동체의 궤도 이탈 준수율\n(ESA 2025년 보고서, 2024년 자료)", fontsize=9.5, color=C1)
    ax.grid(axis="y", alpha=0.3)
    ax = axs[1]
    vals = [4, 50]
    b = ax.bar(["2024년 상태\n(2025년 보고서)", "2025년 상태\n(2026년 보고서)"], vals, color=[C4, C1], width=0.55)
    ax.axhline(1, color=C2, ls="--", lw=1.2)
    ax.annotate("지속 가능 목표치 = 1", xy=(0.5, 1), xytext=(0.5, 16), color=C2, fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color=C2, lw=1))
    for bb, v in zip(b, vals):
        ax.text(bb.get_x() + bb.get_width() / 2, v + 1.5, f"약 {v}", ha="center", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 60)
    ax.set_ylabel("우주 환경 건전성 지수")
    ax.set_title("(b) ESA 우주 환경 건전성 지수", fontsize=9.5, color=C1)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    save(fig, "esa_compliance.png")


# ---------------------------------------------------------------- 10. ASAT 결의와 선언
def asat():
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.7), gridspec_kw=dict(width_ratios=[0.9, 1.3]))
    ax = axs[0]
    vals = [155, 9, 9]
    b = ax.bar(["찬성", "반대", "기권"], vals, color=[C3, C2, C5], width=0.6)
    for bb, v in zip(b, vals):
        ax.text(bb.get_x() + bb.get_width() / 2, v + 3, str(v), ha="center", fontsize=11, fontweight="bold")
    ax.set_ylim(0, 175)
    ax.set_ylabel("국가 수")
    ax.set_title("(a) UN 총회 결의 77/41 표결\n(2022년 12월 7일)", fontsize=9.5, color=C1)
    ax.grid(axis="y", alpha=0.3)
    ax = axs[1]
    # 누적 선언국 수 (월 단위; 2022년 말·2023년 4월 값은 누계만 확인)
    pts = [("2022-04", 1, "미국"), ("2022-05", 2, "캐나다"), ("2022-07", 3, "뉴질랜드"),
           ("2022-09", 5, "일본·독일"), ("2022-10", 7, "영국·한국"),
           ("2022-12", 10, "호주·프랑스·스위스\n(2022년 말까지)"), ("2023-04", 13, "네덜란드·오스트리아·\n이탈리아(2023년 4월까지)")]
    t = [pd.Timestamp(p[0] + "-15") for p in pts]
    n = [p[1] for p in pts]
    ax.step(t, n, where="post", color=C1, lw=2)
    ax.plot(t, n, "o", color=C2)
    offs = [(4, 4), (4, 4), (4, 4), (-48, 6), (-60, 6), (-112, 2), (-118, -26)]
    for ti, ni, (lab, o) in zip(t, n, zip([p[2] for p in pts], offs)):
        ax.annotate(lab, (ti, ni), xytext=o, textcoords="offset points", fontsize=7.6, color=C1)
    ax.set_ylim(0, 15)
    ax.set_ylabel("누적 선언 국가 수")
    ax.set_title("(b) 파괴적 직접상승 ASAT 시험 중단 선언", fontsize=9.5, color=C1)
    ax.grid(alpha=0.3)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y.%m"))
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    save(fig, "asat_moratorium.png")


# ---------------------------------------------------------------- 11. 제로 데브리 헌장
def zero_debris():
    fig, ax = plt.subplots(figsize=(7.0, 3.3))
    t = ["2024.5\n(ESA/EU 우주이사회)", "2024.10\n(IAC 2024)", "2025.4 무렵\n(ESA 2025년 보고서)"]
    v = [12, 15, 19]
    b = ax.bar(t, v, color=[C4, C3, C1], width=0.55)
    for bb, vv in zip(b, v):
        ax.text(bb.get_x() + bb.get_width() / 2, vv + 0.4, f"{vv}개국", ha="center", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 23)
    ax.set_ylabel("헌장에 서명한 국가 수")
    ax.grid(axis="y", alpha=0.3)
    ax.set_title("제로 데브리 헌장에 서명한 국가 수의 증가", fontsize=10.5, color=C1)
    save(fig, "zero_debris_charter.png")


# ---------------------------------------------------------------- 12. 국가 경감 제도 (COPUOS 개요집)
def compendium():
    regions = {
        "유럽": ["Austria", "Azerbaijan", "Belgium", "Czechia", "Denmark", "Finland", "France", "Germany",
               "Greece", "Hungary", "Italy", "Liechtenstein", "Netherlands", "Poland", "Russian Federation",
               "Slovakia", "Spain", "Switzerland", "Ukraine", "United Kingdom"],
        "아시아·태평양": ["Australia", "India", "Indonesia", "Japan", "Jordan", "Lao PDR", "Myanmar", "Pakistan",
                    "Philippines", "Thailand"],
        "아메리카": ["Argentina", "Brazil", "Canada", "Chile", "Colombia", "Cuba", "Jamaica", "Mexico",
                 "Nicaragua", "Peru", "United States"],
        "아프리카": ["Algeria", "Djibouti", "Morocco", "Nigeria", "Tunisia"],
    }
    n = {k: len(v) for k, v in regions.items()}
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ks = list(n.keys())
    b = ax.barh(ks[::-1], [n[k] for k in ks][::-1], color=[C5, C4, C3, C1])
    for bb, k in zip(b, ks[::-1]):
        ax.text(bb.get_width() + 0.3, bb.get_y() + bb.get_height() / 2, f"{n[k]}", va="center", fontsize=10)
    ax.set_xlabel("개요집에 프로필을 제출한 국가 수")
    ax.set_xlim(0, 24)
    ax.grid(axis="x", alpha=0.3)
    ax.set_title(f"COPUOS 경감 표준 개요집(2025.5)의 국가 프로필 {sum(n.values())}개국 — 지역별", fontsize=10, color=C1)
    save(fig, "compendium_regions.png")


def disposal_rules():
    """LEO 임무 후 궤도 체류 상한(년)의 비교. 각 문서 원문 기준."""
    rows = [
        ("UN COPUOS 경감 가이드라인 (2007)", None, "수치 없음 — '장기 체류 회피'"),
        ("IADC 가이드라인 Rev.4 (2025)", 25, "폐기 성공 확률 90% 이상(목표 99%)"),
        ("미국 정부 ODMSP (2019)", 25, "폐기 성공 확률 0.9 이상(목표 0.99)"),
        ("프랑스 기술규정 (2011)", 25, "통제 재진입 원칙, 폐기 성공 확률 0.9 이상"),
        ("ISO 24113:2023", 25, "25년은 상한, 훨씬 짧게 할 것을 주석으로 강조"),
        ("미국 FCC 규칙 (2022)", 5, "FCC 허가·시장 접근 위성에 적용"),
        ("ESA 경감 요건 (2023)", 5, "폐기 성공 확률 90% 초과"),
    ]
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    y = np.arange(len(rows))[::-1]
    for yi, (name, v, note) in zip(y, rows):
        if v is None:
            ax.barh(yi, 25, color="#eef1f4", edgecolor=C5, lw=0.8, ls="--", height=0.62)
            ax.text(0.6, yi, note, va="center", fontsize=8.3, color="#555")
        else:
            col = C2 if v == 5 else C3
            ax.barh(yi, v, color=col, height=0.62)
            ax.text(v + 0.5, yi, f"{v}년", va="center", fontsize=9, color=col, fontweight="bold")
            ax.text(v + 4.0, yi, note, va="center", fontsize=8.0, color="#333")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    ax.set_xlim(0, 62)
    ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.set_xlabel("LEO 보호 영역의 임무 종료 후 최대 체류 기간(년)")
    ax.xaxis.set_label_coords(25 / 62 / 2, -0.11)
    ax.spines["bottom"].set_bounds(0, 25)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", alpha=0.3)
    save(fig, "disposal_rules.png")


if __name__ == "__main__":
    treaty_trend()
    norm_layers()
    timeline()
    protected_regions()
    geo_reorbit()
    d = load_satcat()
    geo_disposal(d)
    leo_rb(d)
    reentries(d)
    esa_compliance()
    asat()
    zero_debris()
    compendium()
    disposal_rules()
