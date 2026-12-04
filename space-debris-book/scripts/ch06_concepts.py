"""제6장: 개념도·주석 그림.
- ch06_tle_annot.png   : ISS TLE(data/gp_active.tle) 필드별 주석
- ch06_pipeline.png    : 우주감시(SST) 처리 흐름 개념도
- ch06_detlimits.png   : 센서별 최소 탐지 크기(공개 수치 재작성)
- ch06_sensor_map.png  : 주요 우주감시 센서 위치(개략)
"""
import numpy as np
from PIL import Image, ImageEnhance
from matplotlib.patches import FancyBboxPatch, Rectangle
from ch06_common import plt, save, DATA, OUT, C1, C2, C3, C4, C5

# ---------------- 1. TLE 주석 ----------------
lines = open(DATA / "gp_active.tle", encoding="utf-8").read().splitlines()
i = [k for k, l in enumerate(lines) if l.startswith("ISS (ZARYA)")][0]
L0, L1, L2 = lines[i].rstrip(), lines[i + 1].strip(), lines[i + 2].strip()
f1 = [(1, 1, "행 번호", C5), (3, 7, "카탈로그 번호", C1), (8, 8, "보안 등급(U)", C5), (10, 17, "국제 식별부호", C3),
      (19, 32, "기점(연·일)", C2), (34, 43, "평균운동 1차 미분/2", C4), (45, 52, "2차 미분/6", C5),
      (54, 61, "B* 항력계수", C2), (63, 63, "궤도모델", C5), (65, 68, "요소 번호", C4), (69, 69, "검사합", C5)]
f2 = [(1, 1, "행 번호", C5), (3, 7, "카탈로그 번호", C1), (9, 16, "경사각(°)", C3), (18, 25, "승교점 적경(°)", C2),
      (27, 33, "이심률(소수점 생략)", C4), (35, 42, "근지점 인수(°)", C3), (44, 51, "평균근점이각(°)", C2),
      (53, 63, "평균운동(회/일)", C1), (64, 68, "누적 회전수", C4), (69, 69, "검사합", C5)]
cw = 0.135  # 글자 폭(인치 단위 좌표)
fig = plt.figure(figsize=(7.9, 3.7))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 79); ax.set_ylim(5, 45); ax.axis("off")
x0 = 3.2; dx = 1.06

def draw_line(txt, y, fields, above):
    for a, b, lab, c in fields:
        ax.add_patch(Rectangle((x0 + (a - 1) * dx - 0.08, y - 1.25), (b - a + 1) * dx + 0.06, 2.5, color=c, alpha=0.22, lw=0))
    for k, ch in enumerate(txt):
        ax.text(x0 + k * dx + dx / 2, y, ch, family="DejaVu Sans Mono", fontsize=10.5, ha="center", va="center", color="#111")
    # 라벨
    for n, (a, b, lab, c) in enumerate(fields):
        xm = x0 + ((a + b) / 2 - 1) * dx + dx / 2
        if lab in ("행 번호", "검사합", "보안 등급(U)", "궤도모델") :
            continue
        lvl = n % 3
        yy = y + (3.2 + 2.6 * lvl) * (1 if above else -1)
        ax.plot([xm, xm], [y + (1.3 if above else -1.3), yy - (0.9 if above else -0.9)], color=c, lw=0.8)
        ax.text(xm, yy, lab, fontsize=8, ha="center", va="center", color=c if c != C5 else "#555",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=c, lw=0.6))

ax.text(x0, 43, "0행(이름, 24자): " + L0.strip(), family="NanumGothic", fontsize=9.5, color="#333")
draw_line(L1, 29, f1, True)
draw_line(L2, 20, f2, False)
ax.text(x0, 6.5, "열 1·69: 행 번호와 검사합(mod 10),  열 8: 보안 등급(U=비밀 아님),  열 63: 궤도모델 종류(0)", fontsize=8, color="#555")
save(fig, "ch06_tle_annot.png")

# ---------------- 2. SST 처리 흐름 ----------------
fig = plt.figure(figsize=(7.9, 4.3))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 55); ax.axis("off")
def box(x, y, w, h, title, body, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.5", fc=c, ec="none", alpha=0.95))
    ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")
    ax.text(x + w / 2, y + (h - 4.5) / 2, body, ha="center", va="center", color="white", fontsize=7.6, linespacing=1.35)
def arrow(x1, y1, x2, y2, txt=None, c="#444"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.4))
    if txt:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.6, txt, ha="center", fontsize=7.4, color="#333")
