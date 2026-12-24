"""Render the two endpoint cases of the synthetic Atelier circle study.

Run python demos/render_arcs.py with Matplotlib installed. The diagram uses
unit circles scaled for display. Only the statistics come from the CSV.
"""

import csv
from math import cos, isfinite, radians, sin
from pathlib import Path

import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.patches import Arc, Circle

ROOT = Path(__file__).resolve().parents[1]
ANGLES = (30, 180)
FONTS = Path(mpl.get_data_path()) / "fonts" / "ttf"
BACKGROUND, TEXT, MUTED = "#0B1624", "#F4F7FF", "#B4C6D7"
ARC, RESULT = "#4DE3CD", "#FFBF68"
AUTHOR = "Piero Flores López"


def read_summary(path):
    """Check that both pooled cases support the shared caption."""
    deviations = {}
    captions = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            angle = int(row["arc_degrees"])
            if row["seed"] != "pooled" or angle not in ANGLES:
                continue
            if angle in deviations:
                raise ValueError(f"Duplicate pooled row for {angle} degrees")
            points = int(row["points_per_profile"])
            trials = int(row["profiles"])
            sigma = float(row["noise_sd_per_axis_um"])
            rms = float(row["mean_radial_rms_um"])
            sd = float(row["sd_fitted_diameter_um"])
            if points < 3 or trials < 2 or not all(
                isfinite(v) and v >= 0 for v in (sigma, rms, sd)
            ):
                raise ValueError(f"Invalid pooled statistics for {angle} degrees")
            captions.add((points, trials, sigma, f"{rms:.2f}"))
            deviations[angle] = sd
    if len(deviations) != len(ANGLES):
        raise ValueError(f"Expected one pooled row for each angle in {ANGLES}")
    if len(captions) != 1:
        raise ValueError("The study settings or rounded RMS differ between arcs")
    return captions.pop(), deviations


def draw_arc(ax, x, angle):
    """Highlight the sampled arc and mark its endpoints and centre."""
    y, radius = 460, 148
    half = angle / 2
    dx, dy = radius * sin(radians(half)), radius * cos(radians(half))
    ax.add_patch(Circle((x, y), radius, fill=False, edgecolor="#526A80",
                        linewidth=2, linestyle=(0, (3.5, 4))))
    ax.plot([x - dx, x, x + dx], [y + dy, y, y + dy], color="#819BB4",
            linewidth=1.8)
    ax.add_patch(Arc((x, y), 2 * radius, 2 * radius, theta1=90 - half,
                     theta2=90 + half, color=ARC, linewidth=8, zorder=3))
    for end in (x - dx, x + dx):
        ax.add_patch(Circle((end, y + dy), 9, facecolor=TEXT,
                            edgecolor=BACKGROUND, linewidth=2, zorder=4))
    ax.add_patch(Circle((x, y), 5, color=TEXT, linewidth=0, zorder=4))


def render(source, output):
    (points, trials, sigma, rms), deviations = read_summary(source)
    fig = Figure(figsize=(12, 9.6), dpi=160, facecolor=BACKGROUND)
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 1200), ylim=(0, 960), aspect="equal")
    ax.set_axis_off()

    def label(x, y, text, size, color=TEXT, align="left", face="DejaVuSans"):
        ax.text(x, y, text, ha=align, va="center", color=color, fontsize=size,
                fontproperties=FONTS / f"{face}.ttf")

    ax.hlines([108, 862], 52, 1148, colors="#304458", linewidth=1.6)
    label(52, 908, "ATELIER", 23, ARC, face="DejaVuSans-Bold")
    label(1148, 908, "SYNTHETIC 2D STUDY", 20, MUTED, "right", "DejaVuSansMono")
    label(52, 801, "How stable is the fitted diameter?", 40, face="DejaVuSans-Bold")
    label(52, 727, f"Mean radial RMS residual ≈ {rms} µm for both arcs", 28, ARC)
    label(52, 670, f"{points:,} points per arc   ·   {trials:,} trials per angle"
          "   ·   Free centre and radius", 21, MUTED)

    for x, angle in zip((310, 890), ANGLES):
        draw_arc(ax, x, angle)
        label(x, 399, f"{angle}°", 35, align="center")
        label(x, 244, f"{deviations[angle]:.2f} µm", 50, RESULT, "center",
              "DejaVuSans-Bold")
    label(600, 168, "Standard deviation of the fitted diameter", 29, align="center")
    label(52, 54, AUTHOR, 19, face="DejaVuSans-Bold")
    label(1148, 54, f"Schematic arcs   ·   Gaussian noise σ = {sigma:g} µm per axis",
          19, MUTED, "right")

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, format="png", metadata={"Author": AUTHOR})


if __name__ == "__main__":
    with mpl.rc_context():
        mpl.rcdefaults()
        render(ROOT / "data/arc-study.csv", ROOT / "docs/arc-coverage.png")
