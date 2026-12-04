#!/usr/bin/env python3
"""제7장 「환경 모델링과 위험 평가」 그래프 생성 스크립트.

python3 scripts/ch07_charts.py  → images/ch07/*.png

* satcat 기반 그림: data/satcat.csv (CelesTrak SATCAT, 2026-12-02)
* 문헌 수치 재작성 그림: 각 함수 주석에 출처 명시
* '저자 예시 모델' 그림: 실제 환경 예측이 아니라 개념 설명용 단순 모델
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch07"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = ["NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10
C0, C1, C2, C3, C4 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
RE = 6378.137
MU = 398600.4418


SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def _logtick(v, pos=None):
    if v <= 0:
        return ""
    e = np.log10(v)
    if abs(e - round(e)) > 1e-6:
        return ""
    return "10" + str(int(round(e))).translate(SUP)


def logfmt(*axes, which="y"):
    from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
    for ax in axes:
        for nm in which:
            a = ax.yaxis if nm == "y" else ax.xaxis
            a.set_major_locator(LogLocator(base=10, numticks=12))
            a.set_major_formatter(FuncFormatter(_logtick))
            a.set_minor_formatter(NullFormatter())


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("저장:", name)


# ---------------------------------------------------------------- satcat
def load_onorbit():
    d = pd.read_csv(ROOT / "data" / "satcat.csv")
    d = d[d.DECAY_DATE.isna() & (d.ORBIT_CENTER == "EA")]
    d = d[d.PERIGEE.notna() & d.APOGEE.notna() & (d.PERIGEE > 100)]
    return d


def radial_samples(hp, ha, n=180):
    """각 궤도에서 평균근점이각을 균일하게 표본 추출해 고도(km) 배열을 반환."""
    rp = RE + np.asarray(hp, float)
    ra = RE + np.asarray(ha, float)
    a = (rp + ra) / 2
    e = (ra - rp) / (ra + rp)
    M = (np.arange(n) + 0.5) / n * 2 * np.pi
    E = np.tile(M, (len(a), 1))
    for _ in range(25):
        E = E - (E - e[:, None] * np.sin(E) - M) / (1 - e[:, None] * np.cos(E))
    r = a[:, None] * (1 - e[:, None] * np.cos(E))
    return r - RE


def classify(d):
    act = (d.OBJECT_TYPE == "PAY") & d.OPS_STATUS_CODE.isin(["+", "P", "B", "S", "X"])
    cls = np.where(act, "운용 위성",
          np.where(d.OBJECT_TYPE == "PAY", "비운용 위성",
          np.where(d.OBJECT_TYPE == "R/B", "로켓 상단", "파편·기타")))
    return cls


def fig_spatial_density():
    d = load_onorbit()
    d = d[d.PERIGEE < 2100]
    cls = classify(d)
    edges = np.arange(200, 2001, 10)
    rin, rout = RE + edges[:-1], RE + edges[1:]
    vol = 4 / 3 * np.pi * (rout ** 3 - rin ** 3)
    mids = (edges[:-1] + edges[1:]) / 2
    res = {}
    for c in ["운용 위성", "비운용 위성", "로켓 상단", "파편·기타"]:
        sub = d[cls == c]
        h = radial_samples(sub.PERIGEE.values, sub.APOGEE.values)
        cnt, _ = np.histogram(h.ravel(), bins=edges)
        res[c] = cnt / h.shape[1] / vol
    tot = sum(res.values())
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.semilogy(mids, tot, color=C0, lw=2.0, label="전체")
    cols = {"운용 위성": C2, "비운용 위성": C4, "로켓 상단": C1, "파편·기타": "#7a2e8a"}
    for c, v in res.items():
        ax.semilogy(mids, np.where(v > 0, v, np.nan), color=cols[c], lw=1.0, label=c)
    ax.set_xlim(200, 2000); ax.set_ylim(1e-11, 2e-6)
    logfmt(ax)
    ax.set_xlabel("고도 (km)")
    ax.set_ylabel("공간밀도 (개/km³)")
    ax.grid(alpha=0.3)
    ax.legend(frameon=False, ncol=2)
    ax.set_title("공개 목록 물체의 고도별 공간밀도 (10 km 구간)", fontsize=11)
    save(fig, "spatial_density.png")
    # 표용 요약값
    for hq in (400, 550, 800, 1200):
        i = np.argmin(abs(mids - hq))
        print(f"  {hq} km: 전체 {tot[i]:.2e} /km3, 운용 {res['운용 위성'][i]:.2e}, 파편 {res['파편·기타'][i]:.2e}")
    i = np.argmax(tot)
    print("  최대 밀도 고도", mids[i], tot[i])
    print("  물체 수", len(d), pd.Series(cls).value_counts().to_dict())
    return mids, tot


def fig_flux_vs_alt(mids, tot):
    """입자-상자 근사: 플럭스 F = n·v_rel, 연간 충돌 기대값 = F·A·T."""
    vrel = 10.0  # km/s, LEO 평균 상대속도의 대표값(저자 가정)
    sec_yr = 3.15576e7
    flux = tot * vrel * sec_yr / 1e6  # 개/(m²·년)  (km² → m²: 1e6)
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    ax.semilogy(mids, flux, color=C0, lw=1.8)
    ax.set_xlim(200, 2000)
    ax.set_xlabel("고도 (km)")
    ax.set_ylabel("플럭스 (개 / m² / 년)")
    ax2 = ax.twinx()
    A = 10.0  # m²
    ax2.semilogy(mids, flux * A, alpha=0)
    ax2.set_ylim(np.array(ax.get_ylim()) * A)
    ax2.set_ylabel("단면적 10 m² 위성의 연간 충돌 기대값")
    logfmt(ax, ax2)
    ax.grid(alpha=0.3, which="both")
    ax.set_title("목록 물체(약 10 cm 이상)와의 충돌 플럭스 근사 (v_rel = 10 km/s 가정)", fontsize=10.5)
    save(fig, "flux_vs_alt.png")
    for hq in (400, 550, 800):
        i = np.argmin(abs(mids - hq))
        print(f"  flux {hq} km: {flux[i]:.2e} /m2/yr; 10 m2 -> {flux[i]*A:.2e}/yr, 1/that={1/(flux[i]*A):.0f} yr")


# ---------------------------------------------------------------- 개념도
def fig_box_concept():
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.6); ax.axis("off")
    rng = np.random.default_rng(3)
    ax.add_patch(Rectangle((0.3, 0.4), 5.2, 3.8, fill=False, ec=C0, lw=1.6))
    ax.text(2.9, 4.33, "부피 V 인 고도 껍질(셀) 안의 물체 N 개 → 공간밀도 n = N / V", ha="center", fontsize=9.5, color=C0)
    xs = rng.uniform(0.5, 5.3, 70); ys = rng.uniform(0.55, 4.05, 70)
    ax.scatter(xs, ys, s=7, color=C4)
    # 목표 위성과 휩쓴 원통
    ax.add_patch(Rectangle((1.0, 1.95), 3.6, 0.7, fc=C3, alpha=0.25, ec=C2, lw=1))
    ax.add_patch(Circle((1.0, 2.3), 0.35, fc="white", ec=C2, lw=1.2))
    ax.add_patch(Circle((4.6, 2.3), 0.35, fc=C1, ec=C1, lw=1.2, alpha=0.85))
    ax.annotate("", xy=(4.2, 2.3), xytext=(1.4, 2.3), arrowprops=dict(arrowstyle="->", color=C2, lw=1.4))
    ax.text(2.8, 2.75, "v_rel · Δt", ha="center", color=C2, fontsize=9.5)
    ax.text(4.6, 1.65, "단면적 σ", ha="center", color=C1, fontsize=9)
    ax.text(7.75, 3.55, "휩쓴 부피 = σ · v_rel · Δt", ha="center", fontsize=10.5, color=C0)
    ax.text(7.75, 2.85, "기대 충돌 수  λ = n · σ · v_rel · Δt", ha="center", fontsize=10.5, color=C0)
    ax.text(7.75, 2.15, "충돌 확률  P = 1 − exp(−λ)", ha="center", fontsize=10.5, color=C0)
    ax.text(7.75, 1.45, "물체 쌍 전체의 충돌률 ∝ N² / V", ha="center", fontsize=10.5, color=C1)
    ax.text(7.75, 0.8, "(N이 2배 → 충돌률 약 4배)", ha="center", fontsize=9.5, color="#444")
    save(fig, "pib_concept.png")


def fig_impact_velocity():
    h = np.array([400, 550, 800, 1200])
    th = np.linspace(0, 180, 361)
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    cols = [C2, C0, C1, "#7a2e8a"]
    for hh, c in zip(h, cols):
        v = np.sqrt(MU / (RE + hh))
        ax.plot(th, 2 * v * np.sin(np.radians(th) / 2), color=c, lw=1.6, label=f"{hh} km (궤도속도 {v:.2f} km/s)")
    ax.axhline(11.7, color=C4, ls="--", lw=1)
    ax.text(3, 11.85, "이리듐 33–코스모스 2251 충돌 속도 11.7 km/s (ESA)", fontsize=8.5, color="#555")
    ax.set_xlim(0, 180); ax.set_ylim(0, 16.5)
    ax.set_xlabel("두 원궤도 속도 벡터 사이의 교차각 θ (도)")
    ax.set_ylabel("상대(충돌) 속도 (km/s)")
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    ax.grid(alpha=0.3)
    ax.set_title("같은 고도 원궤도끼리의 상대속도  v_rel = 2 v sin(θ/2)", fontsize=10.5)
    save(fig, "impact_velocity.png")


# ---------------------------------------------------------------- 저자 예시 모델
P = dict(V=1.95e11, sig=1e-5, v=10.0, F_II=1000.0, F_IN=300.0, tauD=400.0, tauN=100.0, life=8.0)
K = P["sig"] * P["v"] * 3.15576e7 / P["V"]  # 쌍당 연간 충돌률


def rates(S, D, N, lam, pmd, adr):
    I = S + D
    cII = 0.5 * K * I * I
    cIN = K * I * N
    dS = lam - S / P["life"]
    dD = (1 - pmd) * S / P["life"] - D / P["tauD"] - 2 * cII * D / max(I, 1e-9) - cIN * D / max(I, 1e-9) - adr * (D > 1)
    dN = P["F_II"] * cII + P["F_IN"] * cIN - N / P["tauN"]
    return dS, dD, dN, cII + cIN


SCEN = [
    ("발사 중단(초기 상태 그대로)", 0.0, 0.0, 0.0, C4),
    ("현행 유지: 연 60개 투입, 폐기 준수 30%", 60.0, 0.3, 0.0, C1),
    ("준수 개선: 연 60개 투입, 폐기 준수 90%", 60.0, 0.9, 0.0, C2),
    ("준수 90% + 능동 제거 연 5개", 60.0, 0.9, 5.0, C0),
    ("준수 90% + 능동 제거 연 10개", 60.0, 0.9, 10.0, "#2e8a57"),
]
INIT = (400.0, 1800.0, 4500.0)


def integrate(lam, pmd, adr, years=200, dt=0.1):
    S, D, N = INIT
    out = []
    cum = 0.0
    for k in range(int(years / dt) + 1):
        out.append((k * dt, S, D, N, cum))
        dS, dD, dN, c = rates(S, D, N, lam, pmd, adr)
        S += dS * dt; D = max(D + dD * dt, 0); N = max(N + dN * dt, 0); cum += c * dt
    return np.array(out)


def fig_toy_scenarios():
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.7))
    for name, lam, pmd, adr, c in SCEN:
        r = integrate(lam, pmd, adr)
        axs[0].plot(2026 + r[:, 0], r[:, 1] + r[:, 2] + r[:, 3], color=c, lw=1.7, label=name)
        axs[1].plot(2026 + r[:, 0], r[:, 4], color=c, lw=1.7)
        print(f"  {name}: 200년 후 총수 {r[-1,1]+r[-1,2]+r[-1,3]:.0f}, 누적충돌 {r[-1,4]:.1f}")
    axs[0].set_ylabel("물체 수 (가상 고도 껍질)")
    axs[0].set_yscale("log"); axs[1].set_yscale("log"); logfmt(axs[0], axs[1])
    axs[1].set_ylim(1, 3000)
    axs[1].set_ylabel("누적 충돌 횟수")
    for a in axs:
        a.set_xlabel("연도"); a.grid(alpha=0.3); a.set_xlim(2026, 2226)
    axs[0].legend(frameon=False, fontsize=7.2, loc="upper left")
    fig.suptitle("저자 예시 모델: 단일 고도 껍질 입자-상자 모델의 시나리오 비교 (개념 설명용)", fontsize=10.5)
    fig.tight_layout()
    save(fig, "toy_scenarios.png")


def fig_monte_carlo():
    rng = np.random.default_rng(2026)
    lam, pmd, adr = 60.0, 0.9, 0.0
    dt = 0.25
    runs = 300
    T = int(200 / dt)
    finals, trajs = [], []
    for r_ in range(runs):
        S, D, N = INIT
        tr = []
        for k in range(T + 1):
            tr.append(S + D + N)
            I = S + D
            cII = 0.5 * K * I * I * dt
            cIN = K * I * N * dt
            nII = rng.poisson(cII); nIN = rng.poisson(cIN)
            S += (lam - S / P["life"]) * dt
            D += ((1 - pmd) * (S / P["life"]) - D / P["tauD"]) * dt - 2 * nII - nIN
            D = max(D, 0)
            N += P["F_II"] * nII + P["F_IN"] * nIN - N / P["tauN"] * dt
        finals.append(tr[-1]); trajs.append(tr)
    trajs = np.array(trajs); t = 2026 + np.arange(T + 1) * dt
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.6), gridspec_kw=dict(width_ratios=[1.6, 1]))
    for tr in trajs[:40]:
        axs[0].plot(t, tr, color=C3, lw=0.5, alpha=0.6)
    axs[0].plot(t, trajs.mean(0), color=C0, lw=2, label=f"{runs}회 평균")
    axs[0].plot(t, np.percentile(trajs, 5, 0), color=C1, lw=1, ls="--", label="5·95 백분위")
    axs[0].plot(t, np.percentile(trajs, 95, 0), color=C1, lw=1, ls="--")
    axs[0].set_xlabel("연도"); axs[0].set_ylabel("물체 수"); axs[0].grid(alpha=0.3)
    axs[0].legend(frameon=False, fontsize=8)
    axs[1].hist(finals, bins=30, color=C2, alpha=0.85)
    axs[1].axvline(np.mean(finals), color=C0, lw=1.6)
    axs[1].axvline(np.median(finals), color=C1, lw=1.2, ls="--")
    axs[1].set_xlabel("200년 후 물체 수"); axs[1].set_ylabel("실행 횟수")
    fig.suptitle("저자 예시 모델의 몬테카를로 실행 (준수 90% 시나리오, 개별 실행 40개 표시)", fontsize=10.5)
    fig.tight_layout()
    save(fig, "monte_carlo.png")
    print("  MC 평균", np.mean(finals), "중앙", np.median(finals), "min", min(finals), "max", max(finals))


def fig_critical_density():
    """dN/dt = a + (b·I − 1/τ)·N : 증식계수 b·I 가 제거율 1/τ 를 넘으면 무한 증가."""
    tau = P["tauN"]
    b = P["F_IN"] * K
    Ic = 1 / (b * tau)
    N = np.linspace(0, 20000, 300)
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.6))
    for f, c, lab in [(0.6, C2, "I = 0.6 Ic (임계 이하)"), (1.0, C4, "I = Ic (임계)"), (1.4, C1, "I = 1.4 Ic (임계 초과)")]:
        I = f * Ic
        a = P["F_II"] * 0.5 * K * I * I
        axs[0].plot(N, a + (b * I - 1 / tau) * N, color=c, lw=1.7, label=lab)
    axs[0].axhline(0, color="k", lw=0.8)
    axs[0].set_xlabel("파편 수 N"); axs[0].set_ylabel("파편 증가율 dN/dt (개/년)")
    axs[0].legend(frameon=False, fontsize=8); axs[0].grid(alpha=0.3)
    axs[0].set_title("파편 수지(收支)와 임계점", fontsize=10)
    yrs = np.linspace(0, 200, 400)
    for f, c in [(0.6, C2), (1.0, C4), (1.4, C1)]:
        I = f * Ic
        a = P["F_II"] * 0.5 * K * I * I
        g = b * I - 1 / tau
        N0 = 4000.0
        Nt = N0 + a * yrs if abs(g) < 1e-12 else (N0 + a / g) * np.exp(g * yrs) - a / g
        axs[1].plot(yrs, Nt, color=c, lw=1.7)
    axs[1].set_yscale("log"); logfmt(axs[1]); axs[1].set_xlabel("경과 연수"); axs[1].set_ylabel("파편 수 N")
    axs[1].grid(alpha=0.3, which="both"); axs[1].set_title("intact 수를 고정했을 때의 시간 변화", fontsize=10)
    fig.suptitle(f"저자 예시: 케슬러 임계밀도 개념 (이 모델의 임계 intact 수 Ic ≈ {Ic:,.0f}개)", fontsize=10.5)
    fig.tight_layout()
    save(fig, "critical_density.png")


# ---------------------------------------------------------------- 문헌 수치 재작성
def fig_pmd_rules():
    """자료: NASA ODPO, ODQN 24-1 (2020) p.5 Figure 3 — 200년 후 LEO(>10 cm) 유효 물체 수 증가율."""
    lab = ["폐기 조치 없음\n(비경감)", "100년 규칙", "50년 규칙", "25년 규칙", "5년 규칙"]
    val = [330, 160, 130, 110, 100]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    bars = ax.bar(lab, val, color=[C1, C4, C3, C2, C0], width=0.6)
    for b_, v in zip(bars, val):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 6, f"+{v}%", ha="center", fontsize=10, color=C0)
    ax.set_ylabel("200년 뒤 증가율 (%)"); ax.set_ylim(0, 370)
    ax.grid(axis="y", alpha=0.3)
    ax.set_title("LEGEND: 임무 후 폐기 규칙별 LEO 물체(10 cm 이상) 증가 (준수율 90%, 폭발 포함)", fontsize=10)
    save(fig, "pmd_rules.png")


def fig_health_index():
    """자료: ESA (2025-10-22, 2026-09-14) 건강지수 기사. 1=지속가능 임계, 2014 기준 전망 약 3,
    2025 보고서 약 4, 2026 보고서 약 50."""
    lab = ["지속가능 임계값", "2014년 기준의\n장기 전망", "2025년 보고서\n(2024년 말 자료)", "2026년 보고서\n(2025년 말 자료)"]
    val = [1, 3, 4, 50]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    bars = ax.bar(lab, val, color=[C4, C3, C2, C1], width=0.58)
    ax.set_yscale("log"); ax.set_ylim(0.5, 120)
    from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter
    ax.yaxis.set_major_locator(FixedLocator([1, 3, 10, 30, 100])); ax.yaxis.set_major_formatter(FixedFormatter(["1", "3", "10", "30", "100"]))
    ax.yaxis.set_minor_formatter(NullFormatter())
    for b_, v in zip(bars, val):
        ax.text(b_.get_x() + b_.get_width() / 2, v * 1.12, f"약 {v}" if v > 1 else "1", ha="center", fontsize=10, color=C0)
    ax.axhline(1, color=C0, lw=1, ls="--")
    ax.set_ylabel("우주환경 건강지수 (로그 눈금)")
    ax.grid(axis="y", alpha=0.3, which="both")
    ax.set_title("ESA 우주환경 건강지수(Space Environment Health Index)의 공표값", fontsize=10.5)
    save(fig, "health_index.png")


def fig_crash_clock():
    """자료: Thiele et al. (arXiv:2512.09643) 초록 — CRASH Clock 2018년 164일, 2025년 6월 5.5일."""
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.barh(["2025년 6월", "2018년"], [5.5, 164], color=[C1, C2], height=0.5)
    for y, v in zip([0, 1], [5.5, 164]):
        ax.text(v + 2, y, f"{v:g}일", va="center", fontsize=10, color=C0)
    ax.set_xlim(0, 185); ax.set_xlabel("모든 기동이 멈출 때 충돌 가능 근접까지의 기대 시간 (일)")
    ax.grid(axis="x", alpha=0.3)
    ax.set_title("CRASH Clock 지표의 변화", fontsize=10.5)
    save(fig, "crash_clock.png")


def fig_pc():
    """2차원 충돌확률: 조우 평면에서 등방 가우스 오차(σ)와 합성 반경 R 원의 적분 (저자 계산)."""
    R = 0.02  # km (합성 하드바디 반경 20 m)
    d = 0.2   # km 예상 최근접 거리 200 m
    def pc(sig, d=d, R=R, n=400):
        x = np.linspace(-R, R, n); dx = x[1] - x[0]
        tot = 0.0
        for xi in x:
            h = np.sqrt(max(R * R - xi * xi, 0))
            y = np.linspace(-h, h, 60)
            if h == 0: continue
            dy = y[1] - y[0]
            f = np.exp(-((xi - d) ** 2 + y ** 2) / (2 * sig * sig)) / (2 * np.pi * sig * sig)
            tot += f.sum() * dy * dx
        return tot
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.6), gridspec_kw=dict(width_ratios=[1, 1.25]))
    ax = axs[0]
    ax.set_aspect("equal"); ax.set_xlim(-0.6, 0.75); ax.set_ylim(-0.55, 0.55)
    for k, al in [(3, 0.12), (2, 0.18), (1, 0.28)]:
        ax.add_patch(Ellipse((0, 0), 2 * k * 0.15, 2 * k * 0.09, angle=20, fc=C3, alpha=al, ec=C2, lw=0.6))
    ax.plot(0, 0, "+", color=C0); ax.text(-0.55, -0.5, "파란 타원: 상대위치 오차\n(1·2·3σ)", fontsize=7.5, color=C0)
    ax.add_patch(Circle((d, 0.25), R * 4, fc=C1, alpha=0.8))
    ax.text(0.33, 0.36, "합성 반경 R 원\n(4배 확대 표시)", fontsize=7.5, color=C1)
    ax.annotate("", xy=(d - 0.06, 0.22), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#555"))
    ax.text(0.22, 0.02, "예상 최근접\n거리 200 m", fontsize=7.5, color="#555")
    ax.set_xlabel("조우 평면 x (km)"); ax.set_ylabel("조우 평면 y (km)")
    ax.set_title("조우 평면의 기하", fontsize=10)
    sig = np.logspace(np.log10(0.02), np.log10(5), 70)
    vals = np.array([pc(s) for s in sig])
    axs[1].loglog(sig * 1000, vals, color=C0, lw=1.8)
    logfmt(axs[1], which="xy")
    axs[1].axhline(1e-4, color=C1, ls="--", lw=1); axs[1].text(25, 1.4e-4, "기동 검토 기준 예: 1×10⁻⁴", color=C1, fontsize=8)
    i = np.argmax(vals)
    axs[1].plot(sig[i] * 1000, vals[i], "o", color=C1)
    axs[1].text(sig[i] * 1000 * 1.25, vals[i] * 0.25, f"최댓값 약 {vals[i]*1000:.1f}×10⁻³\n(σ 약 {sig[i]*1000:.0f} m)", fontsize=8)
    axs[1].set_xlabel("위치 불확도 σ (m)"); axs[1].set_ylabel("충돌확률 Pc")
    axs[1].set_ylim(1e-9, 1e-2); axs[1].grid(alpha=0.3, which="both")
    axs[1].set_title("최근접 200 m, R = 20 m 일 때 Pc와 σ", fontsize=10)
    fig.tight_layout()
    save(fig, "pc_dilution.png")
    print("  Pc max", vals[i], "at sigma m", sig[i] * 1000)


if __name__ == "__main__":
    mids, tot = fig_spatial_density()
    fig_flux_vs_alt(mids, tot)
    fig_box_concept()
    fig_impact_velocity()
    fig_toy_scenarios()
    # fig_monte_carlo()  # (본문에서 사용하지 않음)
    fig_critical_density()
    fig_pmd_rules()
    fig_health_index()
    fig_crash_clock()
    fig_pc()
    print("K(쌍당 연간 충돌률) =", K)