box(1, 30, 18, 20, "① 센서", "레이더\n광학 망원경\n레이저 거리측정\n우주기반 센서\n수동 RF", C3)
box(23, 30, 17, 20, "② 관측자료", "각도·거리\n거리변화율\n밝기(등급)\n트랙렛", C4)
box(44, 30, 18, 20, "③ 상관·식별", "목록과 대조\n(correlation)\n미상관 궤적\n(UCT) 분리", C1)
box(66, 30, 16, 20, "④ 궤도결정", "최소제곱·\n필터 추정\n상태벡터\n+ 공분산", C1)
box(84, 30, 15, 20, "⑤ 목록", "SP 정밀목록\nGP 목록\n(TLE·OMM)\n특성정보", C2)
arrow(19.8, 40, 22.4, 40); arrow(40.8, 40, 43.4, 40); arrow(62.8, 40, 65.4, 40); arrow(82.8, 40, 83.6, 40)
box(73, 3, 26, 16, "⑥ 서비스", "근접(합) 경보·CDM\n재진입 예측\n파쇄 탐지·분석", C2)
box(41, 3, 24, 16, "⑦ 이용자", "위성 운영자\n회피 기동 결정\n발사 전 근접 분석", "#5a6b7d")
box(1, 3, 30, 16, "관측 계획(tasking)", "다음 관측 시점·센서 배정\n불확실성 큰 물체 우선", "#7a8794")
arrow(91.5, 29.2, 91.5, 20.2, None, C2)
arrow(72.2, 11, 65.8, 11, None, "#444")
ax.annotate("", xy=(25, 20.2), xytext=(66, 29.2), arrowprops=dict(arrowstyle="-|>", color="#7a8794", lw=1.3, ls="--"))
ax.text(50, 22.6, "불확실성(공분산)이 커진 물체 재관측 요청", fontsize=7.4, color="#555", ha="center", rotation=-8)
ax.annotate("", xy=(10, 29.2), xytext=(10, 20.2), arrowprops=dict(arrowstyle="-|>", color="#7a8794", lw=1.3, ls="--"))
save(fig, "ch06_pipeline.png")

# ---------------- 3. 센서별 최소 탐지 크기 ----------------
# (이름, 최소 크기[m] 하한, 상한, 조건, 범주)
D = [
    ("미 우주감시망 일반 목록(LEO)", 0.10, 0.10, "LEO 기준 약 10 cm", "LEO 추적·목록"),
    ("LeoLabs 위상배열 레이더망", 0.10, 0.10, "LEO, 10 cm 이상 상시 추적", "LEO 추적·목록"),
    ("JAXA 신규 SSA 레이더", 0.10, 0.10, "고도 650 km에서 10 cm급", "LEO 추적·목록"),
    ("TIRA(독일) 빔파크", 0.02, 0.02, "거리 1,000 km에서 2 cm", "LEO 통계 관측"),
    ("TIRA+Effelsberg 쌍정태", 0.01, 0.01, "약 1 cm", "LEO 통계 관측"),
    ("HUSIR(미국) 빔파크", 0.005, 0.007, "고도 1,000 km 이하 5~7 mm", "LEO 통계 관측"),
    ("Goldstone 궤도파편 레이더", 0.002, 0.003, "고도 1,000 km 이하 2~3 mm", "LEO 통계 관측"),
    ("ESA OGS 1 m 망원경(GEO)", 0.10, 0.15, "GEO 부근 10~15 cm(+19~21등급)", "GEO 광학"),
    ("MODEST 0.6 m 망원경(GEO)", 0.17, 0.25, "GEO 17~25 cm(17.5~18.3등급)", "GEO 광학"),
    ("미 우주감시망 일반 목록(GEO)", 0.30, 1.0, "GEO 기준 0.3~1 m", "GEO 광학"),
]
cat_c = {"LEO 추적·목록": C1, "LEO 통계 관측": C3, "GEO 광학": C2}
fig, ax = plt.subplots(figsize=(7.8, 4.3))
for k, (n, lo, hi, cond, cat) in enumerate(D[::-1]):
    c = cat_c[cat]
    if hi > lo:
        ax.plot([lo, hi], [k, k], color=c, lw=6, solid_capstyle="round", alpha=0.85)
    else:
        ax.plot(lo, k, "o", color=c, ms=8)
    ax.text(hi * 1.35, k, cond, va="center", fontsize=7.6, color="#333")
ax.set_yticks(range(len(D))); ax.set_yticklabels([d[0] for d in D[::-1]], fontsize=8.2)
ax.set_xscale("log"); ax.set_xlim(1e-3, 30)
ax.set_xticks([1e-3, 1e-2, 1e-1, 1, 10]); ax.set_xticklabels(["1 mm", "1 cm", "10 cm", "1 m", "10 m"])
ax.set_xlabel("최소 탐지 크기(대략적 지름, 로그 눈금)")
for cat, c in cat_c.items():
    ax.plot([], [], "s", color=c, label=cat, ms=8)
ax.legend(fontsize=8, frameon=True, loc="upper right", framealpha=0.9)
ax.grid(axis="x", alpha=0.3)
save(fig, "ch06_detlimits.png")

