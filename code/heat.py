"""Chapter 3: transient conduction in a wall, explicit and implicit."""
import numpy as np

# Inputs (SI units)
THICKNESS = 0.05      # m
DIFFUSIVITY = 1.4e-5  # m2/s, carbon steel
T_START = 100.0       # deg C
T_SIDE = 0.0          # deg C, both faces


def exact_centre(t, terms=50):
    """Fourier series for a wall whose two faces drop to T_SIDE at t = 0."""
    k = np.arange(terms)
    odd = 2 * k + 1
    series = (-1.0) ** k / odd * np.exp(-DIFFUSIVITY * (odd * np.pi / THICKNESS) ** 2 * t)
    return T_SIDE + (T_START - T_SIDE) * 4 / np.pi * series.sum()


def start(cells):
    temperature = np.full(cells + 1, T_START)
    temperature[[0, -1]] = T_SIDE
    return temperature


def explicit(cells, dt, steps):
    fourier = DIFFUSIVITY * dt / (THICKNESS / cells) ** 2
    temperature = start(cells)
    for _ in range(steps):
        temperature[1:-1] += fourier * (temperature[2:] - 2 * temperature[1:-1] + temperature[:-2])
    return temperature


def implicit(cells, dt, steps):
    fourier = DIFFUSIVITY * dt / (THICKNESS / cells) ** 2
    n = cells + 1
    matrix = np.eye(n)
    for i in range(1, n - 1):
        matrix[i, i - 1:i + 2] = [-fourier, 1 + 2 * fourier, -fourier]
    temperature = start(cells)
    for _ in range(steps):
        temperature = np.linalg.solve(matrix, temperature)
    return temperature


if __name__ == "__main__":
    t_end, cells = 20.0, 20
    dx = THICKNESS / cells
    dt_max = dx**2 / (2 * DIFFUSIVITY)
    print(f"dx = {dx * 1000:.2f} mm, largest stable explicit step = {dt_max:.4f} s")
    print(f"exact centre temperature at {t_end:.0f} s: {exact_centre(t_end):.3f} C")
    for steps in (100, 90, 85):
        dt = t_end / steps
        fo = DIFFUSIVITY * dt / dx**2
        centre = explicit(cells, dt, steps)[cells // 2]
        print(f"explicit  dt = {dt:.4f} s  Fo = {fo:.3f}  centre = {centre:.2f}")
    for steps in (100, 20, 10):
        dt = t_end / steps
        fo = DIFFUSIVITY * dt / dx**2
        centre = implicit(cells, dt, steps)[cells // 2]
        print(f"implicit  dt = {dt:.4f} s  Fo = {fo:.3f}  centre = {centre:.3f}")
