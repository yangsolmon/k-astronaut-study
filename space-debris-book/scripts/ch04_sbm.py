#!/usr/bin/env python3
"""제4장 그래프: NASA 표준 파쇄 모델(Johnson et al., 2001; EVOLVE 4.0)의 분포 함수.

식의 출처(모두 내려받아 확인):
  - 크기 분포: Krisko, ODQN 15(4), 2011, pp.4-5
      폭발   N(Lc) = 6 S Lc^-1.6           (Lc: m, S: 0.1~1의 경험 계수)
      충돌   N(Lc) = 0.1 M^0.75 Lc^-1.71    (M: kg; 파국적 충돌은 M = Mt+Mp,
                                             비파국적 충돌은 M = Mp * v_imp[km/s]^2)
  - 작은 파편(Lc < 8 cm)의 면적질량비 분포: Sakuraba et al.(2007, NTRS 20070026093) 식 (3)
      chi = log10(A/M) ~ N(mu_soc(lam), sigma_soc(lam)), lam = log10(Lc)
  - 폭발 파편의 분리 속도: log10(dv[m/s]) ~ N(0.2 chi + 1.85, 0.4)  (Chhabra & Beeson 2026, arXiv:2609.21955;
    Shu et al. 2026, arXiv:2606.01878 에 인용된 Johnson et al. 2001의 식)
생성 파일: images/ch04/sbm_size.png, images/ch04/sbm_am_dv.png
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch04"
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"
FMT = FuncFormatter(lambda v, _: f"{v:,.0f}" if v >= 1 else f"{v:g}")


def fmt(ax, x=True, y=True):
    if x: ax.xaxis.set_major_formatter(FMT)
    if y: ax.yaxis.set_major_formatter(FMT)


C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"

Lc = np.logspace(-3, 0, 200)  # 1 mm ~ 1 m


def n_expl(L, S=1.0):
    return 6.0 * S * L ** -1.6


def n_coll(L, M):
    return 0.1 * M ** 0.75 * L ** -1.71


fig, ax = plt.subplots(figsize=(7.2, 4.3))
ax.loglog(Lc * 100, n_coll(Lc, 1000.0), color=C1, lw=2, label="파국적 충돌 (M = 1,000 kg)")
ax.loglog(Lc * 100, n_coll(Lc, 0.1 * 10 ** 2), color=C3, lw=2, ls="--",
          label="비파국적 충돌 (0.1 kg 물체가 10 km/s로 충돌, M = 10 kg)")
ax.loglog(Lc * 100, n_expl(Lc, 1.0), color=C2, lw=2, label="폭발 (S = 1)")
ax.loglog(Lc * 100, n_expl(Lc, 0.1), color=C2, lw=1.2, ls=":", label="폭발 (S = 0.1)")
for x in (1, 10):
    ax.axvline(x, color=C5, lw=0.7)
ax.text(10.5, 3e6, "약 10 cm:\n저궤도 목록화 한계", fontsize=8, color="#555")
ax.text(1.05, 3e6, "1 cm", fontsize=8, color="#555")
ax.set_xlabel("특성 길이 Lc (cm)")
ax.set_ylabel("Lc 이상인 파편의 누적 개수 N")
ax.set_ylim(1, 1e7)
ax.grid(True, which="major", color="#ddd", lw=0.5)
ax.legend(frameon=False, fontsize=8.2, loc="lower left")
fmt(ax)
fig.tight_layout(); fig.savefig(OUT / "sbm_size.png", dpi=200); plt.close(fig)
for L in (0.1, 0.01, 0.001):
    print(f"Lc>={L} m: 폭발(S=1) {n_expl(L):,.0f}, 충돌 1000kg {n_coll(L,1000):,.0f}, 비파국 10kg {n_coll(L,10):,.0f}")

# --- 면적질량비(작은 파편) & 분리 속도
lam = np.linspace(-3, np.log10(0.08), 200)
mu = np.where(lam <= -1.75, -0.3, np.where(lam < -1.25, -0.3 - 1.4 * (lam + 1.75), -1.0))
sig = np.where(lam <= -3.5, 0.2, 0.2 + 0.1333 * (lam + 3.5))
fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.5))
ax = axs[0]
x = 10 ** lam * 100
ax.fill_between(x, 10 ** (mu - sig), 10 ** (mu + sig), color=C4, alpha=0.35, label="평균 ± 1σ")
ax.plot(x, 10 ** mu, color=C1, lw=2, label="평균(로그 공간)")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("특성 길이 Lc (cm)"); ax.set_ylabel("면적질량비 A/m (m²/kg)")
ax.set_title("(가) Lc < 8 cm 파편의 면적질량비", fontsize=9.5)
ax.legend(frameon=False, fontsize=8); ax.grid(True, color="#ddd", lw=0.5); fmt(ax)

ax = axs[1]
u = np.linspace(0, 3.5, 400)
for am, c in [(0.01, C1), (0.1, C3), (1.0, C2)]:
    chi = np.log10(am)
    m = 0.2 * chi + 1.85
    pdf = np.exp(-(u - m) ** 2 / (2 * 0.4 ** 2)) / (0.4 * np.sqrt(2 * np.pi))
    ax.plot(10 ** u, pdf, color=c, lw=2, label=f"A/m = {am:g} m²/kg (중앙값 {10**m:.0f} m/s)")
ax.set_xscale("log")
ax.set_xlabel("분리 속도 Δv (m/s)"); ax.set_ylabel("확률밀도 (log10 Δv 기준)")
ax.set_title("(나) 폭발 파편의 분리 속도 분포", fontsize=9.5)
ax.legend(frameon=False, fontsize=7.5, loc="upper left"); ax.grid(True, color="#ddd", lw=0.5)
ax.set_ylim(0, 1.35); fmt(ax, y=False)
fig.tight_layout(); fig.savefig(OUT / "sbm_am_dv.png", dpi=200); plt.close(fig)
print("저장 완료")
