"""제3장: 열권 밀도의 개념 모델, 궤도수명 곡선, 섭동 가속도 비교.

주의: 이 스크립트의 대기 모델은 교육용 단순 모델이다.
  - 120 km 경계값(N2, O2, O, He 수밀도)은 U.S. Standard Atmosphere 1976의 대략값,
  - 온도는 Bates형 프로파일 T(z) = T_inf - (T_inf - T120) exp(-s (z-120)),
  - 각 성분은 확산평형(He 열확산계수 -0.38)으로 적분.
태양 활동은 외기권 온도 T_inf(700 K=극소기, 1,000 K=중간, 1,400 K=극대기 수준)로만 표현한다.
실제 궤도 예측에는 NRLMSIS·JB2008 같은 경험 모델과 관측 태양·지자기 지수를 쓴다.
"""
import numpy as np
import matplotlib.pyplot as plt
from ch03_style import save, C1, C2, C3, C4, C5, MU, RE, J2
from matplotlib.ticker import FuncFormatter, LogLocator


def logfmt(axis):
    """수학 글꼴(DejaVu)로 10^n 눈금을 그린다(한글 글꼴에 U+2212가 없음)."""
    axis.set_major_formatter(FuncFormatter(lambda v, p: "$10^{%d}$" % round(np.log10(v)) if v > 0 else ""))


K = 1.380649e-23; AMU = 1.66054e-27; G0 = 9.80665
SPEC = {"N2": (28.0134, 3.73e17, 0.0), "O2": (31.9988, 4.4e16, 0.0),
        "O": (15.9994, 9.3e16, 0.0), "He": (4.0026, 3.4e13, -0.38)}
T120 = 355.0


def density_profile(z, Tinf):
    """z: km 배열(오름차순, 120부터). 반환: 질량밀도 kg/m^3"""
    s = 12.0 / (Tinf - T120)              # 120 km에서 온도경사 약 12 K/km
    T = Tinf - (Tinf - T120) * np.exp(-s * (z - 120))
    g = G0 * (RE / (RE + z))**2
    rho = np.zeros_like(z)
    dz = np.gradient(z) * 1e3
    for name, (m, n0, alpha) in SPEC.items():
        integrand = m * AMU * g / (K * T)
        I = np.concatenate([[0], np.cumsum(0.5 * (integrand[1:] + integrand[:-1]) * dz[1:])])
        n = n0 * (T120 / T)**(1 + alpha) * np.exp(-I)
        rho += n * m * AMU
    return rho


Z = np.arange(120, 2001, 1.0)
LEVELS = [(700, "태양 극소기 수준(T∞≈700 K)", C3), (1000, "중간 수준(T∞≈1,000 K)", C1), (1400, "태양 극대기 수준(T∞≈1,400 K)", C2)]
RHO = {T: density_profile(Z, T) for T, _, _ in LEVELS}


def rho_at(h, Tinf):
    return np.interp(h, Z, RHO[Tinf])


def fig_density():
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    for T, lab, col in LEVELS:
        ax.semilogx(RHO[T], Z, color=col, label=lab)
    for h in (400, 550, 800):
        ax.axhline(h, color=C5, lw=0.5, ls=":")
        r1, r2 = rho_at(h, 700), rho_at(h, 1400)
        ax.text(2e-9, h + 12, f"{h} km: 극대/극소 ≈ {r2/r1:.0f}배", fontsize=8, color="#333")
        print(h, "km rho(700,1000,1400) =", r1, rho_at(h, 1000), r2, " ratio", r2/r1)
    ax.set_xlim(1e-16, 1e-7); ax.set_ylim(120, 1200)
    ax.set_xlabel("대기 질량밀도 (kg/m³, 로그 눈금)".replace("³", "$^3$")); ax.set_ylabel("고도 (km)")
    ax.legend(frameon=False, loc="upper right")
    ax.grid(alpha=0.25, which="major")
    logfmt(ax.xaxis)
    save(fig, "density_altitude.png")


def lifetime(h0, B, Tinf, hend=180.0):
    """원궤도 붕괴: da/dt = -rho sqrt(mu a) / B (B = m/(Cd A), kg/m^2). 반환: 년"""
    h = h0; t = 0.0
    while h > hend:
        a = (RE + h) * 1e3
        rho = rho_at(h, Tinf)
        dadt = rho * np.sqrt(MU * 1e9 * a) / B          # m/s
        dh = max(0.2, h * 0.002)                          # km 단계
        t += dh * 1e3 / dadt
        h -= dh
    return t / (365.25 * 86400)


