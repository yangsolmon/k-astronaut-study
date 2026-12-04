"""제6장: SGP4 전파 그림 (data/gp_active.tle 의 ISS TLE 사용).
- ch06_iss_groundtrack.png : ISS 지상궤적(TLE 기점부터 3바퀴) + 24시간 고도 변화
- ch06_tle_mc.png          : TLE 기점 불확실성의 시간에 따른 성장(몬테카를로 예시)
배경 지도: NASA Earth Observatory 'City Lights 2012 - Flat map' (images-api.nasa.gov,
nasa_id GSFC_20171208_Archive_e001589, 퍼블릭 도메인)
"""
import numpy as np
from PIL import Image, ImageEnhance
from sgp4.api import Satrec, jday, SGP4_ERRORS
from ch06_common import plt, save, DATA, OUT, C1, C2, C3, C4, C5

lines = open(DATA / "gp_active.tle", encoding="utf-8").read().splitlines()
i = [k for k, l in enumerate(lines) if l.startswith("ISS (ZARYA)")][0]
L1, L2 = lines[i + 1].strip(), lines[i + 2].strip()
sat = Satrec.twoline2rv(L1, L2)
print(L1); print(L2)
RE = 6378.137

def gmst(jd_ut1):
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = 67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t**2 - 6.2e-6 * t**3
    return np.radians((g % 86400) / 240.0)

def teme_to_geodetic(r, jd):
    th = gmst(jd)
    x = r[:, 0] * np.cos(th) + r[:, 1] * np.sin(th)
    y = -r[:, 0] * np.sin(th) + r[:, 1] * np.cos(th)
    z = r[:, 2]
    lon = np.degrees(np.arctan2(y, x))
    # 간단한 타원체 위도(WGS-84, 반복)
    a, f = 6378.137, 1 / 298.257223563
    e2 = f * (2 - f)
    p = np.hypot(x, y)
    lat = np.arctan2(z, p * (1 - e2))
    for _ in range(5):
        N = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
        h = p / np.cos(lat) - N
        lat = np.arctan2(z, p * (1 - e2 * N / (N + h)))
    return lon, np.degrees(lat), h

def prop(s, minutes):
    jd0, fr0 = s.jdsatepoch, s.jdsatepochF
    fr = fr0 + minutes / 1440.0
    jd = np.full_like(fr, jd0)
    e, r, v = s.sgp4_array(jd, fr)
    assert np.all(e == 0), [SGP4_ERRORS[x] for x in set(e) if x]
    return r, v, jd + fr

# ---------- 지상궤적 ----------
period = 2 * np.pi / sat.no_kozai  # 분
tm = np.arange(0, 3 * period, 0.25)
r, v, jdt = prop(sat, tm)
lon, lat, h = teme_to_geodetic(r, jdt)
tm24 = np.arange(0, 1440, 0.5)
r24, _, jd24 = prop(sat, tm24)
_, lat24, h24 = teme_to_geodetic(r24, jd24)

