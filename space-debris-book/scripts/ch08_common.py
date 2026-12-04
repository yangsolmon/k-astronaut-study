"""제8장 그래프 공통 설정."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "ch08"
OUT.mkdir(parents=True, exist_ok=True)
C1, C2, C3, C4, C5 = "#0d2a52", "#c8642a", "#1d5fa8", "#6a9fd8", "#9aa5b1"
plt.rcParams.update({
    "font.family": "NanumGothic", 
    "mathtext.fontset": "dejavusans", "mathtext.default": "rm", "axes.unicode_minus": False, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200,
    "axes.titlesize": 11, "axes.labelsize": 10,
})


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


def logfmt(ax, axis="y"):
    """로그 축 눈금을 10^n (DejaVu 수식 글꼴)으로 표시."""
    import numpy as np
    from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
    a = ax.yaxis if axis == "y" else ax.xaxis
    a.set_major_locator(LogLocator(base=10, numticks=15))
    a.set_major_formatter(FuncFormatter(lambda x, p: f"$10^{{{int(round(np.log10(x)))}}}$"))
    a.set_minor_formatter(NullFormatter())
