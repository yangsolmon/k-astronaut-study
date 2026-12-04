#!/usr/bin/env python3
"""제12장 그래프: 컨스텔레이션별 위성 겉보기 밝기와 IAU CPS 밝기 한계.

자료: Mallama & Cole (2025), arXiv:2507.00107, Table 1 및 식 (1)의 수치를 옮겨 재작성.
실행: python3 scripts/ch12_brightness.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch12"
plt.rcParams["font.family"] = ["NanumGothic", "Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"

# (이름, 고도 km, 평균 겉보기등급, 표준편차, 현재 발사 중 여부)
rows = [
    ("스타링크 Mini DTC", 350, 5.16, 1.30, True),
    ("스타링크 Mini(450 km)", 450, 5.97, 0.74, True),
    ("스타링크 Mini(485 km)", 485, 6.24, 0.75, True),
    ("블루버드", 500, 3.30, 1.70, True),
    ("첸판", 955, 5.76, 0.94, True),
    ("궈왕", 1053, 5.07, 1.16, True),
    ("원웹", 1200, 7.85, 0.71, True),
    ("스타링크 V1.0", 550, 5.05, 0.52, False),
    ("스타링크 VisorSat", 550, 6.43, 0.86, False),
    ("스타링크 V1.5", 550, 5.67, 0.73, False),
    ("스타링크 Mini(550 km)", 550, 6.36, 0.63, False),
]
fig, ax = plt.subplots(figsize=(7.6, 4.6))
h = np.linspace(300, 1300, 200)
lim = np.where(h <= 550, 7.0, 7.0 + 2.5 * np.log10(h / 550))
ax.plot(h, lim, color=C2, lw=2, label="IAU CPS 연구 한계(이보다 어두워야 함)")
ax.axhline(6.0, color=C5, ls="--", lw=1.2, label="맨눈 가시 기준(6등급)")
ax.fill_between(h, lim, 2, color=C2, alpha=0.07)
pos = {"스타링크 Mini DTC": (320, 4.55), "스타링크 Mini(450 km)": (330, 7.55), "스타링크 Mini(485 km)": (430, 7.85),
       "스타링크 V1.0": (600, 4.75), "스타링크 VisorSat": (620, 6.75), "스타링크 V1.5": (610, 5.4), "스타링크 Mini(550 km)": (640, 6.3)}
for name, alt, m, sd, cur in rows:
    col = C1 if cur else C4
    ax.errorbar(alt, m, yerr=sd, fmt="o" if cur else "s", color=col, ms=6, capsize=3, lw=1)
    if name in pos:
        ax.annotate(name, (alt, m), xytext=pos[name], fontsize=7.8, color=col, va="center",
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.6, alpha=0.7))
    else:
        ax.annotate(name, (alt, m), xytext=(8, 0), textcoords="offset points", fontsize=7.8, color=col, va="center")
ax.set_xlim(300, 1300)
ax.set_ylim(9, 1.5)  # 등급은 작을수록 밝으므로 축을 뒤집는다
ax.set_xlabel("관측 당시 위성 고도 (km)")
ax.set_ylabel("평균 겉보기 등급 (V)  ← 밝음")
ax.plot([], [], "o", color=C1, label="현재 발사 중인 위성")
ax.plot([], [], "s", color=C4, label="생산 종료된 스타링크 모델(550 km)")
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.grid(alpha=0.25)
ax.set_title("컨스텔레이션 위성의 평균 밝기와 IAU CPS 권고 한계", fontsize=11)
fig.savefig(OUT / "brightness_vs_iau.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("done")
