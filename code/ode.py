"""Chapter 2: Euler and RK4 for the cooling of a small steel ball."""
import math

# Inputs (SI units)
DIAMETER = 0.02       # m
DENSITY = 7850.0      # kg/m3
HEAT_CAPACITY = 460.0  # J/(kg K)
H_COEFF = 50.0        # W/(m2 K)
T_START = 200.0       # deg C
T_AIR = 25.0          # deg C

# Time constant of a sphere: rho c V / (h A) = rho c D / (6 h)
TAU = DENSITY * HEAT_CAPACITY * DIAMETER / (6 * H_COEFF)


def cooling_rate(t, temperature):
    return -(temperature - T_AIR) / TAU


def exact(t):
    return T_AIR + (T_START - T_AIR) * math.exp(-t / TAU)


def euler_step(f, t, y, dt):
    return y + dt * f(t, y)


def rk4_step(f, t, y, dt):
    k1 = f(t, y)
    k2 = f(t + dt / 2, y + dt / 2 * k1)
    k3 = f(t + dt / 2, y + dt / 2 * k2)
    k4 = f(t + dt, y + dt * k3)
    return y + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6


def solve(step, f, y0, t_end, n):
    """Take n equal steps from 0 to t_end and return the last value."""
    dt = t_end / n
    y = y0
    for i in range(n):
        y = step(f, i * dt, y, dt)
    return y


def orders(step, f, exact_value, y0, t_end, steps=(10, 20, 40, 80)):
    errors = [abs(solve(step, f, y0, t_end, n) - exact_value) for n in steps]
    return [math.log2(a / b) for a, b in zip(errors, errors[1:])]


if __name__ == "__main__":
    t_end = 600.0
    print(f"time constant: {TAU:.1f} s")
    print(f"exact temperature after {t_end:.0f} s: {exact(t_end):.4f} C")
    for n in (10, 20, 40, 80):
        e = solve(euler_step, cooling_rate, T_START, t_end, n)
        r = solve(rk4_step, cooling_rate, T_START, t_end, n)
        print(f"n = {n:3d}   Euler {e:9.4f}   RK4 {r:9.4f}")
    print("order, Euler:", [round(p, 2) for p in orders(euler_step, cooling_rate, exact(t_end), T_START, t_end)])
    print("order, RK4  :", [round(p, 2) for p in orders(rk4_step, cooling_rate, exact(t_end), T_START, t_end)])
    # A problem where time appears in f:  y' = -2 t y,  y(0) = 1
    print("order, RK4, y' = -2ty:", [round(p, 2) for p in orders(rk4_step, lambda t, y: -2 * t * y, math.exp(-4), 1.0, 2.0)])
