#!/usr/bin/env python3
"""제8장: 초고속 충돌 물리 관련 그래프.
1) SATCAT으로 본 고도별 충돌(조우) 속도 분포  2) 운동에너지 비교  3) 탄도한계곡선(단일벽 vs 휘플)
탄도한계식: Christiansen et al., Handbook for Designing MMOD Protection (NASA JSC-64399, 2009) 식 4-6, 4-23~4-26.
"""
import numpy as np, pandas as pd
from ch08_common import plt, save, ROOT, C1, C2, C3, C4, C5

MU, RE = 398600.4418, 6378.137
rng = np.random.default_rng(8)

# ---------- 1) 조우 속도 분포 ----------
d = pd.read_csv(ROOT / "data" / "satcat.csv")
d = d[d.DECAY_DATE.isna() & (d.ORBIT_CENTER == "EA")].dropna(subset=["INCLINATION", "APOGEE", "PERIGEE"])
fig, ax = plt.subplots(figsize=(7.5, 3.6))
cases = [(420, 51.64, "고도 약 420 km (ISS, 경사각 51.6°)", C1),
         (800, 98.6, "고도 약 800 km (태양동기궤도 위성, 98.6°)", C2)]
stats = []
for h, i0, lab, col in cases:
    s = d[(d.PERIGEE <= h + 10) & (d.APOGEE >= h - 10)]
    inc = np.radians(np.repeat(s.INCLINATION.values, 200))
    dO = rng.uniform(0, 2 * np.pi, inc.size)
    i0r = np.radians(i0)
    cphi = np.clip(np.cos(i0r) * np.cos(inc) + np.sin(i0r) * np.sin(inc) * np.cos(dO), -1, 1)
    v = np.sqrt(MU / (RE + h))
    vrel = 2 * v * np.sin(np.arccos(cphi) / 2)
    ax.hist(vrel, bins=np.arange(0, 16.01, 0.5), density=True, histtype="stepfilled", alpha=0.35, color=col)
    ax.hist(vrel, bins=np.arange(0, 16.01, 0.5), density=True, histtype="step", lw=1.6, color=col,
            label=f"{lab}: 교차 물체 {len(s):,}개, 중앙값 {np.median(vrel):.1f} km/s")
    stats.append((h, len(s), np.median(vrel), v))
ax.set_xlabel("상대(충돌) 속도 (km/s)"); ax.set_ylabel("확률밀도")
ax.set_xlim(0, 16); ax.set_ylim(0, 0.25); ax.legend(frameon=False, fontsize=8.5, loc="upper left")
save(fig, "encounter_speed.png")
print(stats)

# ---------- 2) 운동에너지 ----------
rho = 2.8  # g/cm3 알루미늄
items = [("0.1 mm 입자", 0.01), ("1 mm 입자", 0.1), ("1 cm 입자", 1.0), ("10 cm 파편", 10.0)]
def sci(x, unit):
    e = int(np.floor(np.log10(x))); m = x / 10 ** e
    if -2 <= e <= 3:
        return f"{x:,.3g} {unit}"
    return f"${m:.2g}\\times10^{{{e}}}$ {unit}"
def mstr(g):
    return f"{g/1000:,.3g} kg" if g >= 1000 else sci(g, "g")
TNT = 4.184e6  # J/kg
fig, ax = plt.subplots(figsize=(7.5, 3.4))
names, ens = [], []
for n, dcm in items:
    m = rho * np.pi / 6 * dcm ** 3 / 1000  # kg
    E = 0.5 * m * (10e3) ** 2
    names.append(f"{n}\n(질량 {mstr(m*1000)})"); ens.append(E)
bars = ax.barh(names, ens, color=[C5, C4, C3, C1])
ax.set_xscale("log"); ax.set_xlabel("10 km/s 충돌 시 운동에너지 (J, 로그 눈금)")
for b, E in zip(bars, ens):
    ax.text(E * 1.4, b.get_y() + b.get_height() / 2, f"{sci(E, 'J')}  (TNT {mstr(E/TNT*1000)} 상당)", va="center", fontsize=8.5)
