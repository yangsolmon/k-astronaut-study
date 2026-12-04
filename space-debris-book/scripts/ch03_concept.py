"""제3장 개념도: 케플러 타원, 궤도요소, 궤도 영역, 보호구역, J2 세차, GEO 폐기궤도 공식."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, Polygon, FancyArrowPatch
from ch03_style import OUT, save, C1, C2, C3, C4, C5, MU, RE, J2


# ---------------------------------------------------------------- 1. 케플러 타원
def kepler_ellipse():
    a, e = 1.0, 0.6
    b = a * np.sqrt(1 - e**2)
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    E = np.linspace(0, 2*np.pi, 400)
    x, y = a*(np.cos(E) - e), b*np.sin(E)          # 초점(지구)이 원점
    ax.plot(x, y, color=C1, lw=1.8)

    def pos(M):
        Ek = M
        for _ in range(50):
            Ek = Ek - (Ek - e*np.sin(Ek) - M)/(1 - e*np.cos(Ek))
        return a*(np.cos(Ek) - e), b*np.sin(Ek)
    # 같은 시간 간격(평균근점이각 0.5 rad)이 쓸고 지나간 면적 두 개
    for M0, col in [(-0.25, C2), (np.pi - 0.25, C3)]:
        Ms = np.linspace(M0, M0 + 0.5, 60)
        pts = np.array([pos(m) for m in Ms])
        poly = np.vstack([[0, 0], pts])
        ax.add_patch(Polygon(poly, closed=True, color=col, alpha=0.35, lw=0))
    ax.add_patch(Circle((0, 0), 0.07, color=C3))
    ax.text(0.0, -0.16, "지구\n(초점)", ha="center", va="top", fontsize=9)
    ax.plot([-2*a*e], [0], "o", ms=3, color=C5)
    ax.text(-2*a*e, -0.07, "빈 초점", ha="center", va="top", fontsize=8, color="#555")
    # 근지점/원지점
    ax.plot([a*(1-e)], [0], "o", color=C2); ax.text(a*(1-e)+0.05, -0.05, "근지점\n(가장 빠름)", fontsize=9, color=C2, va="top")
    ax.plot([-a*(1+e)], [0], "o", color=C3); ax.text(-a*(1+e)-0.05, 0.05, "원지점\n(가장 느림)", fontsize=9, color=C3, ha="right")
    # 장반경 a
    ax.annotate("", xy=(-a*(1+e), -0.62), xytext=(-a*e, -0.62), arrowprops=dict(arrowstyle="<->", color=C1))
    ax.text(-a*(1+e)/2 - a*e/2, -0.69, "장반경 a", ha="center", va="top", fontsize=9)
    ax.annotate("", xy=(-a*e, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="<->", color=C5))
    ax.text(-a*e/2, 0.04, "ae", ha="center", fontsize=9, color="#555")
    ax.plot([-a*e, -a*e], [0, b], ls=":", color=C5)
    ax.text(-a*e+0.03, b/2, "단반경 b", fontsize=8.5, color="#555")
    # 위성 위치와 진근점이각
    nu = np.radians(115)
    r = a*(1-e**2)/(1+e*np.cos(nu))
    sx, sy = r*np.cos(nu), r*np.sin(nu)
    ax.plot([0, sx], [0, sy], color=C1, lw=1)
    ax.plot([sx], [sy], "s", color=C1, ms=6)
    ax.text(sx-0.05, sy+0.05, "위성", fontsize=9, ha="right")
    ax.text(sx/2-0.08, sy/2+0.02, "r", fontsize=10, style="italic")
    th = np.linspace(0, nu, 40)
    ax.plot(0.22*np.cos(th), 0.22*np.sin(th), color=C2, lw=1)
    ax.text(-0.05, 0.27, "ν (진근점이각)", fontsize=8.5, color=C2, ha="right")
    ax.text(0.6, -0.55, "색칠한 두 부채꼴은 같은 시간 동안\n위성–지구 선분이 쓸고 간 면적\n(케플러 제2법칙: 두 면적이 같다)",
            fontsize=8.5, color="#333", ha="left")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-1.75, 1.3); ax.set_ylim(-0.95, 0.9)
    save(fig, "kepler_ellipse.png")


# ---------------------------------------------------------------- 2. 궤도요소 3차원
def orbital_elements():
    fig = plt.figure(figsize=(7.2, 5.2))
    ax = fig.add_subplot(111, projection="3d")
    t = np.linspace(0, 2*np.pi, 200)
    R = 1.0
    # 적도면 원판
    ax.plot(1.25*np.cos(t), 1.25*np.sin(t), 0*t, color=C5, lw=1)
    xx, yy = np.meshgrid(np.linspace(-1.25, 1.25, 2), np.linspace(-1.25, 1.25, 2))
    # 지구 (와이어 구)
    u, v = np.mgrid[0:2*np.pi:30j, 0:np.pi:15j]
    ax.plot_surface(0.22*np.cos(u)*np.sin(v), 0.22*np.sin(u)*np.sin(v), 0.22*np.cos(v), color=C4, alpha=0.35, lw=0)
    inc, Om, om = np.radians(50), np.radians(40), np.radians(70)
    # 궤도면 회전행렬
    def rot(x, y, z):
        cO, sO, ci, si, cw, sw = np.cos(Om), np.sin(Om), np.cos(inc), np.sin(inc), np.cos(om), np.sin(om)
        Rm = np.array([[cO*cw - sO*sw*ci, -cO*sw - sO*cw*ci, sO*si],
                       [sO*cw + cO*sw*ci, -sO*sw + cO*cw*ci, -cO*si],
                       [sw*si, cw*si, ci]])
        return Rm @ np.vstack([x, y, z])
    e = 0.3; a = 1.05
    nu = np.linspace(0, 2*np.pi, 300)
    r = a*(1-e**2)/(1+e*np.cos(nu))
    P = rot(r*np.cos(nu), r*np.sin(nu), 0*nu)
    ax.plot(*P, color=C1, lw=2)
    # 교점선
    n_hat = np.array([np.cos(Om), np.sin(Om), 0])
    ax.plot([-1.4*n_hat[0], 1.4*n_hat[0]], [-1.4*n_hat[1], 1.4*n_hat[1]], [0, 0], ls="--", color=C2, lw=1)
    ax.text(*(1.5*n_hat), "승교점", color=C2, fontsize=9)
    # 춘분점 방향
    ax.quiver(0, 0, 0, 1.45, 0, 0, color="k", lw=1, arrow_length_ratio=0.06)
    ax.text(1.5, 0, -0.08, "춘분점 방향(γ)", fontsize=9)
    # Ω 호
    th = np.linspace(0, Om, 30)
    ax.plot(1.0*np.cos(th), 1.0*np.sin(th), 0*th, color=C2, lw=1.8)
    ax.text(1.12*np.cos(Om/2), 1.12*np.sin(Om/2), -0.05, "Ω", color=C2, fontsize=13)
    # 근지점 방향 / ω
    pe = rot(np.array([a*(1-e)]), np.array([0.0]), np.array([0.0])).ravel()
    ax.plot([0, pe[0]], [0, pe[1]], [0, pe[2]], color=C3, lw=1)
    ax.text(*(pe*1.12), "근지점", color=C3, fontsize=9)
    ths = np.linspace(0, om, 30)
    Wp = rot(0.45*np.cos(ths), 0.45*np.sin(ths), 0*ths)
    ax.plot(*Wp, color=C3, lw=1.5)
    mid = rot(np.array([0.55*np.cos(om/2)]), np.array([0.55*np.sin(om/2)]), np.array([0.0])).ravel()
    ax.text(*mid, "ω", color=C3, fontsize=12)
    # 위성과 ν
    nus = np.radians(150)
    rs = a*(1-e**2)/(1+e*np.cos(nus))
    S = rot(np.array([rs*np.cos(nus)]), np.array([rs*np.sin(nus)]), np.array([0.0])).ravel()
    ax.plot([0, S[0]], [0, S[1]], [0, S[2]], color=C1, lw=0.8)
    ax.scatter(*S, color=C1, s=30)
    ax.text(S[0], S[1], S[2]+0.12, "위성", fontsize=9, ha="right")
    # 경사각 i 표시: 교점선 수직 방향
    perp_eq = np.array([-np.sin(Om), np.cos(Om), 0])
    perp_orb = rot(np.array([np.cos(np.pi/2 - om)]), np.array([np.sin(np.pi/2 - om)]), np.array([0.0])).ravel()
    rn = a*(1-e**2)/(1+e*np.cos(-om))
    nodep = n_hat*rn
    arc = nodep + np.array([np.cos(s)*perp_eq + np.sin(s)*np.array([0, 0, 1]) for s in np.linspace(0, inc, 20)])*0.4
    ax.plot([nodep[0], nodep[0]+0.5*perp_eq[0]], [nodep[1], nodep[1]+0.5*perp_eq[1]], [0, 0], color="#7a3", lw=0.8)
    ax.plot(arc[:, 0], arc[:, 1], arc[:, 2], color="#7a3", lw=1.8)
    ax.text(*(nodep + 0.5*(np.cos(inc/2)*perp_eq + np.sin(inc/2)*np.array([0, 0, 1]))), "i", color="#7a3", fontsize=14)
    ax.text(-0.9, 1.1, 0, "적도면", color="#555", fontsize=9)
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.2, 1.2); ax.set_zlim(-0.9, 0.9)
    ax.set_box_aspect((1, 1, 0.75))
    ax.view_init(elev=24, azim=25)
    ax.axis("off")
    fig.savefig("/tmp/_oe.png", dpi=200)
    plt.close(fig)
    from PIL import Image, ImageOps
    im = Image.open("/tmp/_oe.png").convert("RGB")
    bb = ImageOps.invert(im).getbbox()
    im.crop((bb[0]-20, bb[1]-20, bb[2]+20, bb[3]+20)).save(OUT / "orbital_elements.png")


# ---------------------------------------------------------------- 3. 궤도 영역 축척도
def orbit_regimes():
    fig, axs = plt.subplots(1, 2, figsize=(8, 4.3), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    th = np.linspace(0, 2*np.pi, 400)
    ax.add_patch(Circle((0, 0), RE, color=C4, zorder=3))
    ax.add_patch(Circle((0, 0), RE + 2000, color="#f0c9a8", alpha=0.8, zorder=2))
    rg = RE + 20180
    ax.plot(rg*np.cos(th), rg*np.sin(th), color=C3, lw=1.3, label="MEO(GPS 고도 약 20,200 km)")
    rgeo = 42164
    ax.plot(rgeo*np.cos(th), rgeo*np.sin(th), color=C1, lw=1.8, label="GEO(고도 35,786 km)")
    # GTO
    rp, ra = RE + 250, RE + 35786
    a, e = (rp + ra)/2, (ra - rp)/(ra + rp)
    nu = th; r = a*(1-e**2)/(1+e*np.cos(nu))
    ax.plot(r*np.cos(nu), r*np.sin(nu), color=C2, lw=1.3, ls="--", label="GTO(250 × 35,786 km)")
    # Molniya (투영: 궤도면을 정면에서 본 모양)
    a, e = 26560, 0.72
    r = a*(1-e**2)/(1+e*np.cos(nu))
    ax.plot(r*np.cos(nu + np.pi/2), r*np.sin(nu + np.pi/2), color="#7a3", lw=1.3, ls="-.", label="몰니야(e≈0.72, 12시간)")
    ax.set_aspect("equal"); ax.set_xlim(-48000, 48000); ax.set_ylim(-48000, 48000)
    ax.set_xlabel("km"); ax.tick_params(labelsize=7)
    ax.ticklabel_format(style="plain")
    ax.set_xticks([-40000, -20000, 0, 20000, 40000]); ax.set_yticks([-40000, -20000, 0, 20000, 40000])
    ax.set_xticklabels(["-40,000", "-20,000", "0", "20,000", "40,000"]); ax.set_yticklabels(["-40,000", "-20,000", "0", "20,000", "40,000"])
    ax.legend(loc="upper center", fontsize=7.2, frameon=False, bbox_to_anchor=(0.5, -0.12), ncol=2)
    ax.text(0, -RE-2600, "LEO", ha="center", va="top", fontsize=7.5, color=C2, zorder=5)
    ax.set_title("(가) 지구 궤도의 실제 축척")
    # 오른쪽: LEO 확대 (고도 막대)
    ax = axs[1]
    items = [(200, "실용 궤도의 하한(약 180~200 km)"), (420, "국제우주정거장(약 400~420 km)"),
             (550, "스타링크 주 궤도껍질(약 550 km)"), (780, "이리듐(약 780 km)"),
             (860, "펑윈-1C 파괴 고도(약 860 km)"),
             (1200, "원웹(약 1,200 km)"), (2000, "LEO 상한·IADC 보호구역 A(2,000 km)")]
    ax.axvspan(0, 1, color="#f0c9a8", alpha=0.5)
    ax.fill_between([0, 1], 600, 800, color=C4, alpha=0.35)
    ax.text(1.04, 660, "태양동기궤도 위성 다수(약 600~800 km)", va="center", fontsize=7.6, color=C3)
    off = {780: -25, 860: 35, 550: -10}
    for h, lab in items:
        ax.plot([0, 1], [h, h], color=C1 if h != 2000 else C2, lw=1 if h != 2000 else 1.8)
        ax.text(1.04, h + off.get(h, 0), lab, va="center", fontsize=7.6)
    ax.set_ylim(0, 2150); ax.set_xlim(0, 3.4)
    ax.set_xticks([]); ax.set_ylabel("고도 (km)")
    ax.spines["bottom"].set_visible(False)
    ax.set_title("(나) 저궤도(LEO) 확대")
    fig.tight_layout()
    save(fig, "orbit_regimes.png")


# ---------------------------------------------------------------- 4. IADC 보호구역
def protected_regions():
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    # 개념도(비축척): 지구 반지름 1, LEO 경계 1.3, GEO 6.6 → 압축
    ax.add_patch(Circle((0, 0), 1.0, color=C4))
    ax.add_patch(Circle((0, 0), 1.32, color="#f0c9a8", alpha=0.9, zorder=0))
    ax.text(0, 0, "지구", ha="center", va="center", color="white", fontsize=10)
    ax.text(0, 1.38, "구역 A: LEO 보호구역\n(지표~고도 2,000 km)", ha="center", va="bottom", fontsize=8.5, color=C2)
    for side in (1, -1):
        rin, rout = 4.6, 5.2
        ang = 0 if side == 1 else 180
        ax.add_patch(Wedge((0, 0), rout, ang-15, ang+15, width=rout-rin, color=C3, alpha=0.6))
        ax.plot([0, 5.6*np.cos(np.radians(ang+15))], [0, 5.6*np.sin(np.radians(ang+15))], color=C5, lw=0.6, ls=":")
        ax.plot([0, 5.6*np.cos(np.radians(ang-15))], [0, 5.6*np.sin(np.radians(ang-15))], color=C5, lw=0.6, ls=":")
        ax.plot([0, 5.6*side], [0, 0], color=C5, lw=0.6)
    th = np.linspace(-15, 15, 50)
    ax.plot(4.9*np.cos(np.radians(th)), 4.9*np.sin(np.radians(th)), color=C1, lw=1.2)
    ax.text(5.35, 0.95, "구역 B: GEO 보호구역\n정지궤도 고도(35,786 km) ±200 km\n위도 -15°~+15°", fontsize=8.5, color=C3, va="bottom")
    ax.text(2.3, 0.18, "적도면", fontsize=8, color="#555")
    ax.text(2.6, 0.78, "15°", fontsize=8, color="#555")
    ax.annotate("GEO 폐기궤도: 근지점을\n235 km + 1,000·C$_R$·A/m 이상 상승", xy=(5.45, -0.15), xytext=(5.9, -1.4), fontsize=8.2, color=C2,
                arrowprops=dict(arrowstyle="->", color=C2))
    th = np.linspace(-20, 20, 50)
    ax.plot(5.45*np.cos(np.radians(th)), 5.45*np.sin(np.radians(th)), color=C2, lw=1, ls="--")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-5.6, 9.2); ax.set_ylim(-2.1, 2.3)
    save(fig, "iadc_protected.png")


# ---------------------------------------------------------------- 5. J2 세차율과 태양동기궤도
def j2_precession():
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.6))
    ax = axs[0]
    inc = np.linspace(0, 180, 361)
    for h, col in [(400, C2), (800, C1), (1200, C3), (2000, C4)]:
        a = RE + h
        n = np.sqrt(MU/a**3)
        dO = -1.5*n*J2*(RE/a)**2*np.cos(np.radians(inc))            # rad/s (원궤도)
        ax.plot(inc, np.degrees(dO)*86400, color=col, label=f"고도 {h:,} km")
    ax.axhline(360/365.2422, color="k", lw=0.8, ls="--")
    ax.text(3, 1.25, "태양동기 조건 +0.9856°/일", fontsize=8)
    ax.axhline(0, color=C5, lw=0.6)
    ax.set_xlabel("경사각 i (도)"); ax.set_ylabel("승교점 이동률 dΩ/dt (도/일)")
    ax.set_xlim(0, 180); ax.legend(fontsize=7.5, loc="lower right")
    ax.set_title("(가) J2에 의한 궤도면 세차율")
    ax = axs[1]
    hs = np.linspace(200, 6000, 300)
    a = RE + hs
    n = np.sqrt(MU/a**3)
    need = np.radians(360/365.2422)/86400
    cosi = -need/(1.5*n*J2*(RE/a)**2)
    ok = np.abs(cosi) <= 1
    ax.plot(hs[ok], np.degrees(np.arccos(cosi[ok])), color=C1)
    for h, dx, dy in ((500, 300, -6), (800, 300, 8)):
        aa = RE + h; nn = np.sqrt(MU/aa**3)
        ii = np.degrees(np.arccos(-need/(1.5*nn*J2*(RE/aa)**2)))
        ax.plot(h, ii, "o", color=C2)
        ax.annotate(f"{h} km → {ii:.1f}°", xy=(h, ii), xytext=(h + dx, ii + dy), fontsize=8, color=C2,
                    arrowprops=dict(arrowstyle="-", color=C2, lw=0.6))
    ax.set_xlabel("고도 (km)"); ax.set_ylabel("필요한 경사각 (도)")
    ax.set_title("(나) 태양동기궤도의 경사각")
    ax.set_xlim(200, 6000)
    fig.tight_layout()
    save(fig, "j2_precession.png")


if __name__ == "__main__":
    # kepler_ellipse()  # 본문에서 제외(필요 시 사용)
    orbital_elements()
    orbit_regimes()
    protected_regions()
    j2_precession()
