"""제11장 그림: 이탈(deorbit) Δv 곡선, 드래그 세일 궤도수명 곡선, Δv·추진제 표용 수치.
실행: python3 scripts/ch11_physics.py  (images/ch11/ 에 PNG 저장, 표 수치는 표준출력)
"""
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch11"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"

MU = 3.986004418e14  # m^3/s^2
RE = 6378.137e3      # m
G0 = 9.80665


def dv_lower_perigee(h_km, hp_km):
    """원궤도(고도 h)에서 한 번의 역추진으로 근지점을 hp로 낮추는 Δv [m/s]."""
    r1 = RE + h_km * 1e3
    rp = RE + hp_km * 1e3
    vc = math.sqrt(MU / r1)
    a = (r1 + rp) / 2
    va = math.sqrt(MU * (2 / r1 - 1 / a))
    return vc - va


# ---------- 그림: Δv 곡선 ----------
h = np.arange(400, 1501, 10)
fig, ax = plt.subplots(figsize=(7.5, 4.3), dpi=200)
ax.plot(h, [dv_lower_perigee(x, 50) for x in h], color=C1, lw=2.2,
        label="근지점 50 km로 낮춤 (제어 재진입 수준)")
ax.plot(h, [dv_lower_perigee(x, 350) for x in h], color=C2, lw=2.2, ls="--",
        label="근지점 350 km로 낮춤 (비제어 재진입용 처분궤도)")
for hh, name in [(600, "600 km"), (840, "840 km\n(SL-16 군집)"), (1000, "1,000 km")]:
    ax.axvline(hh, color=C5, lw=0.8, ls=":")
    ax.text(hh + 8, 25, name, fontsize=8, color="#444")
ax.set_xlabel("초기 원궤도 고도 (km)")
ax.set_ylabel("필요 속도 변화 Δv (m/s)")
ax.set_xlim(400, 1500)
ax.set_ylim(0, 380)
ax.grid(alpha=0.3)
ax.legend(loc="upper left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(OUT / "deorbit_dv.png")
plt.close(fig)

# 표용 수치
print("고도, Δv(50km), Δv(350km), 추진제(8,900kg 표적+2,000kg 추적위성, Isp 300 s), 추진제(1,500kg 표적+800kg 추적위성)")
for hh in (500, 600, 700, 800, 840, 900, 1000, 1200):
    d50 = dv_lower_perigee(hh, 50)
    d350 = dv_lower_perigee(hh, 350) if hh > 350 else 0
    m1 = (8900 + 2000) * (1 - math.exp(-d50 / (G0 * 300)))
    m2 = (1500 + 800) * (1 - math.exp(-d50 / (G0 * 300)))
    print(f"{hh}, {d50:.0f}, {d350:.0f}, {m1:.0f}, {m2:.0f}")

# ---------- 그림: 드래그 세일 궤도수명 ----------
# Vallado(2013) Table 8-4 지수 대기모형 (CIRA-72 기반) : (기준고도 km, 밀도 kg/m3, 척도고도 km)
TAB = [(0, 1.225, 7.249), (25, 3.899e-2, 6.349), (30, 1.774e-2, 6.682), (40, 3.972e-3, 7.554),
       (50, 1.057e-3, 8.382), (60, 3.206e-4, 7.714), (70, 8.770e-5, 6.549), (80, 1.905e-5, 5.799),
       (90, 3.396e-6, 5.382), (100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
       (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523), (180, 5.464e-10, 29.740),
       (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546), (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298),
       (400, 3.725e-12, 58.515), (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
       (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05), (1000, 3.019e-15, 268.00)]


def rho(hkm):
    for i in range(len(TAB) - 1, -1, -1):
        if hkm >= TAB[i][0]:
            h0, r0, H = TAB[i]
            return r0 * math.exp(-(hkm - h0) / H)
    return TAB[0][1]


def lifetime_years(h0_km, am, cd=2.2, hend=120.0):
    """원궤도 가정, da/dt = -Cd(A/m) ρ sqrt(μ a). 적분 결과(년)."""
    B = cd * am
    hs = np.linspace(hend, h0_km, 4000)
    a = RE + hs * 1e3
    dadt = np.array([B * rho(x) * math.sqrt(MU * ai) for x, ai in zip(hs, a)])
    t = np.trapezoid(1.0 / dadt, a)
    return t / (365.25 * 86400)


hh = np.arange(400, 1001, 10)
fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
cases = [(0.005, "0.005 m²/kg (대형 로켓 동체 수준)", C1, "-"),
         (0.02, "0.02 m²/kg", C3, "-"),
         (0.05, "0.05 m²/kg", C4, "-"),
         (0.2, "0.2 m²/kg", C2, "--"),
         (1.0, "1.0 m²/kg (소형위성+대형 세일)", "#8a3b12", "--")]
for am, lab, col, ls in cases:
    ax.plot(hh, [lifetime_years(x, am) for x in hh], color=col, lw=2, ls=ls, label=f"A/m = {lab}")
ax.axhline(25, color="#444", lw=0.9, ls=":")
ax.text(405, 30, "25년", fontsize=8.5, color="#444")
ax.axhline(5, color="#444", lw=0.9, ls=":")
ax.text(405, 6, "5년", fontsize=8.5, color="#444")
ax.set_yscale("log")
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
ax.yaxis.set_major_locator(FixedLocator([0.1, 1, 10, 100, 1000, 10000]))
ax.yaxis.set_major_formatter(FixedFormatter(["0.1", "1", "10", "100", "1,000", "10,000"]))
ax.set_ylim(0.05, 5e4)
ax.set_xlim(400, 1000)
ax.set_xlabel("초기 원궤도 고도 (km)")
ax.set_ylabel("자연 재진입까지 걸리는 시간 (년, 로그 눈금)")
ax.grid(alpha=0.3, which="both")
ax.legend(fontsize=8.2, frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(OUT / "dragsail_lifetime.png")
plt.close(fig)

print("수명(년) 예: ")
for am in (0.005, 0.02, 0.05, 0.2, 1.0):
    print(am, [round(lifetime_years(x, am), 1) for x in (500, 600, 700, 800, 900)])