ref = [(0.5 * 0.0042 * 900 ** 2, "소총탄(4.2 g, 900 m/s)"), (0.5 * 1500 * (100 / 3.6) ** 2, "승용차(1.5 t, 시속 100 km)")]
for E, lab in ref:
    ax.axvline(E, color=C2, ls="--", lw=1)
    ax.text(E * 1.1, -0.62, lab, color=C2, fontsize=8, rotation=0, va="bottom")
ax.set_xlim(1e-2, 1e9); ax.invert_yaxis()
from matplotlib.ticker import FuncFormatter, LogLocator
ax.xaxis.set_major_locator(LogLocator(base=10, numticks=12))
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f"$10^{{{int(round(np.log10(x)))}}}$"))
save(fig, "kinetic_energy.png")
print([f"{e:.3g}" for e in ens], [f"{r[0]:.3g}" for r in ref])

# ---------- 3) 탄도한계곡선 ----------
# 단일벽: 0.44 cm Al6061-T6, BHN=95, Ct=5.1 km/s (6061-T6 일반 물성), 관통 k=1.8
# 휘플: 범퍼 0.12 cm Al6061-T6, 간격 10 cm, 후면벽 0.32 cm Al6061-T6 (σ=40 ksi)
rp, rb, rt = 2.8, 2.7, 2.7
BHN, Ct = 95.0, 5.1
def dc_single(V, t=0.44, k=1.8):
    return (t * BHN ** 0.25 * (rt / rp) ** 0.5 / (k * 5.24 * (V / Ct) ** (2 / 3))) ** (18 / 19)
def dc_whipple(V, tb=0.12, tw=0.32, S=10.0, sig=40.0):
    out = []
    for v in V:
        hi = lambda vn: 3.918 * tw ** (2/3) * rp ** (-1/3) * rb ** (-1/9) * vn ** (-2/3) * S ** (1/3) * (sig / 70) ** (1/3)
        lo = lambda vn: ((tw * (sig / 40) ** 0.5 + tb) / (0.6 * rp ** 0.5 * vn ** (2/3))) ** (18/19)
        if v >= 7: out.append(hi(v))
        elif v <= 3: out.append(lo(v))
        else:
            a = ((tw * (sig / 40) ** 0.5 + tb) / (1.248 * rp ** 0.5)) ** (18/19) * (1.75 - v / 4)
            b = 1.071 * tw ** (2/3) * rp ** (-1/3) * rb ** (-1/9) * S ** (1/3) * (sig / 70) ** (1/3) * (v / 4 - 0.75)
            out.append(a + b)
    return np.array(out)
V = np.linspace(1, 15, 300)
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.plot(V, dc_whipple(V), color=C1, lw=2.2, label="휘플 실드 (범퍼 1.2 mm + 간격 10 cm + 후면벽 3.2 mm)")
ax.plot(V, dc_single(V), color=C2, lw=2.2, label="같은 질량의 단일 알루미늄 판 (4.4 mm)")
for x0, x1, t in [(0, 3, "탄도 영역"), (3, 7, "파쇄·부분 용융 영역"), (7, 15, "용융·기화 영역")]:
    ax.axvspan(x0, x1, color=[C5, C4, "#dfe8f3"][[0, 3, 7].index(x0)], alpha=0.18 if x0 < 7 else 0.35, lw=0)
    ax.text((max(x0, 1) + x1) / 2, 0.02, t, ha="center", fontsize=8.5, color="#333")
ax.set_xlim(1, 15); ax.set_ylim(0, 0.8)
ax.set_xlabel("충돌 속도 (km/s, 수직 충돌)"); ax.set_ylabel("임계 입자 지름 (cm)")
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
save(fig, "ballistic_limit.png")
for v in (3, 5, 7, 10):
    print(v, dc_whipple([v])[0], dc_single(v))
