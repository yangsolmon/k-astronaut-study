"""제11장 개념도·차트: ADR 임무 단계, 포획 기술 개념도, 비접촉 제거 개념도,
Liou(2011) 표 1 막대그래프, NASA OTPS(2023) 손익분기 기간 재작성, ADR·서비싱 연표.
실행: python3 scripts/ch11_diagrams.py
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon, FancyArrowPatch, Wedge, Ellipse

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "ch11"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"


def box(ax, x, y, w, h, text, fc, tc="white", fs=8.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                fc=fc, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs, linespacing=1.35)


def arrow(ax, x1, y1, x2, y2, col="#444"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=col, lw=1.3))


# ---------------- 1. ADR 임무 단계 ----------------
fig, ax = plt.subplots(figsize=(7.8, 4.6), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
steps = [
    ("① 발사·궤도 투입", "표적과 같은 궤도면 근처로\n(궤도면 변경은 Δv가 매우 큼)"),
    ("② 위상 조정·원거리 랑데부", "지상 추적 궤도(TLE 등)와\n절대항법으로 수십~수 km까지"),
    ("③ 근거리 접근·관측", "카메라·라이다 상대항법,\n형상·회전 상태 추정 (수백~수십 m)"),
    ("④ 동기화·포획", "회전 동기 비행 후 그물·작살·\n로봇팔·도킹판 등으로 결합"),
    ("⑤ 탈회전·결합체 안정화", "결합체의 자세를 잡고\n추력 방향을 확보"),
    ("⑥ 이탈(디오빗)", "제어 재진입(근지점 약 50 km) 또는\n처분궤도로 낮춰 비제어 재진입"),
]
pos = [(0.2, 3.3), (3.5, 3.3), (6.8, 3.3), (6.8, 0.5), (3.5, 0.5), (0.2, 0.5)]
cols = [C1, C1, C3, C2, C3, C1]
for (t, d), (x, y), c in zip(steps, pos, cols):
    box(ax, x, y + 1.15, 3.0, 0.75, t, c, fs=9.5)
    ax.text(x + 1.5, y + 0.55, d, ha="center", va="center", fontsize=8.0, color="#222", linespacing=1.4)
arrow(ax, 3.22, 4.82, 3.48, 4.82); arrow(ax, 6.52, 4.82, 6.78, 4.82)
arrow(ax, 8.3, 4.42, 8.3, 2.42)
arrow(ax, 6.78, 2.02, 6.52, 2.02); arrow(ax, 3.48, 2.02, 3.22, 2.02)
ax.text(5.0, 3.0, "비협력 표적: 항법 보조장치·도킹 인터페이스·자세제어가 없음", ha="center", fontsize=8.2,
        color=C2, style="italic")
fig.tight_layout(); fig.savefig(OUT / "adr_chain.png"); plt.close(fig)

# ---------------- 2. 포획 기술 개념도 ----------------
fig, axs = plt.subplots(2, 3, figsize=(7.8, 4.3), dpi=200)
for a in axs.flat:
    a.set_xlim(0, 10); a.set_ylim(0.1, 5.4); a.set_aspect("equal"); a.axis("off")


def chaser(a, x, y, w=1.8, h=1.4):
    a.add_patch(Rectangle((x, y), w, h, fc=C3, ec=C1, lw=0.8))
    a.add_patch(Rectangle((x - 1.4, y + h / 2 - 0.18), 1.4, 0.36, fc=C4, ec=C1, lw=0.6))


def target_rb(a, x, y, ang=20):
    t = matplotlib.transforms.Affine2D().rotate_deg_around(x, y, ang) + a.transData
    r = Rectangle((x - 1.6, y - 0.55), 3.2, 1.1, fc="#c9b28a", ec="#6b5a3a", lw=0.8)
    r.set_transform(t); a.add_patch(r)
    n = Polygon([[x + 1.6, y - 0.35], [x + 2.2, y - 0.55], [x + 2.2, y + 0.55], [x + 1.6, y + 0.35]],
                fc="#8f7a55", ec="#6b5a3a", lw=0.6)
    n.set_transform(t); a.add_patch(n)


# (a) 그물
a = axs[0, 0]; chaser(a, 1.2, 2.8); target_rb(a, 7.0, 3.5)
for k in np.linspace(-1.6, 1.6, 7):
    a.plot([3.0, 5.0], [3.5, 3.5 + k * 1.1], color=C5, lw=0.6)
xs = np.linspace(-1.6, 1.6, 9)
a.plot([5.0 + 0.25 * (1 - (k / 1.6) ** 2) * 3 + 0.2 for k in xs], [3.5 + k * 1.25 for k in xs], color=C2, lw=1.0)
for k in xs:
    a.plot([5.0, 5.95 + 0.6 * (1 - (k / 1.6) ** 2)], [3.5 + k * 1.1, 3.5 + k * 1.25], color=C2, lw=0.5)
a.set_title("(가) 그물(net)", fontsize=9.5)
a.text(5, 0.6, "넓은 면으로 감싸 회전·형상 불확실성에 강함\n테더로 끌어야 해 동역학이 복잡", ha="center", fontsize=7.2)
# (b) 작살
a = axs[0, 1]; chaser(a, 1.2, 2.8); target_rb(a, 7.2, 3.5, 0)
a.plot([3.0, 6.2], [3.5, 3.5], color="#555", lw=0.8, ls="--")
a.add_patch(Polygon([[5.4, 3.3], [6.3, 3.5], [5.4, 3.7]], fc=C2, ec=C1, lw=0.6))
a.set_title("(나) 작살(harpoon)", fontsize=9.5)
a.text(5, 0.6, "구조물에 관통·고정, 원거리 사용 가능\n관통 시 파편 발생·연료탱크 손상 위험", ha="center", fontsize=7.2)
# (c) 로봇팔
a = axs[0, 2]; chaser(a, 1.0, 2.6); target_rb(a, 7.4, 3.6, 10)
a.plot([2.8, 4.0, 5.2], [3.6, 4.8, 4.0], color=C1, lw=2.4, solid_capstyle="round")
a.plot([5.2, 5.6], [4.0, 4.25], color=C1, lw=1.6); a.plot([5.2, 5.6], [4.0, 3.75], color=C1, lw=1.6)
a.add_patch(Circle((4.0, 4.8), 0.13, fc=C2, ec="none"))
a.set_title("(다) 로봇팔·집게", fontsize=9.5)
a.text(5, 0.6, "정밀하고 해제·재포획 가능(서비싱 겸용)\n파지점 필요, 회전 동기화가 까다로움", ha="center", fontsize=7.2)
# (d) 촉수·클램프(다중 팔)
a = axs[1, 0]; chaser(a, 1.0, 2.8); target_rb(a, 6.8, 3.5, 0)
for dy, s in [(1.1, 1), (-1.1, -1)]:
    a.plot([2.8, 4.5, 5.4, 7.2, 8.2], [3.5 + 0.3 * s, 3.5 + dy * 1.3, 3.5 + dy * 1.35, 3.5 + dy * 1.0, 3.5 + dy * 0.6],
           color=C1, lw=2.0, solid_capstyle="round")
a.set_title("(라) 촉수·다중 팔 감싸기", fontsize=9.5)
a.text(5, 0.6, "물체를 둘러싸 기계적으로 구속(예: ClearSpace-1)\n대형 표적일수록 기구가 커짐", ha="center", fontsize=7.2)
# (e) 자석 도킹판
a = axs[1, 1]; chaser(a, 1.2, 2.8)
a.add_patch(Rectangle((3.0, 3.1), 0.5, 0.8, fc=C2, ec=C1, lw=0.6))
a.add_patch(Rectangle((4.2, 2.5), 3.4, 2.0, fc="#cfd8e3", ec=C1, lw=0.8))
a.add_patch(Rectangle((3.85, 3.1), 0.35, 0.8, fc="#777", ec=C1, lw=0.6))
for k in range(3):
    a.add_patch(Wedge((3.55, 3.5), 0.25 + 0.15 * k, -40, 40, width=0.03, fc=C2, ec="none"))
a.text(5.9, 3.5, "고객 위성\n(도킹판 장착)", ha="center", va="center", fontsize=7)
a.set_title("(마) 자석 도킹판", fontsize=9.5)
a.text(5, 0.6, "발사 전 '포획 준비'된 위성에 적용(ELSA-d)\n기존 비준비 잔해에는 쓸 수 없음", ha="center", fontsize=7.2)
# (f) 도킹 프로브(엔진 노즐)
a = axs[1, 2]; chaser(a, 1.0, 2.8)
a.plot([2.8, 4.3], [3.5, 3.5], color=C1, lw=2.0)
a.add_patch(Polygon([[4.3, 3.2], [5.1, 2.9], [5.1, 4.1], [4.3, 3.8]], fc="#8f7a55", ec="#6b5a3a"))
a.add_patch(Rectangle((5.1, 2.4), 3.2, 2.2, fc="#d9c9a8", ec="#6b5a3a", lw=0.8))
a.text(6.7, 3.5, "정지궤도\n통신위성", ha="center", va="center", fontsize=7)
a.set_title("(바) 노즐 삽입식 도킹", fontsize=9.5)
a.text(5, 0.6, "원지점 엔진 노즐 등 기존 구조를 이용(MEV)\n궤도 유지·수명 연장 서비스", ha="center", fontsize=7.2)
fig.tight_layout(); fig.savefig(OUT / "capture_methods.png"); plt.close(fig)

# ---------------- 3. 비접촉·추진 보조 개념도 ----------------
fig, axs = plt.subplots(1, 3, figsize=(7.8, 3.2), dpi=200)
for a in axs:
    a.set_xlim(0, 10); a.set_ylim(0, 8); a.set_aspect("equal"); a.axis("off")
a = axs[0]
a.add_patch(Rectangle((0.6, 3.4), 1.6, 1.2, fc=C3, ec=C1))
a.add_patch(Polygon([[2.2, 3.8], [6.5, 2.6], [6.5, 5.4], [2.2, 4.2]], fc=C4, alpha=0.45, ec="none"))
a.add_patch(Ellipse((7.4, 4.0), 2.0, 1.4, fc="#c9b28a", ec="#6b5a3a"))
a.add_patch(Polygon([[0.6, 3.8], [-0.0, 3.6], [-0.0, 4.4], [0.6, 4.2]], fc=C2, ec="none"))
arrow(a, 8.5, 4.0, 9.7, 4.0, C2); arrow(a, 0.0, 6.2, -0.0, 6.2)
a.text(5, 7.2, "이온빔 셰퍼드", ha="center", fontsize=9.5)
a.text(5, 1.4, "이온빔을 쏘아 표적을 밀고\n반대쪽 추력기로 거리 유지", ha="center", fontsize=7.4)
a = axs[1]
a.add_patch(Polygon([[0.3, 0.8], [2.3, 0.8], [1.3, 2.2]], fc=C1))
a.plot([1.3, 6.8], [2.2, 5.6], color="#d62728", lw=1.6)
a.add_patch(Circle((7.0, 5.7), 0.35, fc="#999", ec="#444"))
for ang in (40, 60, 80):
    r = np.radians(ang)
    a.plot([7.0, 7.0 + 0.9 * np.cos(r)], [5.7, 5.7 + 0.9 * np.sin(r)], color=C2, lw=1)
a.plot([0, 10], [0.8, 0.8], color="#2e8b57", lw=2)
a.text(5, 7.2, "레이저 어블레이션", ha="center", fontsize=9.5)
a.text(5.6, 1.6, "표면을 증발시킨 반동으로\n감속·궤도 변경(주로 1~10 cm)", ha="center", fontsize=7.4)
a = axs[2]
a.add_patch(Rectangle((4.2, 5.8), 1.6, 1.0, fc=C3, ec=C1))
a.plot([5.0, 5.0], [5.8, 1.6], color="#b8860b", lw=1.6)
a.add_patch(Circle((5.0, 1.4), 0.25, fc="#777"))
arrow(a, 6.2, 4.0, 8.0, 4.0, "#555"); a.text(8.1, 4.0, "v", fontsize=9, va="center")
arrow(a, 3.9, 3.6, 2.2, 3.6, C2); a.text(0.3, 3.0, "로런츠 힘\n(감속)", fontsize=7.4, color=C2)
a.text(5, 7.2, "전도성(전기역학) 테더", ha="center", fontsize=9.5)
a.text(5.0, 0.2, "지자기장 속 전류 → 항력", ha="center", fontsize=7.4)
fig.tight_layout(); fig.savefig(OUT / "contactless.png"); plt.close(fig)

# ---------------- 4. Liou(2011) 표 1 ----------------
labels = ["90% PMD", "90% PMD\n+ ADR 연 2개", "90% PMD\n+ ADR 연 5개"]
ii = [10.2, 8.2, 6.5]; ifr = [10.9, 7.0, 5.5]; ff = [3.0, 1.9, 1.8]
fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=200)
x = np.arange(3)
ax.bar(x, ii, 0.55, color=C1, label="온전한 물체끼리(i-i)")
ax.bar(x, ifr, 0.55, bottom=ii, color=C3, label="온전한 물체-파편(i-f)")
ax.bar(x, ff, 0.55, bottom=np.array(ii) + np.array(ifr), color=C4, label="파편끼리(f-f)")
for k in range(3):
    tot = ii[k] + ifr[k] + ff[k]
    ax.text(k, tot + 0.5, f"합계 {tot:.1f}회", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=9)
ax.set_ylabel("향후 200년간 파국적 충돌 수 (회)")
ax.set_ylim(0, 28); ax.grid(axis="y", alpha=0.3)
ax.legend(fontsize=8.5, frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig(OUT / "liou2011_collisions.png"); plt.close(fig)

# ---------------- 5. OTPS(2023) 손익분기 기간 ----------------
meth = ["지상 레이저", "우주 레이저", "궤도 청소판\n(sweeper)", "제어 재진입\n(견인)", "비제어 재진입\n(견인)",
        "레이저 JCA", "로켓 JCA", "재활용"]
lo = [1, 1, 27, 24, 21, 0, 0, 24]
hi = [7, 5, 87, 94, 77, 0, 0, 38]
whisk = [None, None, None, None, None, 43, 33, None]
fig, ax = plt.subplots(figsize=(7.6, 3.9), dpi=200)
for k in range(len(meth)):
    col = C3 if k < 3 else C2
    if hi[k] - lo[k] > 0:
        ax.bar(k, hi[k] - lo[k], 0.55, bottom=lo[k], color=col)
    else:
        ax.plot([k - 0.25, k + 0.25], [0.3, 0.3], color=col, lw=3)
    if whisk[k]:
        ax.plot([k, k], [0, whisk[k]], color=col, lw=1.2)
        ax.plot([k - 0.1, k + 0.1], [whisk[k]] * 2, color=col, lw=1.2)
ax.axvline(2.5, color="#555", lw=0.8, ls="--")
ax.text(1.0, 96, "추적 불가 소형(1~10 cm) 제거", ha="center", fontsize=8.5, color=C3)
ax.text(5.0, 96, "대형 잔해 처리(McKnight 상위 50개)", ha="center", fontsize=8.5, color=C2)
ax.set_xticks(range(len(meth))); ax.set_xticklabels(meth, fontsize=8)
ax.set_ylabel("편익이 비용을 넘기까지 (년)")
ax.set_ylim(0, 102); ax.grid(axis="y", alpha=0.3)
fig.tight_layout(); fig.savefig(OUT / "otps_breakeven.png"); plt.close(fig)

# ---------------- 6. 연표 (세로) ----------------
ev = [
    ("2007. 3", "Orbital Express(미국 DARPA): 두 위성 간 자동 랑데부·포획·추진제 이송 시연", C1),
    ("2011. 1", "NanoSail-D2(NASA): 세일 전개 후 약 9개월 만에 재진입 — 항력 증대 시연", C3),
    ("2013", "ESA Clean Space, e.Deorbit 연구 착수(표적: Envisat) → 2018년 서비싱 차량으로 전환", C3),
    ("2016. 6", "Aolong-1(중국): 창정-7 첫 비행에 실려 발사, 저궤도 포획 시험", C1),
    ("2016.12~2017. 2", "KITE(JAXA): HTV6에 실은 전도성 테더 실험 — 테더 전개 실패, 전자 방출은 확인", C2),
    ("2018. 6~2019", "RemoveDEBRIS(서리 대학 등): ISS에서 방출, 그물·작살·영상항법·드래그세일 시험", C1),
    ("2020. 2", "MEV-1(노스롭 그러먼): Intelsat 901과 도킹 — 최초의 상업 위성 간 도킹", C2),
    ("2020.12", "ESA, ClearSpace-1 임무를 서비스 계약(8,600만 유로)으로 구매", C3),
    ("2021. 3", "ELSA-d(아스트로스케일) 발사(차세대중형위성 1호와 동승) — 자석 포획 시연", C2),
    ("2021. 4", "MEV-2: 운용 중인 Intelsat 10-02와 정지궤도에서 직접 도킹", C2),
    ("2022. 1", "SJ-21(중국): 고장 난 베이더우-2 G2를 정지궤도 밖 폐기궤도로 견인", C1),
    ("2022.12", "ADEO(ESA·HPS): 3.6 m² 드래그 세일을 궤도에서 전개", C3),
    ("2024. 2~", "ADRAS-J(JAXA CRD2 1단계): H-IIA 상단에 접근해 정점·주회 관측, 최근접 약 15 m", C2),
    ("2024. 3", "NASA, OSAM-1(랜드샛 7 급유 시연) 중단 결정", C5),
    ("2024", "ClearSpace-1, OHB 주도 컨소시엄으로 재편, 표적을 ESA의 PROBA-1로 변경", C3),
    ("2024. 8", "JAXA CRD2 2단계 계약(ADRAS-J2: H-IIA 상단 포획·제거 계획)", C2),
    ("2026~2028", "(계획) ELSA-M, MRV(2026), ClearSpace-1(2028 전후)", C5),
]
n = len(ev)
fig, ax = plt.subplots(figsize=(7.8, 6.6), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(-0.6, n - 0.3); ax.axis("off")
ax.plot([1.55, 1.55], [-0.3, n - 0.6], color=C1, lw=2)
for k, (yr, t, c) in enumerate(ev):
    y = n - 1 - k
    ax.plot(1.55, y, "o", color=c, ms=7, mec="white", mew=1)
    ax.text(1.35, y, yr, ha="right", va="center", fontsize=8.4, color=C1, fontweight="bold")
    ax.text(1.8, y, t, ha="left", va="center", fontsize=8.4, color="#222")
fig.tight_layout(); fig.savefig(OUT / "timeline.png"); plt.close(fig)
print("done")
