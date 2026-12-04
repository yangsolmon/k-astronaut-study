#!/usr/bin/env python3
"""제8장: 우주선 MMOD 실드 형식 개념도 (Christiansen et al. 2009, 그림 1-1·4-1을 바탕으로 저자 재작성)."""
import numpy as np
from matplotlib.patches import Rectangle, Polygon, Ellipse, FancyArrowPatch
from ch08_common import plt, save, C1, C2, C3, C4, C5

fig, axs = plt.subplots(1, 3, figsize=(7.8, 4.3))
titles = ["(가) 휘플 실드", "(나) 스터프드 휘플 실드", "(다) 다중 충격 실드"]
rng = np.random.default_rng(3)
AL, NEX, KEV = "#8c96a3", "#e6cf8f", "#d9a441"


def cone(ax, y0, y1, w0, w1, alpha, n, s):
    ax.add_patch(Polygon([(5 - w0, y0), (5 + w0, y0), (5 + w1, y1), (5 - w1, y1)], closed=True, fc=C4, ec="none", alpha=alpha))
    yy = rng.uniform(y1 + 0.15, y0 - 0.1, n)
    frac = (y0 - yy) / (y0 - y1)
    ww = w0 + (w1 - w0) * frac
    xx = 5 + rng.uniform(-1, 1, n) * ww * 0.9
    ax.scatter(xx, yy, s=s, color=C3, alpha=0.6, lw=0)


for k, ax in enumerate(axs):
    ax.set_xlim(-4.6, 10.6); ax.set_ylim(-1.6, 12.2); ax.axis("off")
    ax.set_title(titles[k], fontsize=10.5, color=C1)
    ax.add_patch(Ellipse((5, 11.0), 0.9, 0.75, color=C2))
    ax.add_patch(FancyArrowPatch((5, 10.5), (5, 9.5), arrowstyle="-|>", mutation_scale=10, color=C2))
    if k == 0:
        layers = [(9.0, 0.25, AL, "알루미늄\n범퍼"), (1.0, 0.55, AL, "알루미늄\n후면벽")]
        cone(ax, 9.0, 1.6, 0.35, 3.6, 0.35, 70, 6)
    elif k == 1:
        layers = [(9.0, 0.25, AL, "알루미늄\n범퍼"), (5.25, 0.3, NEX, ""), (4.75, 0.3, KEV, "넥스텔 천\n+케블라 직물"),
                  (1.0, 0.5, AL, "알루미늄\n후면벽")]
        cone(ax, 9.0, 5.6, 0.35, 2.6, 0.35, 45, 6)
        cone(ax, 4.75, 1.5, 1.6, 3.2, 0.15, 25, 2)
    else:
        layers = [(9.0, 0.12, NEX, "넥스텔\n범퍼 1"), (7.4, 0.12, NEX, "범퍼 2"), (5.8, 0.12, NEX, "범퍼 3"), (4.2, 0.12, NEX, "범퍼 4"),
                  (1.0, 0.4, KEV, "케블라\n후면벽")]
        cone(ax, 9.0, 7.55, 0.3, 0.9, 0.35, 14, 6)
        cone(ax, 7.4, 5.95, 0.9, 1.7, 0.28, 18, 4)
        cone(ax, 5.8, 4.35, 1.7, 2.5, 0.22, 22, 3)
        cone(ax, 4.2, 1.45, 2.5, 3.6, 0.15, 25, 1.5)
    for y, t, c, lab in layers:
        ax.add_patch(Rectangle((0.6, y), 8.8, t, fc=c, ec="#555", lw=0.6))
        ax.text(0.35, y + (0.4 if lab.startswith("넥스텔 천") else t / 2), lab, fontsize=7.4, color="#222", ha="right", va="center", linespacing=1.0)
    ax.annotate("", (9.95, 1.0), (9.95, 9.25), arrowprops=dict(arrowstyle="<->", color="#555", lw=0.8))
    ax.text(10.15, 5.1, "간격", fontsize=7.3, rotation=90, va="center", ha="left", color="#444")
    ax.text(3.0, -0.4, ["범퍼가 입자를 부수고\n파편 구름이 넓게 퍼진다",
                        "중간층이 잔여 파편을\n한 번 더 분쇄·감속",
                        "얇은 범퍼를 거듭 통과하며\n반복 충격으로 분쇄"][k],
            ha="center", va="top", fontsize=8, color="#222")
fig.subplots_adjust(wspace=0.05, left=0.01, right=0.99)
save(fig, "shield_types.png")
