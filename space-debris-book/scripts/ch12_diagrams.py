#!/usr/bin/env python3
"""제12장 개념도: 우주교통관리(STM) 구성, 근접 접근 평가 정보 흐름, 한국 우주위험 대응 연표.

내용 근거: SPD-3(2018), NASA CA 모범사례 핸드북(2020), NASA-SpaceX 협정(2021),
유엔 LTS 지침(2019), 한국 정부의 COPUOS 발언문(2020~2025). 실행: python3 scripts/ch12_diagrams.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch12"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = ["NanumGothic", "Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"


def box(ax, x, y, w, h, text, fc, tc="white", fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.35)


def arrow(ax, p, q, color=C1, style="-|>", lw=1.4, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=12, color=color, lw=lw, linestyle=ls))


# 1. STM 구성 개념도 (계층형)
fig, ax = plt.subplots(figsize=(8, 5.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 7.7); ax.axis("off")
layers = [
    (5.9, "규범·제도 층", "유엔 우주조약·등록협약 · COPUOS 경감 지침(2007)·LTS 지침(2019)\n각국 인허가(FCC 5년 규칙, EU 우주법안 제안 2025) · ITU 주파수·궤도 조정", C1),
    (4.5, "정보 층 (SSA)", "레이더·광학·레이저 관측 → 우주물체 목록(카탈로그)\n정부 데이터(Space-Track, TraCSS, EU SST, 한국 KASI) + 상업 SSA + 운영자 궤도력", C3),
    (3.1, "조정 층 (교통 조정)", "근접 접근 선별(스크리닝)·충돌확률(Pc) 평가 · 근접 접근 메시지(CDM)\n운영자 간 기동 의도 공유 · 발사 충돌 회피(COLA) · 재진입 예보", C4),
    (1.7, "운영자 층 (설계·운용)", "추적 가능성·기동 능력 설계 · 자율 회피 · 임무 종료 후 신속 폐기\n밝기 저감 · 전파 간섭 관리 · 지속가능성 등급(SSR) 등 자발적 공개", C2),
]
for y, title, body, col in layers:
    box(ax, 0.2, y, 2.3, 1.1, title, col, fs=10, bold=True)
    box(ax, 2.7, y, 7.1, 1.1, body, "#eef2f7", tc="#1b1b1b", fs=8.6)
for y in [5.9, 4.5, 3.1]:
    arrow(ax, (1.35, y), (1.35, y - 0.28), color=C5)
ax.text(5, 7.65, "우주교통관리(STM)의 네 층위", ha="center", va="top", fontsize=12, fontweight="bold", color=C1)
ax.text(5, 1.25, "※ 위 층은 아래 층의 행동 규칙을 정하고, 아래 층의 자료는 위 층의 규범을 다듬는 근거가 된다.", ha="center", fontsize=8.5, color="#444")
ax.add_patch(FancyBboxPatch((0.2, 0.15), 9.6, 0.85, boxstyle="round,pad=0.02", fc="white", ec=C5, ls="--"))
ax.text(5, 0.575, "경제·시장 수단: 궤도 사용료(OUF)·보험·조달 조건·성능 기반 인센티브 — 네 층 모두에 걸쳐 작동", ha="center", va="center", fontsize=8.8, color=C1)
fig.savefig(OUT / "stm_layers.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# 2. 근접 접근 평가(CA) 정보 흐름
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
box(ax, 0.2, 3.9, 2.4, 1.3, "운영자 A\n(예: 대형 컨스텔레이션)\n기동 계획 포함 궤도력", C2, fs=8.6)
box(ax, 0.2, 0.8, 2.4, 1.3, "운영자 B\n(예: NASA 과학위성)\n궤도력·공분산", C2, fs=8.6)
box(ax, 3.7, 2.2, 2.6, 1.7, "스크리닝 제공자\n미 우주군 18 SDS(Space-Track)\n→ 상무부 TraCSS로 이관 중\n(유럽: EU SST)", C1, fs=8.6)
box(ax, 7.3, 3.9, 2.5, 1.3, "위험 평가\n충돌확률 Pc 계산\n(기동 기준 예: 1E-04)", C3, fs=8.6)
box(ax, 7.3, 0.8, 2.5, 1.3, "완화 조치\n회피 기동 결정·실행\n기동 후 궤도력 재선별", C3, fs=8.6)
arrow(ax, (2.6, 4.5), (3.7, 3.4)); arrow(ax, (2.6, 1.5), (3.7, 2.7))
arrow(ax, (6.3, 3.4), (7.3, 4.4)); ax.text(6.55, 4.15, "CDM", fontsize=8.5, color=C1)
arrow(ax, (8.55, 3.9), (8.55, 2.1))
arrow(ax, (7.3, 1.2), (6.3, 2.3), ls="--"); ax.text(5.2, 1.3, "갱신 궤도력", fontsize=8, color=C1)
arrow(ax, (1.4, 3.9), (1.4, 2.1), style="<|-|>", color=C2, ls="--")
ax.text(1.55, 3.0, "운영자 간 직접 조정\n(누가 기동할지 합의)", fontsize=8, color=C2, va="center")
ax.text(5, 5.85, "근접 접근 평가(CA)의 정보 흐름", ha="center", va="top", fontsize=12, fontweight="bold", color=C1)
fig.savefig(OUT / "ca_flow.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# 3. 한국 우주위험 대응 연표
events = [
    (2014.4, "우주개발진흥법(우주위험)·\n제1차 우주위험대비\n기본계획(5월)"),
    (2015.05, "KASI, 국가 우주상황\n인식(SSA) 기관 지정"),
    (2018.9, "천리안 2A호 발사\n(12월, 정지궤도)"),
    (2020.55, "우주파편 경감\n권고 제정(7월)"),
    (2021.8, "누리호 1차 발사\n(10월, 궤도 진입 실패)"),
    (2022.75, "DA-ASAT 시험 중단 공약·\nIADC 회의 개최(10월)"),
    (2023.1, "COPUOS에서 중·고궤도\n광학 감시·SSA 레이더\n확충 계획 발표(2월)"),
    (2024.4, "우주항공청(KASA)\n개청(5월)"),
    (2024.8, "제2차 우주위험대비\n기본계획(2024~2033,\n10월)"),
    (2025.4, "어둡고 조용한 하늘(DQS)\n우방국 그룹 가입(5월)"),
    (2025.9, "누리호 4차 발사\n(11월, 13기 투입)"),
    (2026.77, "누리호 5차 발사\n(10월, 14기 사출)"),
]
fig, ax = plt.subplots(figsize=(8, 3.9))
ax.set_xlim(2013.5, 2027.3); ax.set_ylim(-3.2, 3.2); ax.axis("off")
ax.plot([2013.7, 2027.1], [0, 0], color=C1, lw=2)
for yr in range(2014, 2028):
    ax.plot([yr, yr], [-0.08, 0.08], color=C1, lw=1)
    if yr < 2027:
        ax.text(yr + 0.5, -0.3, str(yr), ha="center", va="top", fontsize=8, color=C1, bbox=dict(fc="white", ec="none", pad=0.5), zorder=3)
for i, (x, t) in enumerate(events):
    up = i % 2 == 0
    yy = 1.15 + (i % 4 // 2) * 1.0 if up else -1.25 - (i % 4 // 2) * 1.0
    ax.plot([x, x], [0, yy * 0.82], color=C5, lw=0.8)
    ax.plot([x], [0], "o", color=C2, ms=5)
    ax.text(x, yy, t, ha="center", va="bottom" if up else "top", fontsize=7.4, color="#1b1b1b", linespacing=1.2,
            bbox=dict(boxstyle="round,pad=0.25", fc="#eef2f7", ec="none"))
fig.savefig(OUT / "korea_timeline.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("done")
