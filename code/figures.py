"""Chapter 5: the figures of this guide."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import heat
import ode

OUT = Path(__file__).resolve().parent.parent / "figures"
SAVE = {"dpi": 200, "bbox_inches": "tight", "metadata": {"Software": None}}


def order_figure():
    steps = np.array([10, 20, 40, 80, 160])
    true_value = ode.exact(600.0)
    fig, ax = plt.subplots(figsize=(6, 4))
    for name, step, marker in (("Euler", ode.euler_step, "o"), ("RK4", ode.rk4_step, "s")):
        error = [abs(ode.solve(step, ode.cooling_rate, ode.T_START, 600.0, n) - true_value) for n in steps]
        ax.loglog(600.0 / steps, error, marker + "-", label=name)
    ax.set_xlabel("Time step (s)")
    ax.set_ylabel("Error after 600 s (°C)")
    ax.grid(True, which="major", alpha=0.3)
    ax.legend()
    fig.savefig(OUT / "order.png", **SAVE)
    plt.close(fig)


def stability_figure():
    cells, t_end = 20, 20.0
    x = np.linspace(0, heat.THICKNESS * 1000, cells + 1)
    fig, ax = plt.subplots(figsize=(6, 4))
    for steps, style in ((100, "o-"), (85, "s--")):
        fo = heat.DIFFUSIVITY * t_end / steps / (heat.THICKNESS / cells) ** 2
        ax.plot(x, heat.explicit(cells, t_end / steps, steps), style, ms=4, label=f"Fo = {fo:.3f}")
    ax.set_xlabel("Position (mm)")
    ax.set_ylabel("Temperature after 20 s (°C)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.savefig(OUT / "stability.png", **SAVE)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    order_figure()
    stability_figure()
