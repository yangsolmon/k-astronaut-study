#!/usr/bin/env python3
"""제4장 그래프: 궤도상 파쇄(breakup) 통계.

자료: Anz-Meador, Opiela, Liou, "History of On-orbit Satellite Fragmentations, 16th Edition"
(NASA/TP-20220019160, 2022; 자료 기준일 2022-05-01).
  - 그림 1.0-2(궤도상 목록 물체 구성 비율)와 그림 2.1-1(파쇄 원인 비율)의 백분율을 옮겨 적음.
  - 연도별 파쇄 건수는 같은 보고서 표 2.1(268개 항목)의 '파쇄일'과 '추정 원인' 열을 저자가 집계.
    충돌 항목은 표의 부가정보(ASAT 시험/우발 충돌)에 따라 의도적·우발적으로 나눔.
생성 파일 (images/ch04/): pop_composition.png, breakup_causes.png, breakups_per_year.png
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch04"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print("저장:", OUT / name)


# --- (1) 궤도상 목록 물체의 구성 (HOOSF 16판 그림 1.0-2, 2022-05-01) + (2) 파쇄 원인 (그림 2.1-1)
fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.6))
lab = ["파쇄 파편", "탑재체(위성)", "임무 관련 물체", "로켓 본체", "이상 사건 파편"]
val = [47.4, 34.0, 8.3, 8.1, 2.2]
cols = [C2, C3, C4, C1, C5]
w, _ = axs[0].pie(val, colors=cols, startangle=90, counterclock=False,
                  wedgeprops=dict(width=0.45, edgecolor="white"))
axs[0].legend(w, [f"{l} {v}%" for l, v in zip(lab, val)], loc="center left",
              bbox_to_anchor=(-0.15, -0.12), frameon=False, fontsize=8, ncol=2)
axs[0].set_title("(가) 궤도상 목록 물체 25,437개의 구성", fontsize=9.5)

lab2 = ["추진계(SOZ 제외)", "SOZ 얼리지 모터", "의도적 파괴", "배터리", "우발적 충돌", "원인 미상"]
val2 = [22.0, 19.8, 22.8, 4.1, 2.2, 29.1]
cols2 = [C2, "#e3a06f", C1, C4, C3, C5]
w2, _ = axs[1].pie(val2, colors=cols2, startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.45, edgecolor="white"))
axs[1].legend(w2, [f"{l} {v}%" for l, v in zip(lab2, val2)], loc="center left",
              bbox_to_anchor=(-0.15, -0.15), frameon=False, fontsize=8, ncol=2)
axs[1].set_title("(나) 파쇄 268건의 추정 원인", fontsize=9.5)
save(fig, "pop_composition_causes.png")

# --- (3) 연도별 파쇄 건수 (HOOSF 16판 표 2.1 저자 집계; 2022년은 5월 1일까지)
# 부호: P 추진계(SOZ 포함), D 의도적 폭발(자폭), A 의도적 충돌(ASAT), C 우발적 충돌, B 배터리, U 원인 미상
RAW = {1961: 'P1', 1962: 'P1', 1963: 'P1', 1964: 'D1', 1965: 'P2D1U1', 1966: 'D3U3', 1967: '',
       1968: 'P1D3A1', 1969: 'P1U2', 1970: 'D2U1', 1971: 'D2', 1972: '', 1973: 'P3D1', 1974: '',
       1975: 'P2D1U2', 1976: 'P1D3U1', 1977: 'P2D3B1U1', 1978: 'D2B2', 1979: 'P1D2U1', 1980: 'P1D3',
       1981: 'P3D4B2U1', 1982: 'P1U4', 1983: 'D3B1U2', 1984: 'P4D2', 1985: 'P1D1A1B3U1',
       1986: 'P1D1A2U2', 1987: 'P1D2B1U2', 1988: 'P2D2', 1989: 'D2', 1990: 'P2D1', 1991: 'P4D1C1',
       1992: 'P5', 1993: 'P3D4U1', 1994: 'P4U2', 1995: 'P3', 1996: 'P4C1', 1997: 'P2D1U2', 1998: 'P6',
       1999: 'P5U2', 2000: 'P3', 2001: 'P5U1', 2002: 'P2', 2003: 'P4D1', 2004: 'P2U2', 2005: 'P2C1U1',
       2006: 'P3D1U4', 2007: 'P2A1U3', 2008: 'A1U1', 2009: 'P1C2U1', 2010: 'P1U4', 2011: 'P2U1',
       2012: 'P1U2', 2013: 'P1', 2014: 'P4U2', 2015: 'B1U4', 2016: 'P4C1U2', 2017: 'P1', 2018: 'P2U5',
       2019: 'P3A1U4', 2020: 'U5', 2021: 'A1C1U4', 2022: 'P1'}
cats = [("P", "추진계·잔류 추진제", C2), ("D", "의도적 폭발(자폭)", C1), ("A", "의도적 충돌(ASAT)", "#7a1f1f"),
        ("B", "배터리", C4), ("C", "우발적 충돌", C3), ("U", "원인 미상", C5)]
years = sorted(RAW)
data = {k: [] for k, _, _ in cats}
for y in years:
    d = dict((m[0], int(m[1:])) for m in re.findall(r"[A-Z]\d+", RAW[y]))
    for k, _, _ in cats:
        data[k].append(d.get(k, 0))
total = sum(sum(v) for v in data.values())
print("총 파쇄 건수:", total)
fig, ax = plt.subplots(figsize=(7.8, 3.6))
bottom = [0] * len(years)
for k, lab, c in cats:
    ax.bar(years, data[k], bottom=bottom, color=c, label=lab, width=0.8)
    bottom = [b + v for b, v in zip(bottom, data[k])]
ax.set_ylabel("연간 파쇄 건수")
ax.set_xlim(1959.5, 2023)
ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper left")
ax.set_ylim(0, 12.5)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "breakups_per_year.png")
