#!/usr/bin/env python3
"""제8장: 충돌확률(Pc) 개념 그래프 (저자 계산).
2차원 Pc(Foster & Estes 1992 방식): 조우 평면에서 결합 공분산 정규분포를 하드바디 반지름 R의 원 위에서 적분.
"""
import numpy as np
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch, FancyBboxPatch
from ch08_common import plt, save, logfmt, C1, C2, C3, C4, C5


def pc2d(xm, zm, sx, sz, R, n=401):
    """조우 평면 원점에 하드바디 원(반지름 R), 상대 위치 평균 (xm, zm), 표준편차 sx, sz (주축 정렬)."""
    x = np.linspace(-R, R, n)
    X, Z = np.meshgrid(x, x)
    inside = X ** 2 + Z ** 2 <= R ** 2
    f = np.exp(-0.5 * (((X - xm) / sx) ** 2 + ((Z - zm) / sz) ** 2)) / (2 * np.pi * sx * sz)
    dA = (x[1] - x[0]) ** 2
    return float((f * inside).sum() * dA)


R = 10.0  # m, 하드바디 반지름 (예시)

# ---------- 1) Pc vs 최근접 거리 ----------
fig, ax = plt.subplots(figsize=(7.5, 3.8))
d = np.linspace(0, 3000, 301)
for (sx, sz), col in zip([(50, 50), (100, 100), (300, 100), (1000, 200)], [C1, C3, C2, C5]):
    pcs = [pc2d(x, 0, sx, sz, R) for x in d]
    ax.semilogy(d, pcs, color=col, lw=2, label=f"$\\sigma_1$ = {sx:,} m, $\\sigma_2$ = {sz:,} m")
ax.axhline(1e-4, color="#b22", ls="--", lw=1); ax.text(3000, 1.3e-4, r"$1\times10^{-4}$ (일반적 회피 기준)", ha="right", color="#b22", fontsize=8.5)
ax.axhline(1e-5, color="#777", ls=":", lw=1); ax.text(3000, 1.3e-5, r"$1\times10^{-5}$ (보수적 기준)", ha="right", color="#555", fontsize=8.5)
ax.set_ylim(1e-9, 1e-1); ax.set_xlim(0, 3000)
ax.set_xlabel("조우 평면에서의 예측 최근접 거리 (m, $\\sigma_1$ 축 방향)"); ax.set_ylabel("충돌확률 Pc")
logfmt(ax, "y")
ax.legend(frameon=False, fontsize=8.5, loc="lower left")
save(fig, "pc_vs_miss.png")

# ---------- 2) Pc vs 불확실성 (확률 희석) ----------
fig, ax = plt.subplots(figsize=(7.5, 3.6))
s = np.logspace(0.5, 4, 200)
for dm, col in zip([100, 300, 1000], [C1, C3, C2]):
    pcs = [pc2d(dm, 0, si, si, R) for si in s]
    ax.loglog(s, pcs, color=col, lw=2, label=f"최근접 거리 {dm:,} m")
    smax = dm / np.sqrt(2)
    ax.plot(smax, pc2d(dm, 0, smax, smax, R), "o", color=col, ms=5)
ax.axhline(1e-4, color="#b22", ls="--", lw=1)
ax.set_ylim(1e-8, 1e-1)
ax.set_xlabel("위치 불확실성 σ (m, 등방 가정)"); ax.set_ylabel("충돌확률 Pc")
ax.text(4, 2e-2, "← 불확실성이 작고 거리가 가까우면 Pc가 크다", fontsize=8.5, color="#333")
ax.text(9e2, 6e-3, "불확실성이 너무 크면 Pc가 오히려\n작아진다(확률 희석) →", fontsize=8.5, color="#333")
logfmt(ax, "y"); logfmt(ax, "x")
ax.legend(frameon=False, fontsize=8.5, loc="lower left")
save(fig, "pc_dilution.png")

