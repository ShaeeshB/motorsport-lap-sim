"""Compare car setups on the sample circuit; print a table and write plots to results/."""
from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from lap import drive_acceleration, flying_lap, speed_limit, standing_start
from longitudinal import Car
from track import discretise, load_segments

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
BASE = Car()
SETUPS = {
    "Baseline": BASE,
    "+10% grip": replace(BASE, mu=BASE.mu * 1.1),
    "+10% power": replace(BASE, power=BASE.power * 1.1),
    "+Downforce": replace(BASE, cl_a=2.0, cd_a=BASE.cd_a + 0.3),  # wings also add drag
}
COLOURS = dict(zip(SETUPS, ["#257de0", "#f47230", "#00b894", "#f2a600",  # up to 8 setups
                            "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]))
INK, GREY = "#666666", "#dddddd"

plt.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY,
    "axes.grid": True, "grid.color": GREY, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.titlelocation": "left", "lines.linewidth": 2, "legend.frameon": False,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(RESULTS / name, dpi=150)
    plt.close(fig)


def plot_standing_start(car):
    x, v, _ = standing_start(car, 2000)
    fig, (top, bottom) = plt.subplots(2, sharex=True, figsize=(9, 6))
    top.plot(x, v * 3.6, color=COLOURS["Baseline"])
    top.set(title="Standing start, baseline car (simulated)", ylabel="Speed (km/h)", ylim=0)
    bottom.plot(x, [drive_acceleration(car, s) for s in v], color=COLOURS["Baseline"])
    bottom.set(xlabel="Distance (m)", ylabel="Acceleration (m/s²)", ylim=0, xlim=(0, 2000))
    save(fig, "standing_start.png")


def plot_speed_profile(x, v, curvature, limit):
    fig, (top, bottom) = plt.subplots(2, sharex=True, figsize=(10, 6), height_ratios=[2, 1])
    top.stairs(limit * 3.6, x, baseline=None, color=INK, linewidth=1.5, linestyle="--",
               label="Limit at this curvature")
    top.plot(x, v * 3.6, color=COLOURS["Baseline"], label="Car")
    top.set(ylabel="Speed (km/h)", ylim=0)
    top.set_title("Flying lap, baseline car (simulated)", pad=28)
    top.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=2, borderaxespad=0.2)
    bottom.stairs(curvature, x, baseline=None, color=COLOURS["Baseline"], linewidth=2)
    bottom.set(xlabel="Distance (m)", ylabel="Curvature (1/m)\n+ left, − right", xlim=(0, x[-1]))
    save(fig, "speed_profile.png")


def plot_comparison(laps):
    x, _, base_time = laps["Baseline"]
    fig, (top, bottom) = plt.subplots(2, sharex=True, figsize=(10, 6.5), height_ratios=[2, 1])
    for name, (_, v, t) in laps.items():
        top.plot(x, v * 3.6, color=COLOURS[name], label=name)
        bottom.plot(x, t - base_time, color=COLOURS[name])
        if name != "Baseline":
            bottom.annotate(name, (x[-1], (t - base_time)[-1]), xytext=(6, 0),
                            textcoords="offset points", va="center", color=INK)
    top.set(ylabel="Speed (km/h)", ylim=0)
    top.set_title("Setup comparison (simulated)", pad=28)
    top.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=4, borderaxespad=0.2)
    bottom.set(xlabel="Distance (m)", ylabel="Time vs baseline (s)\nlower is faster",
               xlim=(0, x[-1]))
    save(fig, "comparison.png")


def main():
    RESULTS.mkdir(exist_ok=True)
    dx, curvature = discretise(load_segments(ROOT / "data" / "track.csv"))
    laps = {name: flying_lap(car, dx, curvature) for name, car in SETUPS.items()}

    base_time = laps["Baseline"][2][-1]
    print(f"Circuit: {dx.sum():.0f} m\n")
    print(f"{'Setup':<12}{'Lap (s)':>9}{'Diff (s)':>10}{'Min km/h':>10}{'Max km/h':>10}")
    for name, (_, v, t) in laps.items():
        print(f"{name:<12}{t[-1]:9.2f}{t[-1] - base_time:+10.2f}{v.min() * 3.6:10.1f}{v.max() * 3.6:10.1f}")

    plot_standing_start(BASE)
    x, v, _ = laps["Baseline"]
    plot_speed_profile(x, v, curvature, speed_limit(BASE, curvature))
    plot_comparison(laps)
    print(f"\nPlots written to {RESULTS}")


if __name__ == "__main__":
    main()
