"""제3장: CelesTrak SATCAT(2026-12-02) 분석 그래프와 표 수치."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from ch03_style import save, DATA, C1, C2, C3, C4, C5, MU, RE, J2

d = pd.read_csv(DATA / "satcat.csv", low_memory=False)
on = d[d.DECAY_DATE.isna() & (d.ORBIT_CENTER == "EA") & (d.ORBIT_TYPE == "ORB")].copy()
good = on[on.DATA_STATUS_CODE.isna()].dropna(subset=["APOGEE", "PERIGEE", "INCLINATION", "PERIOD"]).copy()
good["MEANALT"] = (good.APOGEE + good.PERIGEE) / 2
TYPES = [("PAY", "탑재체(위성)", C3), ("R/B", "로켓 상단", C2), ("DEB", "파편·기타 잔해", C5)]


def stats():
    print("궤도상 물체(지구궤도, 미재진입):", len(on), on.OBJECT_TYPE.value_counts().to_dict())
    print("유효 궤도요소 보유:", len(good))
    g = good
    reg = pd.Series("기타", index=g.index)
    reg[g.APOGEE < 2000] = "LEO(원지점<2,000 km)"
    reg[(g.PERIGEE >= 2000) & (g.APOGEE < 35586)] = "MEO(2,000 km~GEO 아래)"
    reg[(g.PERIOD > 1300) & (g.PERIOD < 1600) & (g.APOGEE - g.PERIGEE < 1000)] = "GEO 부근(주기 1,300~1,600분)"
    reg[(g.PERIGEE < 2000) & (g.APOGEE >= 2000)] = "LEO 통과 타원궤도(GTO·HEO 등)"
    print(pd.crosstab(reg, g.OBJECT_TYPE, margins=True))
    geo = g[(g.PERIOD > 1430) & (g.PERIOD < 1442) & (g.INCLINATION < 20)]
    print("GEO 근방 주기 1430~1442분, i<20:", len(geo))
    leo = g[g.APOGEE < 2000]
    h = leo.MEANALT
    print("LEO 평균고도 500~600 km:", ((h >= 500) & (h < 600)).sum(), " 600~1000:", ((h >= 600) & (h < 1000)).sum())
    print("LEO 탑재체 중 평균고도 <600:", ((leo.OBJECT_TYPE == "PAY") & (h < 600)).sum(), "/", (leo.OBJECT_TYPE == "PAY").sum())
    print("LEO 파편 중 평균고도 700~1000:", ((leo.OBJECT_TYPE == "DEB") & (h >= 700) & (h < 1000)).sum(), "/", (leo.OBJECT_TYPE == "DEB").sum())
    for lo, hi in [(0, 400), (400, 500), (500, 600), (600, 700), (700, 800), (800, 900), (900, 1000), (1000, 1200), (1200, 1500), (1500, 2000)]:
        s = leo[(h >= lo) & (h < hi)]
        print(f"  {lo}-{hi}: 전체 {len(s)}, PAY {(s.OBJECT_TYPE=='PAY').sum()}, R/B {(s.OBJECT_TYPE=='R/B').sum()}, DEB {(s.OBJECT_TYPE=='DEB').sum()}")
    meo = g[(g.PERIGEE > 18000) & (g.APOGEE < 25000)]
    print("GNSS 대역(근지점>18,000, 원지점<25,000):", len(meo), meo.OBJECT_TYPE.value_counts().to_dict())
    nr = g[(g.PERIOD > 1300) & (g.PERIOD < 1600) & (g.APOGEE - g.PERIGEE < 1000)]
    dh = nr.MEANALT - 35786
    print("GEO 부근 전체:", len(nr), " 보호구역(±200) 내:", (dh.abs() <= 200).sum(), " 폐기(+200 초과):", (dh > 200).sum(), " 아래(-200 미만):", (dh < -200).sum())
    print("  보호구역 내 유형:", nr[dh.abs() <= 200].OBJECT_TYPE.value_counts().to_dict())
    print("  +200 초과 유형:", nr[dh > 200].OBJECT_TYPE.value_counts().to_dict())
    hi = g[(g.PERIGEE < 2000) & (g.APOGEE > 30000)]
    print("GTO형(근지점<2000, 원지점>30000):", len(hi), hi.OBJECT_TYPE.value_counts().to_dict())
    mol = g[(g.INCLINATION > 60) & (g.INCLINATION < 66) & (g.PERIOD > 600) & (g.PERIOD < 800) & (g.APOGEE > 30000)]
    print("몰니야형:", len(mol))


def apogee_perigee():
    fig, ax = plt.subplots(figsize=(7.6, 5.6))
    for t, lab, col in TYPES[::-1]:
        s = good[good.OBJECT_TYPE == t]
        ax.scatter(s.PERIGEE.clip(lower=100), s.APOGEE.clip(lower=100), s=1.2, color=col, alpha=0.5, lw=0, label=f"{lab} ({len(s):,})", rasterized=True)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(100, 2e5); ax.set_ylim(100, 5e5)
    ax.plot([100, 2e5], [100, 2e5], color="#999", lw=0.6, ls=":")
    ax.text(3e4, 2.2e4, "원궤도(원지점=근지점)", fontsize=7.5, color="#777", rotation=33)
    kw = dict(fontsize=8.5, color=C1, fontweight="bold")
    ax.text(150, 1300, "LEO", **kw)
    ax.text(1.5e4, 1.25e4, "MEO\n(GNSS)", **kw)
    ax.text(5.5e4, 3.2e4, "GEO", **kw)
    ax.annotate("GTO", xy=(300, 3.6e4), xytext=(160, 9e4), arrowprops=dict(arrowstyle="->", color=C1), **kw)
    ax.annotate("몰니야형(HEO)", xy=(900, 3.9e4), xytext=(1500, 1.5e5), arrowprops=dict(arrowstyle="->", color=C1), **kw)
    ax.axvline(2000, color=C2, lw=0.6, ls="--"); ax.axhline(2000, color=C2, lw=0.6, ls="--")
    ax.axhline(35786, color=C1, lw=0.6, ls="--")
    ax.text(2100, 130, "2,000 km", fontsize=7.5, color=C2)
    ax.set_xlabel("근지점 고도 (km, 로그 눈금)"); ax.set_ylabel("원지점 고도 (km, 로그 눈금)")
    ax.legend(markerscale=6, loc="lower right", frameon=False)
    save(fig, "satcat_apogee_perigee.png")


def incl_alt():
    leo = good[(good.APOGEE < 2000)]
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    for t, lab, col in TYPES[::-1]:
        s = leo[leo.OBJECT_TYPE == t]
        ax.scatter(s.MEANALT, s.INCLINATION, s=1.2, color=col, alpha=0.45, lw=0, label=f"{lab} ({len(s):,})", rasterized=True)
    hs = np.linspace(200, 2000, 100)
    a = RE + hs; n = np.sqrt(MU/a**3)
    need = np.radians(360/365.2422)/86400
    ax.plot(hs, np.degrees(np.arccos(-need/(1.5*n*J2*(RE/a)**2))), color=C1, lw=1, ls="--")
    ax.text(1560, 107, "태양동기 경사각(계산값)", fontsize=8, color=C1)
    ax.annotate("스타링크(53°, 43°, 70°, 97.6° 등)", xy=(550, 53), xytext=(820, 30), fontsize=8, color=C1,
                arrowprops=dict(arrowstyle="->", color=C1, lw=0.7))
    ax.annotate("ISS(51.6°)", xy=(415, 51.6), xytext=(200, 70), fontsize=8, color=C1,
                arrowprops=dict(arrowstyle="->", color=C1, lw=0.7))
    ax.annotate("원웹(87.9°, 약 1,200 km)", xy=(1200, 87.9), xytext=(1300, 70), fontsize=8, color=C1,
                arrowprops=dict(arrowstyle="->", color=C1, lw=0.7))
    ax.set_xlim(150, 2000); ax.set_ylim(0, 145)
    ax.set_xlabel("평균 고도 (km) = (원지점+근지점)/2"); ax.set_ylabel("경사각 (도)")
    ax.legend(markerscale=6, loc="upper right", frameon=True, fontsize=8)
    save(fig, "satcat_incl_alt.png")


def alt_hist():
    leo = good[(good.APOGEE < 2000)]
    bins = np.arange(150, 2001, 25)
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    bottom = np.zeros(len(bins)-1)
    for t, lab, col in TYPES:
        hcount, _ = np.histogram(leo[leo.OBJECT_TYPE == t].MEANALT, bins)
        ax.bar(bins[:-1], hcount, width=25, bottom=bottom, align="edge", color=col, label=lab, lw=0)
        bottom += hcount
    ax.set_xlabel("평균 고도 (km, 25 km 구간)"); ax.set_ylabel("물체 수")
    ax.set_xlim(150, 2000)
    ax.legend(frameon=False)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{int(v):,}"))
    save(fig, "satcat_alt_hist.png")


def geo_region():
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.6), gridspec_kw=dict(width_ratios=[1, 1.35]))
    ax = axs[0]
    am = np.linspace(0, 0.1, 100)
    for cr, col in [(1.0, C4), (1.5, C3), (2.0, C1)]:
        ax.plot(am, 235 + 1000*cr*am, color=col, label=f"C$_R$ = {cr}")
    ax.axhline(235, color=C5, ls=":", lw=0.8)
    ax.set_xlabel("면적/질량비 A/m (m$^2$/kg)"); ax.set_ylabel("최소 근지점 상승량 (km)")
    ax.set_title("(가) IADC 폐기궤도 공식", fontsize=10)
    ax.text(0.042, 240, "235 km = 200 km(보호구역 상한)\n         + 35 km(섭동에 의한 최대 하강)", fontsize=7, color="#555")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left", bbox_to_anchor=(0, 0.93))
    ax = axs[1]
    g = good
    nr = g[(g.PERIOD > 1300) & (g.PERIOD < 1600) & (g.APOGEE - g.PERIGEE < 1000)]
    dh = nr.MEANALT - 35786
    bins = np.arange(-1200, 1801, 50)
    bottom = np.zeros(len(bins)-1)
    for t, lab, col in TYPES:
        hc, _ = np.histogram(dh[nr.OBJECT_TYPE == t], bins)
        ax.bar(bins[:-1], hc, width=50, bottom=bottom, align="edge", color=col, label=lab, lw=0)
        bottom += hc
    ax.axvspan(-200, 200, color=C2, alpha=0.12)
    ax.annotate("GEO 보호구역 ±200 km", xy=(-150, 300), xytext=(-1150, 250), fontsize=7.5, color=C2, arrowprops=dict(arrowstyle="->", color=C2, lw=0.7))
    ax.text(250, 1.3, "+235 km", fontsize=7, color=C2)
    ax.axvline(235, color=C2, lw=0.8, ls="--")
    ax.set_xlabel("평균 고도 − 35,786 km (km)".replace("−", "-")); ax.set_ylabel("물체 수")
    ax.set_title("(나) GEO 부근 물체의 고도 분포", fontsize=10)
    ax.set_yscale("log")
    ax.legend(fontsize=7, frameon=False, loc="upper right")
    fig.tight_layout()
    save(fig, "geo_graveyard.png")


def decays_per_year():
    dd = d[d.DECAY_DATE.notna() & (d.ORBIT_CENTER == "EA")].copy()
    dd["Y"] = dd.DECAY_DATE.str[:4].astype(int)
    dd = dd[(dd.Y >= 1958) & (dd.Y <= 2025)]
    years = np.arange(1958, 2026)
    fig, ax = plt.subplots(figsize=(7.8, 3.9))
    bottom = np.zeros(len(years))
    for t, lab, col in [("DEB", "파편·기타 잔해", C5), ("R/B", "로켓 상단", C2), ("PAY", "탑재체", C3)]:
        c = dd[dd.OBJECT_TYPE == t].Y.value_counts().reindex(years, fill_value=0).values
        ax.bar(years, c, bottom=bottom, color=col, width=0.85, label=lab, lw=0)
        bottom += c
    for y0, y1 in [(1957.5, 1959.5), (1968, 1970.5), (1979, 1982), (1989, 1991.5), (2000, 2002.5), (2013.5, 2015), (2023.5, 2025.5)]:
        ax.axvspan(y0, y1, color="#f2d7b6", alpha=0.6, lw=0, zorder=0)
    ax.text(1958, ax.get_ylim()[1]*0.92, "음영: 태양 극대기 무렵", fontsize=8, color=C2)
    ax.set_xlim(1957, 2026)
    ax.set_ylabel("재진입한 물체 수 (연간)"); ax.set_xlabel("재진입 연도")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{int(v):,}"))
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.88))
    save(fig, "satcat_decays_year.png")
    deb = dd[dd.OBJECT_TYPE == "DEB"].Y.value_counts().sort_index()
    print("파편 재진입 연도별:", {y: int(deb.get(y, 0)) for y in range(1985, 2026)})
    alls = dd.Y.value_counts().sort_index()
    print("전체 재진입:", {y: int(alls.get(y, 0)) for y in range(2015, 2026)})
    pay = dd[dd.OBJECT_TYPE == "PAY"].Y.value_counts().sort_index()
    print("탑재체 재진입:", {y: int(pay.get(y, 0)) for y in range(2015, 2026)})


if __name__ == "__main__":
    stats()
    # apogee_perigee()  # 본문에서 제외(표 3-3으로 대체)
    incl_alt()
    alt_hist()
    geo_region()
    decays_per_year()