def fig_lifetime():
    hs = np.arange(250, 1001, 10)
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for B, ls in [(50, "--"), (150, "-")]:
        for T, lab, col in LEVELS:
            L = [lifetime(h, B, T) for h in hs]
            ax.semilogy(hs, L, color=col, ls=ls, lw=1.4 if ls == "-" else 1.0,
                        label=f"{lab.split('(')[0]}, B={B} kg/m²".replace("m²", "m$^2$"))
            if B == 150 and T == 1000:
                for hh in (400, 500, 600, 700, 800):
                    print(f"B=150, T=1000, {hh} km: {lifetime(hh, B, T):.2f} 년")
            if B == 50 and T in (700, 1400):
                print(f"B=50 T={T}: 400km {lifetime(400, B, T):.2f}y, 550km {lifetime(550, B, T):.1f}y")
    for y, lab in [(5, "5년"), (25, "25년"), (100, "100년")]:
        ax.axhline(y, color="#888", lw=0.6, ls=":")
        ax.text(255, y*1.12, lab, fontsize=8, color="#555")
    ax.set_xlim(250, 1000); ax.set_ylim(0.01, 5000)
    ax.set_xlabel("초기 원궤도 고도 (km)"); ax.set_ylabel("궤도수명 (년, 로그 눈금)")
    ax.legend(fontsize=7, frameon=True, loc="lower right", ncol=1)
    ax.grid(alpha=0.25, which="major")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{v:g}"))
    save(fig, "lifetime_altitude.png")


def fig_perturbations():
    h = np.logspace(np.log10(200), np.log10(40000), 400)
    r = (RE + h) * 1e3
    mu = MU * 1e9
    a0 = mu / r**2
    aj2 = 1.5 * J2 * mu * (RE*1e3)**2 / r**4 * 3            # 크기 척도(최대 성분 수준)
    mu_m, d_m = 4.9028e12, 384400e3
    mu_s, d_s = 1.32712e20, 1.496e11
    am = 2 * mu_m * r / d_m**3
    asun = 2 * mu_s * r / d_s**3
    P = 4.56e-6
    asrp = P * 1.3 * 0.01 * np.ones_like(h)                 # C_R=1.3, A/m=0.01 m^2/kg
    adrag = {T: 0.5 * np.interp(h, Z, RHO[T], right=0) * (mu / r) * 2.2 * 0.01 for T in (700, 1400)}
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    ax.loglog(h, a0, color="k", lw=1.6, label="지구 중심 인력(2체)")
    ax.loglog(h, aj2, color=C1, lw=1.4, label="J2(지구 편평도)")
    ax.loglog(h, am, color=C3, lw=1.2, label="달 인력(조석 성분)")
    ax.loglog(h, asun, color=C4, lw=1.2, label="태양 인력(조석 성분)")
    ax.loglog(h, asrp, color=C2, lw=1.2, ls="--", label="태양복사압(A/m=0.01 m$^2$/kg)")
    ax.fill_between(h, np.maximum(adrag[700], 1e-14), np.maximum(adrag[1400], 1e-14), where=h < 1500,
                    color=C2, alpha=0.3, lw=0, label="대기항력(같은 A/m, 극소기~극대기)")
    ax.set_xlim(200, 40000); ax.set_ylim(1e-11, 20)
    for x, lab in [(400, "ISS"), (800, "SSO"), (20200, "GNSS"), (35786, "GEO")]:
        ax.axvline(x, color="#aaa", lw=0.6, ls=":")
        ax.text(x, 4, lab, fontsize=7.5, ha="center", color="#555", rotation=90, va="bottom")
    ax.set_xlabel("고도 (km, 로그 눈금)"); ax.set_ylabel("가속도 (m/s², 로그 눈금)".replace("²", "$^2$"))
    ax.legend(fontsize=7.4, frameon=True, loc="lower left")
    ax.grid(alpha=0.2, which="major")
    logfmt(ax.yaxis)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{int(v):,}"))
    save(fig, "perturbations.png")


if __name__ == "__main__":
    fig_density()
    fig_lifetime()
    fig_perturbations()
