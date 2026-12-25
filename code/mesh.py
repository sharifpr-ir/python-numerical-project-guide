"""Chapter 4: three meshes, observed order and grid convergence index."""
import math

import numpy as np

EXACT_TIP = 1 / math.cosh(3)


def fin_tip(cells, tip_row):
    """Steady fin T'' = 9 T, T = 1 at the base, insulated tip."""
    h = 1 / cells
    a = np.diag(np.full(cells, -(2 + 9 * h**2))) + np.diag(np.ones(cells - 1), 1) + np.diag(np.ones(cells - 1), -1)
    b = np.zeros(cells)
    b[0] = -1
    if tip_row == "central":
        a[-1, -2] = 2
    else:
        a[-1, -2:] = [-1, 1]
    return np.linalg.solve(a, b)[-1]


def grid_study(fine, medium, coarse, ratio=2.0):
    """Order, extrapolated value and GCI (percent) for one constant ratio."""
    order = math.log((coarse - medium) / (medium - fine)) / math.log(ratio)
    extrapolated = fine + (fine - medium) / (ratio**order - 1)
    gci = 1.25 * abs((fine - extrapolated) / fine) * 100
    return order, extrapolated, gci


if __name__ == "__main__":
    print(f"exact tip temperature: {EXACT_TIP:.6f}")
    for row in ("central", "one-sided"):
        tips = [fin_tip(n, row) for n in (80, 40, 20)]
        order, extrapolated, gci = grid_study(*tips)
        true_error = 100 * abs(tips[0] - EXACT_TIP) / tips[0]
        print(f"{row:10s}", " ".join(f"{t:.6f}" for t in tips),
              f" order {order:.2f}  extrapolated {extrapolated:.6f}  GCI {gci:.3f} %  true error {true_error:.3f} %")
