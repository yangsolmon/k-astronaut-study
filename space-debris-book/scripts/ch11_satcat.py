"""제11장 그림: CelesTrak SATCAT(2026-12-02)으로 만든
 (1) 저궤도 잔류 로켓 동체의 경사각-평균고도 분포(ADR 후보 군집),
 (2) 저궤도 잔류 로켓 동체 종류별 개수,
 (3) 정지궤도 서비싱 관련 물체들의 근지점-원지점 범위.
실행: python3 scripts/ch11_satcat.py
"""
import csv
from collections import Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch11"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"

rows = list(csv.DictReader(open(ROOT / "data" / "satcat.csv", encoding="utf-8")))
onorbit = [r for r in rows if not r["DECAY_DATE"] and r["ORBIT_CENTER"] == "EA"]


def f(x):
    try:
        return float(x)
    except ValueError:
        return None


leo_rb = []
for r in onorbit:
    if r["OBJECT_TYPE"] != "R/B":
        continue
    ap, pe, inc = f(r["APOGEE"]), f(r["PERIGEE"]), f(r["INCLINATION"])
    if None in (ap, pe, inc):
        continue
    if ap < 2000 and pe > 0:
        leo_rb.append((r["OBJECT_NAME"], (ap + pe) / 2, inc))
print("LEO(원지점<2000 km) 잔류 R/B 수:", len(leo_rb))

groups = [
    ("SL-16 R/B (제니트 2단, 약 8.9 t)", lambda n: n == "SL-16 R/B", C2, 46, "D"),
    ("SL-8 R/B (코스모스-3M 2단, 약 1.4 t)", lambda n: n == "SL-8 R/B", C3, 14, "o"),
    ("SL-3 R/B (보스토크 2단, 약 1.4 t)", lambda n: n == "SL-3 R/B", "#2e8b57", 22, "s"),
    ("CZ 계열 R/B (중국 창정)", lambda n: n.startswith("CZ-"), "#b8860b", 12, "^"),
    ("H-2A R/B (일본)", lambda n: n.startswith("H-2A"), "#8b1a1a", 30, "*"),
]
fig, ax = plt.subplots(figsize=(7.6, 5.0), dpi=200)
used = set()
others = [(n, h, i) for n, h, i in leo_rb]
for lab, pred, col, sz, mk in groups:
    pts = [(h, i) for n, h, i in leo_rb if pred(n)]
    used.update(id(x) for x in pts)
    ax.scatter([p[1] for p in pts], [p[0] for p in pts], s=sz, c=col, marker=mk,
               edgecolors="white", linewidths=0.4, label=f"{lab} {len(pts)}개", zorder=3)
rest = [(h, i) for n, h, i in leo_rb if not any(p(n) for _, p, *_ in groups)]
ax.scatter([p[1] for p in rest], [p[0] for p in rest], s=5, c=C5, alpha=0.5,
           label=f"기타 로켓 동체 {len(rest)}개", zorder=2)
ax.annotate("SL-16 군집\n(평균고도 약 820~850 km, 경사각 71°)", xy=(71, 838), xytext=(48, 1180),
            fontsize=8.5, arrowprops=dict(arrowstyle="->", color="#333"), color="#333")
ax.set_xlabel("궤도 경사각 (°)")
ax.set_ylabel("평균 고도 ((근지점+원지점)/2, km)")
ax.set_xlim(0, 110)
ax.set_ylim(150, 2000)
ax.grid(alpha=0.3)
ax.legend(fontsize=7.8, frameon=True, framealpha=0.9, loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "leo_rocket_bodies.png")
plt.close(fig)

# (2) 종류별 개수 (LEO, 상위 12)
cnt = Counter(n for n, h, i in leo_rb)
top = cnt.most_common(12)
print(top)
fig, ax = plt.subplots(figsize=(7.4, 4.2), dpi=200)
names = [t[0] for t in top][::-1]
vals = [t[1] for t in top][::-1]
cols = [C2 if n in ("SL-16 R/B", "SL-8 R/B", "SL-3 R/B") else C3 for n in names]
ax.barh(names, vals, color=cols)
for y, v in enumerate(vals):
    ax.text(v + 2, y, f"{v}", va="center", fontsize=8)
ax.set_xlabel("궤도에 남아 있는 개수 (원지점 2,000 km 미만)")
ax.grid(axis="x", alpha=0.3)
ax.set_xlim(0, max(vals) * 1.12)
fig.tight_layout()
fig.savefig(OUT / "leo_rb_classes.png")
plt.close(fig)

# (3) 정지궤도 서비싱 관련 물체
GEO = 35786
want = [("INTELSAT 901 (IS-901)", "IS-901 (MEV-1의 첫 고객)"),
        ("MEV-1", "MEV-1"),
        ("INTELSAT 10-02", "IS-10-02 (MEV-2 결합)"),
        ("MEV-2", "MEV-2"),
        ("BEIDOU-2 G2", "베이더우-2 G2 (SJ-21이 견인)"),
        ("SHIJIAN-21 (SJ-21)", "스젠-21 (SJ-21)"),
        ("SHIJIAN-25 (SJ-25)", "스젠-25 (SJ-25)")]
byname = {r["OBJECT_NAME"]: r for r in rows if not r["DECAY_DATE"]}
fig, ax = plt.subplots(figsize=(7.6, 3.9), dpi=200)
for k, (nm, lab) in enumerate(want):
    r = byname[nm]
    pe, ap = float(r["PERIGEE"]), float(r["APOGEE"])
    y = len(want) - 1 - k
    col = C2 if "G2" in lab or "901" in lab else C3
    ax.plot([pe - GEO, ap - GEO], [y, y], color=col, lw=6, solid_capstyle="butt")
    ax.plot([pe - GEO, ap - GEO], [y, y], "|", color="#222", ms=10)
    ax.text(ap - GEO + 60, y, f"{pe:,.0f}×{ap:,.0f} km", va="center", fontsize=7.6, color="#333")
    print(nm, pe, ap, r.get("ORBIT_CENTER"))
ax.set_yticks(range(len(want)))
ax.set_yticklabels([w[1] for w in want][::-1], fontsize=8.5)
ax.axvline(0, color=C1, lw=1.2)
ax.axvspan(-200, 200, color=C4, alpha=0.15)
ax.text(-380, len(want) - 0.05, "음영: GEO(35,786 km) ±200 km 보호구역", ha="left", fontsize=7.5, color=C1)
ax.axvline(235, color="#555", lw=0.8, ls=":")
ax.text(1300, len(want) - 0.05, "점선: IADC 폐기궤도 최소 상승량(약 235 km+α)", fontsize=7.5, color="#555")
ax.set_xlabel("정지궤도 고도(35,786 km) 대비 근지점~원지점 (km)")
ax.set_xlim(-400, 3800)
ax.set_ylim(-0.6, len(want) + 0.25)
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / "geo_servicing_orbits.png")
plt.close(fig)
