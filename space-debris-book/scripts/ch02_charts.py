#!/usr/bin/env python3
"""제2장 그래프 생성: data/satcat.csv(CelesTrak SATCAT, 2026-12-02) 분석 + 공개 수치 재작성 + 연표.

출력: images/ch02/*.png
사용: python3 scripts/ch02_charts.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch02"
OUT.mkdir(parents=True, exist_ok=True)

for f in ["NanumGothic", "Noto Sans CJK KR"]:
    if any(f in x.name for x in fm.fontManager.ttflist):
        plt.rcParams["font.family"] = f
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

C_MAIN, C_ORANGE, C_BLUE, C_LBLUE, C_GRAY = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
TYPE_COL = {"PAY": C_BLUE, "R/B": C_ORANGE, "DEB": C_MAIN, "UNK": C_GRAY}
TYPE_KO = {"PAY": "탑재체(위성)", "R/B": "로켓 상단", "DEB": "파편·임무 관련 물체", "UNK": "미분류"}
TYPES = ["PAY", "R/B", "DEB", "UNK"]
END = pd.Timestamp("2026-12-02")


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


# ------------------------------------------------------------------ data
d = pd.read_csv(ROOT / "data" / "satcat.csv", dtype=str)
d = d[d.ORBIT_CENTER == "EA"].copy()          # 지구 궤도 물체만
d["n"] = d.NORAD_CAT_ID.astype(int)
d["launch"] = pd.to_datetime(d.LAUNCH_DATE)
d["decay"] = pd.to_datetime(d.DECAY_DATE)
# 파편(DEB)은 LAUNCH_DATE가 '모체의 발사일'이므로, 목록 편입 시점을 NORAD 번호로 추정한다.
# (NORAD 번호는 목록 등록 순서대로 부여되므로, 번호가 그보다 작거나 같은 탑재체·로켓 상단의
#  최신 발사일을 그 번호의 등록 시점으로 근사한다.)
intact = d[d.OBJECT_TYPE.isin(["PAY", "R/B"])].sort_values("n")
ref_n = intact.n.values
ref_t = intact.launch.cummax().values
idx = np.searchsorted(ref_n, d.n.values, side="right") - 1
idx = np.clip(idx, 0, len(ref_n) - 1)
est = pd.to_datetime(ref_t[idx])
# 국제우주정거장(1998-067) 등에서 나중에 사출된 물체도 LAUNCH_DATE가 모체 발사일이므로 같은 방식으로 보정한다.
d["entry"] = np.maximum(est, d.launch.values)
# 목록 편입 전에 이미 재진입한 물체(사후 등록)는 '궤도상 수' 계산에서 등록 시점을 발사일로 둔다
late = d.decay.notna() & (d.entry > d.decay)
d.loc[late, "entry"] = d.loc[late, "launch"]
d["entry_year"] = d.entry.dt.year

years = np.arange(1957, 2027)

# ------------------------------------------------------------------ 1. 연말 궤도상 물체 수(재구성)
def onorbit(t):
    alive = (d.entry <= t) & (d.decay.isna() | (d.decay > t))
    return d[alive].OBJECT_TYPE.value_counts()

ts = [pd.Timestamp(f"{y}-12-31") for y in years[:-1]] + [END]
pop = pd.DataFrame([onorbit(t) for t in ts], index=years).fillna(0)[TYPES]

fig, ax = plt.subplots(figsize=(7.6, 4.4))
ax.stackplot(years, [pop[t] for t in TYPES], labels=[TYPE_KO[t] for t in TYPES],
             colors=[TYPE_COL[t] for t in TYPES], alpha=0.92, linewidth=0)
tot = pop.sum(axis=1)
ev = [(1961, "1961 트랜싯 4A 상단 파쇄", 1959, 6500), (1978, "1978 케슬러·쿠르-팔레 논문", 1964, 11000),
      (1993, "1993 IADC 출범", 1981, 15000), (2007, "2007 펑윈-1C ASAT", 1987, 19000),
      (2009, "2009 이리듐-코스모스 충돌", 1990, 23500), (2019, "2019 스타링크 배치 시작", 1995, 28000),
      (2021, "2021 코스모스 1408 ASAT", 1999, 32500)]
for (y, lab, tx, ty) in ev:
    ax.annotate(lab, xy=(y, tot.loc[y]), xytext=(tx, ty), fontsize=7.8, color="#333",
                arrowprops=dict(arrowstyle="-", color="#777", lw=0.6))
ax.set_xlim(1957, 2027)
ax.set_ylim(0, tot.max() * 1.25)
ax.set_xlabel("연도(연말 기준, 2026년은 12월 2일)")
ax.set_ylabel("지구 궤도에 있는 목록 물체 수")
ax.legend(loc="upper left", frameon=False, fontsize=8.5)
ax.grid(axis="y", color="#ddd", lw=0.6)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
save(fig, "onorbit_population.png")

# ------------------------------------------------------------------ 2. 연도별 신규 목록 물체
newc = d.groupby(["entry_year", "OBJECT_TYPE"]).size().unstack(fill_value=0).reindex(years, fill_value=0)
for t in TYPES:
    if t not in newc:
        newc[t] = 0
fig, ax = plt.subplots(figsize=(7.6, 4.0))
bottom = np.zeros(len(years))
for t in TYPES:
    ax.bar(years, newc[t], bottom=bottom, color=TYPE_COL[t], width=0.85, label=TYPE_KO[t])
    bottom += newc[t].values
ax.set_xlim(1956, 2027.5)
ax.set_ylabel("새로 목록에 오른 물체 수(개/년)")
ax.set_xlabel("연도(NORAD 번호로 추정한 목록 편입 연도)")
ax.legend(loc="upper left", frameon=False, fontsize=8.5)
ax.grid(axis="y", color="#ddd", lw=0.6)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
for y, lab in [(1999, "1999\n(펑윈-1C 파편은\n2007년 이후 편입)"), (2007, "2007"), (2009, "2009"), (2021, "2021")]:
    pass
save(fig, "new_objects_per_year.png")

# ------------------------------------------------------------------ 3. 연도별 재진입(소멸)
dec = d[d.decay.notna()].copy()
dec["y"] = dec.decay.dt.year
dc = dec.groupby(["y", "OBJECT_TYPE"]).size().unstack(fill_value=0).reindex(years, fill_value=0)
fig, ax = plt.subplots(figsize=(7.6, 3.8))
bottom = np.zeros(len(years))
for t in TYPES:
    if t in dc:
        ax.bar(years, dc[t], bottom=bottom, color=TYPE_COL[t], width=0.85, label=TYPE_KO[t])
        bottom += dc[t].values
ax.set_xlim(1956, 2027.5)
ax.set_ylabel("대기권 재진입 물체 수(개/년)")
ax.set_xlabel("재진입 연도")
ax.legend(loc="upper left", frameon=False, fontsize=8.5)
ax.grid(axis="y", color="#ddd", lw=0.6)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
save(fig, "decays_per_year.png")

# ------------------------------------------------------------------ 4. 연도별 발사 탑재체: 메가 컨스텔레이션
pay = d[d.OBJECT_TYPE == "PAY"].copy()
pay["y"] = pay.launch.dt.year
# ISS에서 사출된 큐브샛 등(1998-067xx)은 실제 배치 연도(목록 편입 연도 추정치)로 센다
iss = pay.OBJECT_ID.str.startswith("1998-067")
pay.loc[iss, "y"] = pay.loc[iss, "entry"].dt.year
name = pay.OBJECT_NAME.str.upper()
pay["grp"] = np.where(name.str.startswith("STARLINK"), "스타링크(SpaceX)",
             np.where(name.str.startswith("ONEWEB"), "원웹(OneWeb)",
             np.where(name.str.startswith("QIANFAN") | name.str.startswith("GUOWANG") | name.str.startswith("KUIPER"),
                      "첸판·궈왕·카이퍼", "기타 탑재체")))
gy = pay.groupby(["y", "grp"]).size().unstack(fill_value=0).reindex(np.arange(1990, 2027), fill_value=0)
order = ["기타 탑재체", "첸판·궈왕·카이퍼", "원웹(OneWeb)", "스타링크(SpaceX)"]
cols = [C_GRAY, C_LBLUE, C_ORANGE, C_MAIN]
fig, ax = plt.subplots(figsize=(7.6, 4.0))
bottom = np.zeros(len(gy))
for g, c in zip(order, cols):
    v = gy[g].values if g in gy else np.zeros(len(gy))
    ax.bar(gy.index, v, bottom=bottom, color=c, width=0.8, label=g)
    bottom += v
ax.set_ylabel("궤도에 오른 탑재체 수(개/년)")
ax.set_xlabel("발사 연도")
ax.legend(loc="upper left", frameon=False, fontsize=8.5)
ax.grid(axis="y", color="#ddd", lw=0.6)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
ax.annotate("2019년 5월\n스타링크 첫 60기", xy=(2019, gy.loc[2019].sum()), xytext=(2008, 1800),
            fontsize=8, arrowprops=dict(arrowstyle="->", color="#444", lw=0.7))
save(fig, "payloads_megaconstellation.png")

# ------------------------------------------------------------------ 5. 현재 궤도상 파편이 가장 많은 발사(모체 사건)
d["intl"] = d.OBJECT_ID.str[:8]
on = d[(d.OBJECT_TYPE == "DEB") & d.decay.isna()]
top = on.groupby("intl").size().sort_values(ascending=False).head(12)
label = {
    "1999-025": "펑윈-1C (중국, 2007 ASAT 시험)",
    "2022-151": "창정 6A 상단 (중국, 윈하이-3 발사, 2022 파쇄)",
    "1993-036": "코스모스 2251 (러시아, 2009 충돌)",
    "2024-140": "창정 6A 상단 (중국, 첸판 발사, 2024 파쇄)",
    "1981-053": "코스모스 1275 (소련, 1981 파쇄)",
    "2000-055": "NOAA 16 (미국, 2015 파쇄)",
    "1970-025": "토라드 아제나 D 상단 (미국, 님버스 4 발사, 1970 파쇄)",
    "1975-052": "델타 2단 (미국, 님버스 6 발사, 1991 파쇄)",
    "2018-079": "아틀라스 5 센타우어 (미국, 2019 파쇄)",
    "1965-027": "OPS 4682 스냅샷 (미국, 1965 발사, 이상 사건)",
    "1973-086": "델타 2단 (미국, NOAA 3 발사, 1973 파쇄)",
    "1961-015": "에이블스타 상단 (미국, 트랜싯 4A 발사, 1961 파쇄)",
}
tot_deb = d[d.OBJECT_TYPE == "DEB"].groupby("intl").size()
fig, ax = plt.subplots(figsize=(7.6, 4.8))
ys = np.arange(len(top))[::-1]
ax.barh(ys, [tot_deb[k] for k in top.index], color="#d9dee5", label="목록에 오른 파편 누계")
ax.barh(ys, top.values, color=C_MAIN, label="지금도 궤도에 남은 파편")
ax.set_yticks(ys)
ax.set_yticklabels([f"{label.get(k, k)}  [{k}]" for k in top.index], fontsize=8.2)
for y, k, v in zip(ys, top.index, top.values):
    ax.text(tot_deb[k] + 40, y, f"{v:,} / {tot_deb[k]:,}", va="center", fontsize=7.6, color="#333")
ax.set_xlabel("파편 수(개)")
ax.set_xlim(0, tot_deb[top.index].max() * 1.18)
ax.legend(loc="lower right", frameon=False, fontsize=8.5)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{int(v):,}"))
save(fig, "top_debris_sources.png")

# ------------------------------------------------------------------ 6. 10년 단위 국가별 탑재체 발사
own = pay.copy()
own["dec"] = (own.y // 10) * 10
own["o"] = own.OWNER.map(lambda s: "미국" if s == "US" else "소련·러시아" if s == "CIS" else "중국" if s == "PRC"
                         else "영국" if s == "UK" else "기타·국제")
od = own.groupby(["dec", "o"]).size().unstack(fill_value=0)
oo = ["미국", "소련·러시아", "중국", "영국", "기타·국제"]
oc = [C_BLUE, C_ORANGE, "#b03a2e", C_LBLUE, C_GRAY]
fig, ax = plt.subplots(figsize=(7.6, 3.6))
lab = [f"{x}년대" if x < 2020 else "2020~26년" for x in od.index]
bottom = np.zeros(len(od))
share = od.div(od.sum(axis=1), axis=0) * 100
for o, c in zip(oo, oc):
    ax.bar(lab, share[o], bottom=bottom, color=c, label=o, width=0.7)
    for i, (b, v) in enumerate(zip(bottom, share[o])):
        if v > 7:
            ax.text(i, b + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=7.5, color="white")
    bottom += share[o].values
for i, n in enumerate(od.sum(axis=1)):
    ax.text(i, 101.5, f"{n:,}기", ha="center", fontsize=7.5)
ax.set_ylim(0, 108)
ax.set_ylabel("발사된 탑재체 비율(%)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=5, frameon=False, fontsize=8.5)
save(fig, "payload_owner_decade.png")

# ------------------------------------------------------------------ 7. 델타 2단 부동화 효과 (ODQN 23-3 수치 재작성)
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
cats = ["부동화 이전\n(델타 34~154호)", "부동화 이후\n(델타 155~381호)"]
for ax, vals, tl in [(axs[0], [10, 2], "알려진 파쇄 건수"), (axs[1], [1786, 34], "목록에 오른 파쇄 파편 수")]:
    b = ax.bar(cats, vals, color=[C_ORANGE, C_BLUE], width=0.55)
    for r, v in zip(b, vals):
        ax.text(r.get_x() + r.get_width() / 2, v * 1.02, f"{v:,}", ha="center", va="bottom", fontsize=9)
    ax.set_title(tl, fontsize=10)
    ax.set_ylim(0, max(vals) * 1.2)
    ax.tick_params(axis="x", labelsize=8.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
save(fig, "delta_passivation.png")

# ------------------------------------------------------------------ 8~9. 연표 그림
def timeline(events, y0, y1, name, height=7.0):
    fig, ax = plt.subplots(figsize=(7.6, height))
    ax.set_xlim(0, 10)
    ax.set_ylim(y1 + 0.9, y0 - 0.9)
    ax.axis("off")
    X = 0.75
    ax.plot([X, X], [y0 - 0.6, y1 + 0.6], color=C_MAIN, lw=2.2)
    for yr in range(int(np.ceil(y0 / 5) * 5), y1 + 1, 5):
        ax.text(X - 0.18, yr, str(yr), ha="right", va="center", fontsize=8.5, color=C_MAIN, fontweight="bold")
        ax.plot([X - 0.08, X + 0.08], [yr, yr], color=C_MAIN, lw=1.2)
    pos, last = [], -1e9
    step = (y1 - y0 + 1.2) / len(events)
    for (yr, txt, kind) in events:
        p = max(yr, last + step)
        pos.append(p)
        last = p
    over = pos[-1] - (y1 + 0.6)
    if over > 0:
        pos = [p - over * (i / (len(pos) - 1)) for i, p in enumerate(pos)]
    colors = {"사건(파쇄·충돌·재진입)": C_ORANGE, "연구·관측": C_BLUE, "정책·제도": "#2e7d4f", "환경 일반": C_MAIN}
    for (yr, txt, kind), p in zip(events, pos):
        c = [v for k, v in colors.items() if k.startswith(kind)][0]
        ax.plot([X, X + 0.45], [yr, p], color=c, lw=0.8)
        ax.plot(X, yr, "o", ms=4.5, color=c, zorder=3)
        ax.text(X + 0.55, p, txt, va="center", fontsize=8.4, color="#1b1b1b")
    handles = [plt.Line2D([], [], marker="o", ls="", color=c, label=k) for k, c in colors.items()]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4, frameon=False, fontsize=8.5)
    save(fig, name)


ev1 = [
    (1957, "1957.10.4 스푸트니크 1호와 그 로켓 상단(목록 1번) 궤도 진입 — 우주 시대 개막", "환경"),
    (1958, "1958.3.17 뱅가드 1호 발사 — 지금도 궤도에 남은 가장 오래된 인공위성", "환경"),
    (1961, "1961.6.29 트랜싯 4A 에이블스타 상단 폭발 — 최초로 알려진 궤도상 파쇄", "사건"),
    (1963, "1961·1963 웨스트포드 계획 — 구리 바늘 수억 개를 궤도에 뿌린 실험", "사건"),
    (1964, "1964~65 코스모스 50·57 등 소련 위성의 의도적 자폭 시작", "사건"),
    (1967, "1967 NASA 유인우주선센터, 아폴로 우주선의 잔해 충돌 위험 평가", "연구"),
    (1971, "1971 케슬러, 소행성대 입자 밀도·충돌 위험 논문(NASA SP-267)", "연구"),
    (1973, "1973 스카이랩 발사(1970년부터 잔해 충돌 위험 계산)", "연구"),
    (1978, "1978.1.24 코스모스 954 캐나다 추락 / 1978.6 케슬러·쿠르-팔레 '잔해 벨트' 논문", "연구"),
    (1978.5, "1978.6 에크란 2 배터리 폭발 — 정지궤도 최초의 파쇄", "사건"),
    (1979, "1979.7.11 스카이랩 재진입 / 1979.10 NASA 궤도잔해 프로그램(ODPO) 출범", "정책"),
    (1981, "1981 AIAA 우주 잔해 입장문 / 1981.8 델타 155호부터 상단 부동화", "정책"),
    (1983, "1983.6 STS-7 챌린저호 창문, 0.2 mm 페인트 조각에 패임", "사건"),
    (1984, "1984.4 LDEF 배치(1990.1 회수, 5년 9개월 노출)", "연구"),
    (1985, "1985.9.13 미국 솔윈드 위성 ASAT 시험", "사건"),
    (1986, "1986.11.13 아리안 V16 3단(SPOT 1 발사) 폭발 — 약 500개 추적 파편", "사건"),
    (1988, "1988.7.13 미 하원 과학우주기술위원회, 궤도 잔해 청문회", "정책"),
    (1989, "1989 미국 정부 부처 합동 궤도 잔해 보고서", "정책"),
]
timeline(ev1, 1957, 1990, "timeline_1957_1990.png", height=7.4)

ev2 = [
    (1993, "1993.4 IADC 출범(다름슈타트) / NASA 관리지침 NMI 1700.8", "정책"),
    (1994, "1994 UN COPUOS 과학기술소위원회, 우주 잔해를 정식 의제로", "정책"),
    (1995, "1995.8 NASA 안전표준 NSS 1740.14 / 1995.11 미 합동보고서 개정", "정책"),
    (1996, "1996.7.24 프랑스 세리즈 위성, 아리안 파편과 충돌 — 목록 물체 간 첫 우발 충돌", "사건"),
    (1999, "1999 UN 우주 잔해 기술보고서(A/AC.105/720)", "정책"),
    (2001, "2001 미국 정부 궤도 잔해 경감 표준관행(ODMSP)", "정책"),
    (2002, "2002.10 IADC 우주 잔해 경감 가이드라인 합의", "정책"),
    (2004, "2004.6 미국 FCC, 위성 면허에 잔해 경감 규정 도입", "정책"),
    (2007, "2007.1.11 중국 펑윈-1C 위성요격 시험 — 사상 최악의 파편 구름", "사건"),
    (2007.5, "2007 UN COPUOS 경감 가이드라인 채택, 12.22 UN 총회 결의 62/217", "정책"),
    (2009, "2009.2.10 이리듐 33–코스모스 2251 충돌 — 온전한 위성 간 첫 우발 충돌", "사건"),
    (2019, "2019 인도 미션 샥티 / 스타링크 배치 시작 / UN LTS 21개 지침 / ODMSP 개정", "사건"),
    (2021, "2021.11.15 러시아 코스모스 1408 위성요격 시험", "사건"),
    (2023, "2023 ESA 제로 데브리 접근법, 자체 임무에 '5년 내 퇴거' 기준", "정책"),
    (2024, "2024 창정 6A 상단(첸판), 인텔샛 33e 등 대형 파쇄 잇따름", "사건"),
    (2025, "2025 발사 300회 이상, 신규 탑재체 4,000기 이상(ESA)", "환경"),
    (2026, "2026.5 지구 궤도 목록 물체 33,098개(ODQN, 위성 18,189기)", "환경"),
]
timeline(ev2, 1993, 2026, "timeline_1993_2026.png", height=7.0)

# ------------------------------------------------------------------ 통계표용 수치 출력
print("\n[연말 궤도상 물체 수]")
for y in [1960, 1965, 1970, 1980, 1990, 2000, 2006, 2007, 2008, 2009, 2010, 2018, 2019, 2020, 2021, 2022, 2025, 2026]:
    r = pop.loc[y]
    print(y, int(r.sum()), {t: int(r[t]) for t in TYPES})
print("\n[10년 단위 신규 목록·재진입]")
for a in range(1950, 2030, 10):
    yy = [y for y in years if a <= y < a + 10]
    print(a, "new", {t: int(newc.loc[yy, t].sum()) for t in TYPES}, "dec", int(dc.loc[yy].sum().sum()),
          "pay", int(pay[(pay.y >= a) & (pay.y < a + 10)].shape[0]))
print("\n[스타링크] ", gy.get("스타링크(SpaceX)", pd.Series()).loc[2019:].to_dict())
print("payload per year 2018-2026:", gy.sum(axis=1).loc[2015:].to_dict())
print("onorbit now:", d[d.decay.isna()].OBJECT_TYPE.value_counts().to_dict(), "total", int(d.decay.isna().sum()))
s_on = d[(d.decay.isna()) & d.OBJECT_NAME.str.upper().str.startswith("STARLINK")].shape[0]
print("starlink on orbit:", s_on, "payload on orbit:", d[(d.decay.isna()) & (d.OBJECT_TYPE == "PAY")].shape[0])
print("decays 2024,2025,2026:", dc.loc[[2024, 2025, 2026]].sum(axis=1).to_dict())
print("west ford 1963-014 DEB on orbit:", d[(d.intl == "1963-014") & (d.OBJECT_TYPE == "DEB") & d.decay.isna()].shape[0],
      "total DEB", d[(d.intl == "1963-014") & (d.OBJECT_TYPE == "DEB")].shape[0])
print("transit 4a deb on orbit:", top.get("1961-015"), tot_deb.get("1961-015"))
