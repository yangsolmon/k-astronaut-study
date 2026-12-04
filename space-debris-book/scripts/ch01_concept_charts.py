#!/usr/bin/env python3
"""제1장 개념도·수치 그래프.

  orbit_regions.png  궤도 영역과 IADC 보호영역(A: LEO, B: GEO ±200 km, 위도 ±15°) 개념도
  size_counts.png    크기별 우주 쓰레기 추정 개수(누적, 로그 눈금)
                     - 10 cm 이상 50,000개 이상, 1 cm 이상 120만 개 이상: ESA Space Environment Report 2025 웹 요약
                     - 1 mm 급 약 1억 개: NASA ODPO, ODQN Vol.30 Iss.1&2 (2026), p.1
                     - 목록화 물체 35,332개: CelesTrak SATCAT(2026-12-02) 분석(지구 궤도 잔류)
  kinetic_energy.png 알루미늄 구(밀도 2.7 g/cm3)가 10 km/s로 충돌할 때의 운동에너지 (단순 물리 계산)
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch01"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C_MAIN, C_ACC, C_BLUE, C_LBLUE, C_GREY = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
RE = 6378.0


def orbit_regions():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 4.1), dpi=200, gridspec_kw={"width_ratios": [1.05, 1]})
    # (가) 축척 단면도
    R_geo = RE + 35786
    a1.set_aspect("equal")
    lim = R_geo * 1.12
    a1.set_xlim(-lim, lim); a1.set_ylim(-lim, lim)
    a1.axis("off")
    # GEO 보호영역 B: 위도 ±15°, 고도 GEO±200 km  (두께를 보이게 과장하지 않고 띠 폭 표시)
    for ang in (0, 180):
        a1.add_patch(Wedge((0, 0), R_geo + 200, ang - 15, ang + 15, width=400, color=C_ACC, alpha=0.9))
        a1.add_patch(Wedge((0, 0), R_geo + 200, ang - 15, ang + 15, width=R_geo - RE, color=C_ACC, alpha=0.06))
    # MEO 대표: GNSS 고도 약 20,000 km 부근
    a1.add_patch(Circle((0, 0), RE + 20200, fill=False, ls="--", lw=0.8, color=C_BLUE))
    a1.add_patch(Circle((0, 0), R_geo, fill=False, ls=":", lw=0.8, color=C_GREY))
    # LEO 보호영역 A
    a1.add_patch(Circle((0, 0), RE + 2000, color=C_LBLUE, alpha=0.8))
    a1.add_patch(Circle((0, 0), RE, color=C_MAIN))
    a1.text(0, 0, "지구", color="white", ha="center", va="center", fontsize=8)
    a1.annotate("영역 A: LEO\n(고도 2,000 km 이하)", xy=(RE + 1500, RE * 0.3), xytext=(14000, 23000),
                fontsize=8, color=C_MAIN, arrowprops=dict(arrowstyle="-", color=C_MAIN, lw=0.6))
    a1.annotate("영역 B: GEO\n(35,786 km ±200 km,\n위도 ±15°)", xy=(R_geo, 3000), xytext=(8000, -42000),
                fontsize=8, color=C_ACC, arrowprops=dict(arrowstyle="-", color=C_ACC, lw=0.6))
    a1.text(-0.73 * (RE + 20200), 0.73 * (RE + 20200), "MEO\n(GNSS 약 2만 km)", fontsize=7.5, color=C_BLUE,
            ha="right", va="bottom")
    a1.set_title("(가) 축척대로 그린 궤도 영역 단면", fontsize=9.5, color=C_MAIN)
    # (나) 고도 사다리 (로그)
    items = [("국제우주정거장(ISS)", 420), ("스타링크 주력 궤도", 550), ("태양동기궤도 지구관측", 700),
             ("이리듐·코스모스 충돌(2009)", 776), ("LEO 상한(IADC 영역 A)", 2000),
             ("GPS 위성", 20200), ("정지궤도(GEO)", 35786)]
    a2.set_yscale("log")
    a2.set_ylim(250, 80000)
    a2.set_xlim(0, 1)
    a2.axhspan(250, 2000, color=C_LBLUE, alpha=0.35)
    a2.axhspan(2000, 35586, color=C_BLUE, alpha=0.08)
    a2.axhspan(35586, 35986, color=C_ACC, alpha=0.6)
    a2.text(0.97, 1500, "LEO", ha="right", fontsize=9, color=C_MAIN, fontweight="bold")
    a2.text(0.97, 6000, "MEO", ha="right", fontsize=9, color=C_BLUE, fontweight="bold")
    a2.text(0.97, 50000, "GEO 위쪽(HEO 원지점 등)", ha="right", fontsize=8, color=C_GREY)
    ylab = {420: 330, 550: 470, 700: 640, 776: 880}
    for name, h in items:
        yl = ylab.get(h, h)
        a2.plot([0.05, 0.15], [h, h], color=C_MAIN, lw=1)
        a2.plot([0.15, 0.2], [h, yl], color=C_MAIN, lw=0.5)
        a2.text(0.21, yl, f"{name}  {h:,} km", va="center", fontsize=7.6, color=C_MAIN)
    a2.set_xticks([])
    a2.set_ylabel("고도 (km, 로그 눈금)")
    for s in ["top", "right", "bottom"]:
        a2.spines[s].set_visible(False)
    a2.set_title("(나) 대표적인 궤도 고도", fontsize=9.5, color=C_MAIN)
    fig.tight_layout()
    fig.savefig(OUT / "orbit_regions.png")
    plt.close(fig)


def size_counts():
    labels = ["1 mm 이상\n(밀리미터급)", "1 cm 이상", "10 cm 이상", "목록화되어 궤도에\n남은 물체(2026.12)"]
    vals = [1.0e8, 1.2e6, 5.0e4, 35332]
    txt = ["약 1억 개 (NASA, 2026)", "120만 개 이상 (ESA, 2025)", "5만 개 이상 (ESA, 2025)", "35,332개 (SATCAT 분석)"]
    cols = [C_GREY, C_LBLUE, C_BLUE, C_ACC]
    fig, ax = plt.subplots(figsize=(7.5, 2.8), dpi=200)
    y = np.arange(len(vals))[::-1]
    ax.barh(y, vals, color=cols, height=0.6)
    for yy, v, t in zip(y, vals, txt):
        ax.text(v * 1.25, yy, t, va="center", fontsize=9, color=C_MAIN)
    ax.set_xscale("log")
    ax.set_xlim(1e3, 1e11)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("추정 개수 (로그 눈금)")
    ax.set_title("크기별 우주 쓰레기 추정 개수(누적)", fontsize=11, color=C_MAIN)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#e2e2e2", lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "size_counts.png")
    plt.close(fig)


def kinetic_energy():
    rho = 2700.0  # kg/m3, 알루미늄
    v = 10_000.0  # m/s
    d = np.logspace(-4, -1, 200)  # 0.1 mm ~ 10 cm
    m = rho * np.pi / 6 * d ** 3
    E = 0.5 * m * v ** 2
    fig, ax = plt.subplots(figsize=(7.5, 3.3), dpi=200)
    ax.loglog(d * 100, E, color=C_MAIN, lw=2.2)
    refs = [(4.184e3, "TNT 1 g의 폭발 에너지 (4.2 kJ)"), (4.184e6, "TNT 1 kg (4.2 MJ)"),
            (0.5 * 1500 * (100 / 3.6) ** 2, "1.5 t 승용차가 시속 100 km로 달릴 때 (0.58 MJ)"),
            (0.5 * 0.004 * 900 ** 2, "4 g 소총탄, 초속 900 m (1.6 kJ)")]
    for e, t in refs:
        ax.axhline(e, color=C_ACC, lw=0.8, ls="--")
        ax.text(0.0105, e * (0.42 if "소총탄" in t else 1.25), t, fontsize=7.8, color=C_ACC)
    labs = {0.1: "지름 1 mm (1.4 mg) → 약 71 J", 1: "지름 1 cm (1.4 g) → 약 71 kJ",
            10: "지름 10 cm (1.4 kg) → 약 71 MJ"}
    for dd in [0.1, 1, 10]:
        mm = rho * np.pi / 6 * (dd / 100) ** 3
        ee = 0.5 * mm * v ** 2
        ax.plot(dd, ee, "o", color=C_BLUE)
        ax.annotate(labs[dd], (dd, ee), xytext=(-12, 10), textcoords="offset points", fontsize=8.2,
                    color=C_BLUE, ha="right", fontweight="bold")
    from matplotlib.ticker import FuncFormatter
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f"{x:g}"))
    def efmt(y, p):
        for f, u in ((1e6, "MJ"), (1e3, "kJ"), (1, "J")):
            if y >= f:
                return f"{y / f:g} {u}"
        return f"{y:g} J"
    ax.yaxis.set_major_formatter(FuncFormatter(efmt))
    ax.set_xlim(0.01, 10)
    ax.set_ylim(1e-1, 3e8)
    ax.set_xlabel("알루미늄 구의 지름 (cm, 로그 눈금)")
    ax.set_ylabel("운동에너지 (로그 눈금)")
    ax.set_title("초속 10 km로 부딪치는 알루미늄 구의 운동에너지", fontsize=11, color=C_MAIN)
    ax.grid(which="major", color="#e2e2e2", lw=0.6)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "kinetic_energy.png")
    plt.close(fig)


if __name__ == "__main__":
    orbit_regions()
    size_counts()
    kinetic_energy()
    print("done")
