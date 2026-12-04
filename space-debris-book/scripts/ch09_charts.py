#!/usr/bin/env python3
"""제9장 「재진입과 지상·항공 위험」 그래프·개념도 생성 스크립트.

사용: python3 scripts/ch09_charts.py
입력: data/satcat.csv (CelesTrak SATCAT, 2026-12-02 기준)
출력: images/ch09/*.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch09"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["font.size"] = 10
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
DPI = 200


def save(fig, name):
    fig.savefig(OUT / name, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


# ------------------------------------------------------------------ 데이터
sat = pd.read_csv(ROOT / "data" / "satcat.csv", low_memory=False)
sat = sat[sat.ORBIT_CENTER == "EA"].copy()
sat["DY"] = pd.to_datetime(sat.DECAY_DATE, errors="coerce").dt.year
dec = sat[sat.DY.notna()].copy()
dec["DY"] = dec.DY.astype(int)

# ------------------------------------------------- 1. 연도별 재진입(소멸) 수
def chart_decays_by_year():
    t = dec.groupby(["DY", "OBJECT_TYPE"]).size().unstack(fill_value=0)
    t = t.reindex(range(1957, 2027), fill_value=0)
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    bottom = np.zeros(len(t))
    for col, lab, c in [("PAY", "탑재체(위성 등)", C1), ("R/B", "로켓 동체", C2),
                        ("DEB", "파편", C4), ("UNK", "미상", C5)]:
        v = t[col].values if col in t else np.zeros(len(t))
        ax.bar(t.index, v, bottom=bottom, color=c, width=0.85, label=lab)
        bottom += v
    ax.set_xlim(1956, 2027)
    ax.set_ylabel("재진입·소멸한 목록 물체 수 (개/년)")
    ax.set_xlabel("소멸 연도 (DECAY_DATE)")
    ax.legend(frameon=False, ncol=4, loc="upper left")
    ax.annotate("코스모스 1408 ASAT\n파편 대량 소멸(2022)", xy=(2022, 2500), xytext=(2003, 2150),
                arrowprops=dict(arrowstyle="->", color="#444"), fontsize=8.5, color="#333")
    ax.annotate("2026년은\n12월 3일까지", xy=(2026, 1271), xytext=(2014.5, 1500),
                arrowprops=dict(arrowstyle="->", color="#444"), fontsize=8.5, color="#333")
    ax.grid(axis="y", color="#ddd", lw=0.6)
    save(fig, "decays_by_year.png")


# ------------------------------------------- 2. 탑재체 재진입 중 스타링크 비중
def chart_starlink():
    p = dec[(dec.OBJECT_TYPE == "PAY") & (dec.DY >= 2015)]
    sl = p.OBJECT_NAME.str.startswith("STARLINK", na=False)
    a = p[sl].groupby("DY").size().reindex(range(2015, 2027), fill_value=0)
    b = p[~sl].groupby("DY").size().reindex(range(2015, 2027), fill_value=0)
    rb = dec[(dec.OBJECT_TYPE == "R/B") & (dec.DY >= 2015)].groupby("DY").size().reindex(range(2015, 2027), fill_value=0)
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    x = np.arange(2015, 2027)
    ax.bar(x - 0.2, b.values, 0.4, color=C3, label="기타 탑재체")
    ax.bar(x - 0.2, a.values, 0.4, bottom=b.values, color=C2, label="스타링크 위성")
    ax.bar(x + 0.2, rb.values, 0.4, color=C5, label="로켓 동체")
    for xi, tot, s in zip(x, (a + b).values, a.values):
        if s > 0:
            ax.text(xi - 0.2, tot + 15, f"{100*s/tot:.0f}%", ha="center", fontsize=7.5, color=C2)
    ax.set_xticks(x)
    ax.set_ylabel("재진입한 물체 수 (개/년)")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", color="#ddd", lw=0.6)
    ax.text(2026.45, -150, "*2026년은 12월 3일까지", fontsize=7.5, ha="right", color="#555")
    save(fig, "starlink_reentries.png")
    return a, b, rb


# ------------------------------------------- 3. 경사각별 위도 체류 시간 비율
def band_fraction(inc_deg, edges):
    s = np.sin(np.radians(min(inc_deg, 180 - inc_deg)))
    def F(phi):
        x = np.clip(np.sin(np.radians(phi)) / s, -1, 1)
        return np.arcsin(x) / np.pi + 0.5
    return np.diff(F(edges))


def chart_latitude_exposure():
    edges = np.arange(-90, 91, 2)
    mids = (edges[:-1] + edges[1:]) / 2
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    for inc, lab, c in [(28.5, "28.5°(케이프커내버럴 직접 발사)", C5), (42.8, "42.8°(톈궁 1호)", C2),
                        (51.6, "51.6°(ISS)", C1), (53.0, "53°(스타링크 주력 궤도면)", C3),
                        (97.6, "97.6°(태양동기궤도)", C4)]:
        f = band_fraction(inc, edges) * 100
        ax.plot(mids, f, color=c, lw=1.8, label=lab)
    ax.set_xlim(-90, 90)
    ax.set_xticks(range(-90, 91, 15))
    ax.set_xlabel("위도 (°, 남위 -, 북위 +)")
    ax.set_ylabel("2° 위도대에 머무는 시간 비율 (%)")
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.17))
    ax.grid(color="#e3e3e3", lw=0.6)
    save(fig, "latitude_exposure.png")


# --------------------------------- 4. 최근 재진입 물체의 위도 가중 함수(합산)
def chart_reentry_weight():
    edges = np.arange(-90, 91, 2)
    mids = (edges[:-1] + edges[1:]) / 2
    r = dec[(dec.DY >= 2024) & dec.INCLINATION.notna()]
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    tot_all = None
    for typ, lab, c in [("PAY", "탑재체", C1), ("R/B", "로켓 동체", C2), ("DEB", "파편", C4)]:
        w = np.zeros(len(mids))
        for inc in r[r.OBJECT_TYPE == typ].INCLINATION.values:
            w += band_fraction(float(inc), edges)
        ax.plot(mids, w, color=c, lw=1.8, label=f"{lab} ({(r.OBJECT_TYPE == typ).sum():,}개)")
    ax.set_xlim(-90, 90)
    ax.set_xticks(range(-90, 91, 15))
    ax.set_xlabel("위도 (°)")
    ax.set_ylabel("2° 위도대별 기대 재진입 수 (개)")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.grid(color="#e3e3e3", lw=0.6)
    save(fig, "reentry_latitude_weight.png")
    return r.OBJECT_TYPE.value_counts()


# --------------------------- 5. 탄도계수에 따른 궤도 감쇠(지수 대기 모델 개념 계산)
# 정적 지수 대기: (기준고도 km, 기준밀도 kg/m3, 척도고도 km). 태양활동 변화는 무시.
ATM = [(100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
       (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523),
       (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546),
       (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
       (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
       (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64)]


def rho(h):
    base = ATM[0]
    for row in ATM:
        if h >= row[0]:
            base = row
    h0, r0, H = base
    return r0 * np.exp(-(h - h0) / H)


def decay(h0_km, B, dt=600.0):
    mu, Re = 3.986004418e14, 6378.137e3
    a = Re + h0_km * 1e3
    t, hs, ts = 0.0, [], []
    while a - Re > 120e3 and t < 40 * 365.25 * 86400:
        h = (a - Re) / 1e3
        hs.append(h); ts.append(t / 86400)
        dadt = -np.sqrt(mu * a) * rho(h) / B
        step = dt if h < 200 else dt * 12
        a += dadt * step
        t += step
    return np.array(ts), np.array(hs)


def chart_decay():
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    res = {}
    for B, c in [(25, C2), (50, C3), (100, C1), (200, C5)]:
        t, h = decay(400, B)
        ax.plot(t, h, color=c, lw=1.9, label=f"B = {B} kg/m²  (약 {t[-1]:.0f}일)")
        res[B] = t[-1]
    ax.axhline(120, color="#888", lw=0.8, ls="--")
    ax.text(330, 124, "약 120 km: 대기권 진입 경계(계산 종료)", fontsize=8, color="#555")
    ax.set_xlabel("경과 시간 (일)")
    ax.set_ylabel("원궤도 고도 (km)")
    ax.set_ylim(100, 410)
    ax.legend(frameon=False, fontsize=8.5, title="탄도계수 B = m/(C_D·A)", title_fontsize=8.5,
              loc="upper right")
    ax.grid(color="#e3e3e3", lw=0.6)
    save(fig, "decay_ballistic.png")
    return res


# ------------------------------------------- 6. 재진입 시점 예측 불확실성 깔때기
def chart_uncertainty():
    T = np.linspace(0.05, 10, 400)            # 남은 시간(일)
    w = 0.2 * T * 24                          # ±20% (시간)
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.fill_between(T, -w, w, color=C4, alpha=0.35, lw=0, label="±20% 경험칙")
    ax.fill_between(T, -w / 2, w / 2, color=C3, alpha=0.45, lw=0, label="±10%")
    ax.plot([2 / 24], [25 / 60], "o", color=C2)
    ax.annotate("NASA 사례 통계: 재진입 2시간 전에도\n평균 ±25분(지상 궤적 약 ±12,000 km)",
                xy=(2 / 24, 25 / 60), xytext=(4.6, 33), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color="#444"))
    ax.set_xlim(10, 0)
    ax.set_xlabel("재진입까지 남은 시간 (일)")
    ax.set_ylabel("예측 시각의 불확실 폭 (± 시간)")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.grid(color="#e3e3e3", lw=0.6)
    sec = ax.secondary_yaxis("right", functions=(lambda h: h * 7.6 * 3.6, lambda d: d / (7.6 * 3.6)))
    sec.set_ylabel("궤도 진행 거리 환산 (× 1,000 km)")
    save(fig, "prediction_uncertainty.png")


# ------------------------------------------------ 7. 재진입 고도별 사건 개념도
def chart_altitude_schematic():
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 135)
    ax.spines["bottom"].set_visible(False); ax.set_xticks([])
    ax.set_ylabel("고도 (km)")
    grad = np.linspace(0, 1, 200).reshape(-1, 1)
    ax.imshow(grad, extent=[0, 1.1, 0, 135], aspect="auto", cmap="Blues", origin="upper", alpha=0.8)
    ax.axhspan(72, 84, xmin=0.11, color=C2, alpha=0.15)
    items = [
        (122, "약 120~122 km  대기권 진입 경계(entry interface) — 속도 약 7.8 km/s(약 28,000 km/h)", C1),
        (110, "약 110 km 이하  공력가열·감속 본격화(지상 도달까지 약 10분)", C1),
        (92, "90~95 km  태양전지판 등 돌출부가 굽힘 하중으로 떨어져 나감", C3),
        (78, "84~72 km  본체 구조 파괴(공칭 분해 고도 78 km)", C2),
        (60, "분해 후 개별 부품 가열 — 알루미늄 등 저융점 부품은 대부분 소멸(demise)", C3),
        (40, "티타늄·스테인리스강·베릴륨·탄소복합재·유리 등은 살아남을 수 있음", C2),
        (20, "하층 대기: 감속을 마친 파편이 종단속도로 거의 수직에 가깝게 낙하", C1),
        (4, "지표 충돌 — 운동에너지 15 J 이상 파편만 인명 위험 평가에 산입", "#7a1f1f"),
    ]
    for y, txt, c in items:
        ax.plot([1.15, 1.6], [y, y], color=c, lw=1.4)
        ax.plot([1.15], [y], "o", color=c, ms=4)
        ax.text(1.7, y, txt, va="center", fontsize=8.6, color="#222")
    ax.set_yticks(range(0, 131, 10))
    save(fig, "reentry_altitudes.png")


# --------------------------------------------------- 8. 주요 재진입 사건 연표
def chart_timeline():
    # (연도, 라벨, 종류, 라벨 높이, 라벨 x 위치)
    ev = [
        (1978.07, "코스모스 954\n(캐나다, 원자로)", "u", 1.0, 1978.07),
        (1979.53, "스카이랩\n(서호주)", "u", -1.0, 1979.53),
        (1991.10, "살류트 7/코스모스 1686\n(아르헨티나)", "u", 1.9, 1991.10),
        (1997.06, "델타 II 2단\n(텍사스·오클라호마)", "u", -1.9, 1997.06),
        (2001.22, "미르 통제 폐기\n(남태평양)", "c", 1.0, 2001.22),
        (2003.09, "컬럼비아호 사고\n(텍사스·루이지애나)", "x", -1.0, 2003.09),
        (2008.74, "ATV-1 통제 재진입", "c", 1.9, 2008.74),
        (2011.73, "UARS·ROSAT", "u", -1.9, 2011.73),
        (2018.25, "톈궁 1호\n(남태평양)", "u", 1.0, 2016.3),
        (2020.36, "창정 5B Y1\n(코트디부아르 잔해)", "u", -1.0, 2020.36),
        (2022.52, "드래건 트렁크(호주)·\n창정 5B Y3", "u", 1.9, 2022.52),
        (2022.84, "창정 5B Y4\n(유럽 공역 통제)", "u", -1.9, 2022.84),
        (2024.14, "ERS-2(북태평양)·\nISS 배터리 팔레트(플로리다)", "u", 1.0, 2028.3),
        (2030.6, "ISS 통제 폐기\n(계획)", "c", -1.0, 2031.0),
    ]
    fig, ax = plt.subplots(figsize=(7.8, 3.6))
    ax.axhline(0, color="#555", lw=1)
    cols = {"u": C2, "c": C3, "x": "#7a1f1f"}
    for x, lab, k, lv, lx in ev:
        ax.plot([x, lx], [0, lv * 0.82], color=cols[k], lw=0.9)
        ax.plot(x, 0, "o", color=cols[k], ms=6)
        ax.text(lx, lv, lab, ha="center", va="center", fontsize=7.6,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=cols[k], lw=0.8))
    ax.set_xlim(1973, 2036); ax.set_ylim(-2.5, 2.5)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xticks(range(1975, 2036, 5))
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", color=C2, label="비통제 재진입"),
         Line2D([], [], marker="o", ls="", color=C3, label="통제 재진입"),
         Line2D([], [], marker="o", ls="", color="#7a1f1f", label="유인 귀환 중 사고")]
    ax.legend(handles=h, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.28), fontsize=8.5)
    save(fig, "timeline.png")


# ----------------------------------- 9. 파편 수에 따른 잔해 사상면적(DCA) 변화
def chart_dca():
    N = np.arange(1, 61)
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    for Atot, c in [(0.5, C4), (2.0, C3), (5.0, C1)]:
        Ai = Atot / N
        dca = N * (0.6 + np.sqrt(Ai)) ** 2
        ax.plot(N, dca, color=c, lw=1.9, label=f"살아남은 파편 단면적 합계 {Atot} m²")
    ax.set_xlabel("지상에 도달한 파편 수 N (같은 크기로 나뉜다고 가정)")
    ax.set_ylabel("잔해 사상면적 DCA (m²)")
    ax.legend(frameon=False, fontsize=8.5)
    ax.grid(color="#e3e3e3", lw=0.6)
    save(fig, "dca_fragments.png")


if __name__ == "__main__":
    chart_decays_by_year()
    a, b, rb = chart_starlink()
    print("starlink", a.to_dict()); print("other pay", b.to_dict()); print("rb", rb.to_dict())
    chart_latitude_exposure()
    print(chart_reentry_weight())
    print("decay days", chart_decay())
    chart_uncertainty()
    chart_altitude_schematic()
    chart_timeline()
    chart_dca()
