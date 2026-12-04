"""제3장: CelesTrak GP(TLE) 자료 분석 — 가바드 다이어그램, 파편구름 궤도면 분산, GEO 경도 분포."""
import numpy as np
import matplotlib.pyplot as plt
from sgp4.api import Satrec, jday
from ch03_style import save, DATA, C1, C2, C3, C4, C5, MU, RE


def read_tle(fn):
    lines = [l.rstrip() for l in open(DATA / fn) if l.strip()]
    out = []
    for i in range(0, len(lines) - 2, 3):
        name, l1, l2 = lines[i].strip(), lines[i+1], lines[i+2]
        if not (l1.startswith("1 ") and l2.startswith("2 ")):
            continue
        out.append((name, l1, l2))
    return out


def elems(l1, l2):
    inc = float(l2[8:16]); raan = float(l2[17:25]); ecc = float("0." + l2[26:33].strip())
    n = float(l2[52:63])                                  # rev/day
    T = 1440.0 / n                                        # min
    a = (MU * (T*60/(2*np.pi))**2) ** (1/3)
    return dict(inc=inc, raan=raan, ecc=ecc, n=n, T=T, a=a,
                hp=a*(1-ecc) - RE, ha=a*(1+ecc) - RE, catno=int(l1[2:7]))


def gabbard():
    tl = read_tle("gp_fengyun-1c-debris.tle")
    E = [elems(l1, l2) for _, l1, l2 in tl]
    parent = [e for (n, _, _), e in zip(tl, E) if e["catno"] == 25730]
    deb = [e for e in E if e["catno"] != 25730]
    T = np.array([e["T"] for e in deb]); ha = np.array([e["ha"] for e in deb]); hp = np.array([e["hp"] for e in deb])
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    ax.scatter(T, ha, s=5, marker="x", color=C3, lw=0.6, label=f"원지점 고도 (파편 {len(deb):,}개)")
    ax.scatter(T, hp, s=5, marker="+", color=C2, lw=0.6, label="근지점 고도")
    if parent:
        p = parent[0]
        ax.axvline(p["T"], color="k", ls="--", lw=0.8)
        ax.text(p["T"] + 0.3, 3300, f"모체 펑윈-1C의 현재 주기\n({p['T']:.1f}분, {p['hp']:.0f}×{p['ha']:.0f} km)", fontsize=8)
    ax.set_xlabel("궤도 주기 (분)"); ax.set_ylabel("고도 (km)")
    ax.set_xlim(88, 140); ax.set_ylim(0, 4200)
    ax.legend(frameon=False, loc="upper left", markerscale=2)
    ax.grid(alpha=0.25)
    save(fig, "gabbard_fy1c_2026.png")
    print("FY-1C 파편 수(현재 TLE):", len(deb), "모체:", parent[0] if parent else None)
    print("  근지점<500 km:", (hp < 500).sum(), " 원지점>2000:", (ha > 2000).sum(), " 평균고도 중앙값:", np.median((ha+hp)/2))
    return deb


def raan_spread():
    sets = [("gp_fengyun-1c-debris.tle", "펑윈-1C 파편\n(2007년 1월 파괴)", 25730),
            ("gp_cosmos-2251-debris.tle", "코스모스 2251 파편\n(2009년 2월 충돌)", 22675),
            ("gp_iridium-33-debris.tle", "이리듐 33 파편\n(2009년 2월 충돌)", 24946)]
    fig, axs = plt.subplots(1, 3, figsize=(8, 3.2), subplot_kw=dict(projection="polar"))
    for ax, (fn, lab, pc) in zip(axs, sets):
        E = [elems(l1, l2) for _, l1, l2 in read_tle(fn)]
        deb = [e for e in E if e["catno"] != pc]
        r = np.radians([e["raan"] for e in deb])
        alt = np.array([(e["ha"] + e["hp"]) / 2 for e in deb])
        sc = ax.scatter(r, alt, s=3, c=C3, alpha=0.6, lw=0)
        par = [e for e in E if e["catno"] == pc]
        if par:
            ax.plot([np.radians(par[0]["raan"])]*2, [0, 2000], color=C2, lw=1.4)
        ax.set_ylim(0, 2000); ax.set_yticks([500, 1000, 1500]); ax.set_yticklabels(["500", "1,000", "1,500 km"], fontsize=6)
        ax.set_xticks(np.radians(np.arange(0, 360, 90))); ax.set_xticklabels(["0°", "90°", "180°", "270°"], fontsize=7)
        ax.set_title(lab + f"\n현재 {len(deb):,}개", fontsize=8.5, pad=12)
        print(fn, len(deb), "RAAN std(circ):", np.degrees(np.sqrt(-2*np.log(np.abs(np.mean(np.exp(1j*r)))))))
    fig.text(0.5, 0.01, "각도 = 승교점 적경(Ω), 반지름 = 평균 고도, 주황 선 = 모체의 현재 Ω", ha="center", fontsize=8, color="#444")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "raan_spread.png")


def gmst(jd_ut1):
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = 67310.54841 + (876600*3600 + 8640184.812866)*t + 0.093104*t**2 - 6.2e-6*t**3
    return np.radians((g % 86400) / 240.0)


def geo_longitudes(save_fig=True):
    tl = read_tle("gp_active.tle")
    lons = []
    for name, l1, l2 in tl:
        e = elems(l1, l2)
        if 0.98 < e["n"] < 1.02 and e["ecc"] < 0.01 and e["inc"] < 6:
            s = Satrec.twoline2rv(l1, l2)
            jd, fr = s.jdsatepoch, s.jdsatepochF
            err, r, v = s.sgp4(jd, fr)
            if err:
                continue
            lon = np.degrees(np.arctan2(r[1], r[0]) - gmst(jd + fr))
            lons.append((lon + 180) % 360 - 180)
    lons = np.array(lons)
    fig, ax = plt.subplots(figsize=(7.8, 3.3))
    ax.hist(lons, bins=np.arange(-180, 181, 5), color=C3, lw=0)
    ax.set_xlim(-180, 180)
    ax.set_xticks(np.arange(-180, 181, 30))
    ax.set_xticklabels([f"{abs(x)}°{'W' if x < 0 else ('E' if x > 0 else '')}" for x in range(-180, 181, 30)], fontsize=8)
    ax.set_xlabel("직하점 경도 (5° 구간)"); ax.set_ylabel("활성 정지위성 수")
    ax.set_ylim(0, ax.get_ylim()[1]*1.15)
    for x, lab in [(-100, "아메리카"), (10, "유럽·아프리카"), (110, "아시아·태평양")]:
        ax.text(x, ax.get_ylim()[1]*0.92, lab, ha="center", fontsize=8.5, color=C1)
    if save_fig:
        save(fig, "geo_longitudes.png")
    plt.close(fig)
    print("GEO 활성 위성:", len(lons))


if __name__ == "__main__":
    gabbard()
    raan_spread()
    geo_longitudes(save_fig=False)   # 본문 수치(운용 정지위성 수)만 출력