# ---------------- 4. 센서 지도 ----------------
S = {
    "미국 우주감시망·NASA": (C2, "o", [
        ("Space Fence\n(콰절레인)", 167.47, 9.40), ("AN/FPS-85\n(에글린)", -86.21, 30.57), ("HUSIR\n(웨스트퍼드)", -71.49, 42.62),
        ("Goldstone", -116.89, 35.43), ("GEODSS\n(소코로)", -106.66, 33.82), ("GEODSS\n(마우이)", -156.26, 20.71),
        ("GEODSS\n(디에고가르시아)", 72.45, -7.41), ("SST\n(서호주)", 114.17, -21.82), ("ES-MCAT\n(어센션)", -14.40, -7.97),
        ("MODEST\n(칠레 CTIO)", -70.8, -30.2)]),
    "유럽": ("#7fd1ff", "s", [("TIRA", 7.13, 50.62), ("GRAVES 송신", 5.52, 47.35), ("GRAVES 수신", 5.53, 44.07),
             ("ESA OGS\n(테네리페)", -16.51, 28.30), ("EISCAT\n(트롬쇠)", 19.23, 69.59)]),
    "러시아 ASPOS OKP 광학망": ("#f2c14e", "^", [("Nauchny", 34.0, 44.73), ("Kislovodsk", 42.66, 43.74), ("Byurakan", 44.27, 40.33),
             ("Blagoveshchensk", 127.5, 50.3), ("Ussuriysk", 132.2, 43.7), ("Pico dos Dias", -45.58, -22.53)]),
    "일본 JAXA": ("#ff8fb1", "D", [("가미사이바라\n·비세이", 133.7, 35.0)]),
    "한국 OWL-Net(국가 단위)": ("#9cff7a", "*", [("몽골", 106.3, 47.9), ("모로코", -7.87, 31.2), ("이스라엘", 34.76, 30.6),
             ("미국", -110.79, 32.44), ("한국(대전 본부)", 127.37, 36.37)]),
}
bg = Image.open(OUT / "src_nasa_blackmarble2012.jpg").convert("RGB")
bg = ImageEnhance.Brightness(bg).enhance(1.9)
fig, ax = plt.subplots(figsize=(7.9, 4.6))
ax.imshow(np.asarray(bg), extent=[-180, 180, -90, 90], aspect="auto")
# 라벨 위치(절대 좌표). None 이면 라벨 생략(그룹 라벨로 대체)
LAB = {"Space Fence\n(콰절레인)": (146, 14), "AN/FPS-85\n(에글린)": (-82, 21), "HUSIR\n(웨스트퍼드)": (-68, 46),
       "Goldstone": (-150, 38), "GEODSS\n(소코로)": (-112, 18), "GEODSS\n(마우이)": (-170, 8),
       "GEODSS\n(디에고가르시아)": (76, -14), "SST\n(서호주)": (118, -30), "ES-MCAT\n(어센션)": (-11, -15),
       "MODEST\n(칠레 CTIO)": (-66, -38), "TIRA": (-6, 56), "GRAVES 송신": (10, 46), "GRAVES 수신": None,
       "ESA OGS\n(테네리페)": (-40, 18), "EISCAT\n(트롬쇠)": (23, 71), "Nauchny": None, "Kislovodsk": None,
       "Byurakan": None, "Blagoveshchensk": None, "Ussuriysk": None, "Pico dos Dias": (-41, -20),
       "가미사이바라\n·비세이": (140, 37), "몽골": (100, 53), "모로코": (-14, 34), "이스라엘": (26, 22),
       "미국": None, "한국(대전 본부)": (100, 24)}
GROUP = [("ASPOS OKP\n(크림·캅카스·아르메니아)", 30, 58), ("ASPOS OKP(극동)", 120, 58)]
for grp, (c, m, pts) in S.items():
    for n, lo, la in pts:
        ax.plot(lo, la, m, color=c, ms=7 if m != "*" else 11, mec="black", mew=0.5)
        p = LAB.get(n, (lo + 3, la + 2))
        if p is not None:
            ax.text(p[0], p[1], n.replace("GRAVES 송신", "GRAVES"), color="white", fontsize=6.4, linespacing=1.0)
    ax.plot([], [], m, color=c, ms=7, mec="black", mew=0.5, label=grp)
for t, x, y in GROUP:
    ax.text(x, y, t, color="#f2c14e", fontsize=6.4, linespacing=1.0)
ax.set_xlim(-180, 180); ax.set_ylim(-60, 80)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-60, 81, 30))
ax.set_xlabel("경도(°)"); ax.set_ylabel("위도(°)")
ax.legend(loc="lower left", fontsize=7, framealpha=0.85, ncol=2)
save(fig, "ch06_sensor_map.png")