bg = Image.open(OUT / "src_nasa_blackmarble2012.jpg").convert("RGB")
bg = ImageEnhance.Brightness(bg).enhance(1.9)
fig = plt.figure(figsize=(7.8, 6.2))
ax = fig.add_axes([0.07, 0.40, 0.9, 0.56])
ax.imshow(np.asarray(bg), extent=[-180, 180, -90, 90], aspect="auto")
seg = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
cols = [C2, "#f2c14e", "#7fd1ff"]
# 바퀴별 색 구분
rev = (tm // period).astype(int)
for n in range(3):
    m = rev == n
    lo, la = lon[m], lat[m]
    sp = np.where(np.abs(np.diff(lo)) > 180)[0] + 1
    for a_, b_ in zip(np.split(lo, sp), np.split(la, sp)):
        ax.plot(a_, b_, color=cols[n], lw=1.6)
    ax.plot([], [], color=cols[n], lw=2, label=f"{n + 1}번째 바퀴")
ax.plot(lon[0], lat[0], "o", color="white", ms=6, mec="k")
ax.annotate("TLE 기점\n(2026-12-03 21:48 UTC)", (lon[0], lat[0]), xytext=(lon[0] - 40, lat[0] + 22), color="white", fontsize=8,
            arrowprops=dict(arrowstyle="->", color="white", lw=0.8))
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("경도(°)"); ax.set_ylabel("위도(°)")
ax.axhline(51.63, color="white", ls=":", lw=0.6); ax.axhline(-51.63, color="white", ls=":", lw=0.6)
ax.text(-178, 53.5, "경사각 51.6°", color="white", fontsize=7.5)
ax.legend(loc="lower left", fontsize=8, framealpha=0.85)
ax.set_title("ISS 지상궤적 (SGP4 전파, 3바퀴 ≈ %.0f분)" % (3 * period), fontsize=10)
ax2 = fig.add_axes([0.07, 0.07, 0.9, 0.2])
ax2.plot(tm24 / 60, h24, color=C1, lw=1.2)
ax2.set_xlim(0, 24)
ax2.set_xlabel("TLE 기점 이후 경과 시간(시간)")
ax2.set_ylabel("측지 고도(km)")
ax2.grid(alpha=0.3)
ax2.set_title("같은 TLE로 계산한 24시간 동안의 ISS 고도(지구 편평도와 궤도 이심률 때문에 진동)", fontsize=9)
save(fig, "ch06_iss_groundtrack.png")
print("period min", period, "alt range", h24.min(), h24.max())

# ---------- 몬테카를로: 기점 불확실성의 성장 ----------
rng = np.random.default_rng(6)
N = 300
# 기준 궤도의 RIC 좌표계 정의 함수
def ric(rref, vref, r):
    R = rref / np.linalg.norm(rref, axis=-1, keepdims=True)
    Cc = np.cross(rref, vref); Cc /= np.linalg.norm(Cc, axis=-1, keepdims=True)
    I = np.cross(Cc, R)
    d = r - rref
    return np.stack([(d * R).sum(-1), (d * I).sum(-1), (d * Cc).sum(-1)], -1)

times = np.array([0, 1440, 3 * 1440, 7 * 1440], float)
rref, vref, _ = prop(sat, times)
# 가정: 기점의 위치 오차 ~ 수백 m 수준이 되도록 평균운동·평균근점이각·B*에 작은 섭동을 준다(예시)
res = []
for k in range(N):
    s = Satrec()
    s.sgp4init(0, "i", sat.satnum, sat.jdsatepoch + sat.jdsatepochF - 2433281.5,
               sat.bstar * (1 + 0.10 * rng.standard_normal()), sat.ndot, sat.nddot, sat.ecco,
               sat.argpo, sat.inclo, sat.mo + rng.normal(0, 2.0e-5), sat.no_kozai * (1 + rng.normal(0, 1.0e-6)), sat.nodeo)
    rr, _, _ = prop(s, times)
    res.append(ric(rref, vref, rr))
res = np.array(res)  # N x T x 3
fig, axs = plt.subplots(1, 4, figsize=(7.8, 2.9), sharey=False)
labs = ["기점", "1일 후", "3일 후", "7일 후"]
for j, a in enumerate(axs):
    a.scatter(res[:, j, 1], res[:, j, 0], s=3, color=C3, alpha=0.6)
    sx, sy = res[:, j, 1].std(), res[:, j, 0].std()
    a.set_title(f"{labs[j]}\n진행방향 σ≈{sx:,.2f} km" if sx >= 1 else f"{labs[j]}\n진행방향 σ≈{sx*1000:,.0f} m", fontsize=8.5)
    a.set_xlabel("진행방향(km)", fontsize=8)
    a.tick_params(labelsize=7)
    lim = max(abs(res[:, j, 1]).max(), 0.05) * 1.1
    a.set_xlim(-lim, lim)
    ylim = max(abs(res[:, j, 0]).max(), 0.05) * 1.3
    a.set_ylim(-ylim, ylim)
axs[0].set_ylabel("반경방향(km)", fontsize=8)
fig.tight_layout()
save(fig, "ch06_tle_mc.png")
for j in range(4):
    print(labs[j], "std R,I,C (km):", res[:, j].std(0).round(3))