# ---------- 3) 조우 평면 개념도 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.6))
xm, zm = 220.0, 60.0
sx, sz, ang = 160.0, 55.0, 15.0
for k, a in [(3, 0.10), (2, 0.18), (1, 0.32)]:
    ax.add_patch(Ellipse((xm, zm), 2 * k * sx, 2 * k * sz, angle=ang, fc=C4, ec=C3, alpha=a, lw=1))
    t = np.radians(ang)
    ax.text(xm + k * sx * np.cos(t) + 8, zm + k * sx * np.sin(t), f"{k}σ", color=C3, fontsize=9)
ax.add_patch(Circle((0, 0), 30, fc=C2, ec="k", lw=0.8, alpha=0.85))
ax.annotate("주 물체(내 위성) +\n하드바디 반지름 R", (0, -30), (-430, -200), fontsize=9,
            arrowprops=dict(arrowstyle="->", color="#333"))
ax.plot(xm, zm, "o", color=C1, ms=5)
ax.annotate("2차 물체의 예측 위치\n(상대 위치의 평균)", (xm, zm), (170, 230), fontsize=9, arrowprops=dict(arrowstyle="->", color="#333"))
ax.add_patch(FancyArrowPatch((0, 0), (xm, zm), arrowstyle="<->", mutation_scale=10, color="k", lw=1))
ax.text(xm / 2 - 30, zm / 2 + 18, "예측 최근접 거리", fontsize=9, rotation=np.degrees(np.arctan2(zm, xm)))
ax.annotate("결합 공분산 타원\n(두 물체 위치 불확실성의 합)", (xm - 300, zm - 120), (-430, 150), fontsize=9,
            arrowprops=dict(arrowstyle="->", color=C3))
ax.axhline(0, color="#bbb", lw=0.6); ax.axvline(0, color="#bbb", lw=0.6)
ax.set_xlim(-450, 750); ax.set_ylim(-280, 330); ax.set_aspect("equal")
ax.set_xlabel("조우 평면 축 1 (m)"); ax.set_ylabel("조우 평면 축 2 (m)")
ax.text(745, -270, "상대속도 벡터는 지면에 수직(조우 평면의 법선)", ha="right", fontsize=8.5, color="#555")
save(fig, "encounter_plane.png")
print("Pc example", pc2d(xm, zm, 160, 55, 30))

# ---------- 4) 컨정션 평가 흐름도 ----------
fig, ax = plt.subplots(figsize=(7.5, 2.9)); ax.axis("off")
steps = [("① 궤도 결정·\n공유", "운용자 궤도력·\n공분산, 기동 계획"),
         ("② 스크리닝", "18·19 SDS 등이\n카탈로그 전체와\n근접 여부 계산"),
         ("③ CDM 발행", "TCA, 최근접 거리,\n공분산, Pc 정보"),
         ("④ 위험 평가", "Pc 계산·데이터\n품질 검토, 추세\n감시(7일→수 시간)"),
         ("⑤ 회피 결정·\n실행", "Pc > 기준(예 $10^{-4}$)\n→ 기동 설계·\n재스크리닝·실행")]
w, gap = 0.16, 0.045
for i, (h, b) in enumerate(steps):
    x = 0.015 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 0.45), w, 0.28, boxstyle="round,pad=0.01", fc=[C1, C3, C3, C3, C2][i], ec="none", transform=ax.transAxes))
    ax.text(x + w / 2, 0.59, h, ha="center", va="center", color="white", fontsize=10, fontweight="bold", transform=ax.transAxes)
    ax.text(x + w / 2, 0.20, b, ha="center", va="center", fontsize=8.6, color="#222", transform=ax.transAxes)
    if i < len(steps) - 1:
        ax.annotate("", (x + w + gap - 0.003, 0.59), (x + w + 0.003, 0.59), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.3))
ax.annotate("", (0.015 + w / 2, 0.75), (0.015 + 4 * (w + gap) + w / 2, 0.75), xycoords="axes fraction",
            arrowprops=dict(arrowstyle="-|>", color=C5, lw=1.2, connectionstyle="arc3,rad=0.12"))
ax.text(0.5, 0.86, "기동 후 새 궤도력으로 다시 스크리닝", ha="center", fontsize=8.5, color="#555", transform=ax.transAxes)
save(fig, "ca_process.png")
