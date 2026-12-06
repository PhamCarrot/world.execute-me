from __future__ import annotations

import math
import random

import numpy as np

from ..canvas import (Canvas, Plot, cube_mesh, gradient, rotation, shade, sphere, to_dots)
from ..fx import art_rows
from ..story import CYAN, GRAY, PEACH, PURPLE, RED, WHITE, YELLOW
from ..text import rng


def seg(p: float, a: float, b: float) -> float:
    return 0.0 if p <= a else 1.0 if p >= b else (p - a) / (b - a)


def smooth(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def spaced(text: str) -> str:
    return " ".join(text)


def dims(cap: int = 15):
    r = random.Random(3)
    cloud = np.array([(r.uniform(-1.6, 1.6), r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(70)])
    V, E = cube_mesh(3)

    def frame(t: float, p: float, width: int) -> Canvas:
        H, W = art_rows(cap), min(width, 74)
        c = Canvas(W, H)
        plot = Plot(W, H)
        cx, cy, scale, dist = W / 2 + 4, H / 2, H * 1.25, 4.0
        if p < 0.18:
            k = smooth(seg(p, 0.0, 0.16))
            xd, yd, _ = to_dots(cloud * (1 - k), np.eye(3), cx, cy, scale, dist)
            plot.dots(xd, yd, WHITE)
            dim = 0
        else:
            ex = smooth(seg(p, 0.18, 0.36))
            ey = smooth(seg(p, 0.38, 0.56))
            ez = smooth(seg(p, 0.58, 0.74))
            dim = 1 + (p >= 0.38) + (p >= 0.58)
            spin = seg(p, 0.58, 0.8)
            R = rotation(0.45 * spin, (0.7 + t * 0.9) * spin, 0.0)
            S = V * np.array([ex, ey, ez])
            xd, yd, _ = to_dots(S, R, cx, cy, scale, dist)
            for a, b in E:
                plot.line(xd[a], yd[a], xd[b], yd[b], WHITE)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    plot.dots([xd[7] + dx], [yd[7] + dy], PEACH)
        plot.draw(c, 0, 0)
        c.put(1, 1, "dim", GRAY)
        c.put(5, 1, str(dim), PEACH, bold=True)
        c.put(1, 2, "▮" * dim + "▯" * (3 - dim), PEACH)
        return c
    return frame


def sine_tangent(noise: bool = False):
    def frame(t: float, p: float, width: int) -> Canvas:
        H, W = art_rows(13), min(width, 96)
        c = Canvas(W, H)
        plot = Plot(W, H)
        r = H * 2 - 3
        cx, cy = r + 2, H * 2
        x0 = cx + r + 10
        span = W * 2 - x0 - 2
        theta = t * 2.4
        plot.circle(cx, cy, r, "#3a3f47")
        px, py = cx + r * math.cos(theta), cy - r * math.sin(theta)
        plot.line(cx, cy, px, py, CYAN)
        plot.line(px, py, x0, py, "#555b66")
        plot.line(x0 - 2, cy, W * 2 - 1, cy, "#2c3038")
        drawn = int(span * min(1.0, 0.25 + p * 1.5))
        k = np.arange(drawn)
        ys = cy - r * np.sin(theta - k * 0.045)
        plot.poly(list(zip(x0 + k, ys)), WHITE, closed=False)
        q = (t * 0.25) % 1.0
        j = int(q * max(1, drawn - 1))
        slope = r * 0.045 * math.cos(theta - j * 0.045)
        tx, ty = x0 + j, cy - r * math.sin(theta - j * 0.045)
        half = 22 / math.sqrt(1 + slope * slope)
        plot.line(tx - half, ty - slope * half, tx + half, ty + slope * half, YELLOW)
        for dx in (-1, 0, 1):
            plot.dots([tx + dx, tx], [ty, ty + dx], YELLOW)
        plot.draw(c, 0, 0)
        c.put(max(0, W - 24), 0, f"tan(θ) = {-slope:+.3f}", YELLOW)
        c.put(max(0, W - 24), H - 1, spaced("TANGENTS"), PURPLE, bold=True)
        if noise:
            r = rng("tear", int(t * 12))
            for _ in range(2 if r.random() < 0.35 else 0):
                y, k = r.randrange(H), r.choice([-3, -2, 2, 4])
                for arr in (c.ch, c.fg, c.bold):
                    arr[y] = np.roll(arr[y], k)
        return c
    return frame


def lorenz(n: int = 4200, dt: float = 0.01, start=(0.1, 0.0, 0.0)) -> np.ndarray:
    def f(s):
        x, y, z = s
        return np.array([10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z])
    s = np.array(start, float)
    out = np.empty((n, 3))
    for i in range(n):
        k1 = f(s)
        k2 = f(s + dt / 2 * k1)
        k3 = f(s + dt / 2 * k2)
        k4 = f(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out[i] = s
    return (out - np.array([0, 0, 25])) / 22.0


def void_rings(stops=("#000000", "#0b3d4a", "#3fe0ff", "#ffffff"), label: str = "ENTERING VOID",
               label_color: str = WHITE, height: int | None = None):
    pal = gradient(list(stops), 10)
    digits = np.array(list("0123456789ABCDEF"))

    def frame(t: float, p: float, width: int) -> Canvas:
        H, W = height or art_rows(19), min(width, 110)
        c = Canvas(W, H)
        ys, xs = np.mgrid[0:H, 0:W]
        cx, cy = W / 2, H / 2
        r = np.hypot((xs - cx) / 2.0, ys - cy)
        hole = 1.5 + 1.8 * (0.5 + 0.5 * math.sin(t * 1.7))
        v = np.sin(r * 1.25 - t * 5.5) * 0.5 + 0.5
        v *= np.clip((r - hole) / 2.0, 0, 1)
        on = v > 0.32
        c.ch[on] = digits[((r * 3 + t * 9).astype(int) % 16)[on]]
        c.fg[on] = pal[np.minimum((v[on] * 10).astype(int), 9)]
        if label:
            text = f"  {label}  " * 8
            off = int(t * 12) % (len(label) + 4)
            c.put(0, int(cy), text[off:off + W], label_color, bold=True)
        return c
    return frame


def globe(cap: int = 16):
    S, SN = sphere(1.0, 160, 80)
    u = np.linspace(0, math.tau, 160, endpoint=False)[:, None]
    v = np.linspace(-math.pi / 2, math.pi / 2, 80)[None, :]
    land = (np.sin(3 * u + 0.5) * np.cos(2 * v) + 0.6 * np.sin(5 * u + 1.3) * np.sin(3 * v + 0.4)
            + 0.3 * np.cos(7 * u) > 0.35).astype(int)
    pals = np.stack([gradient(["#04121f", "#1d5a8c", "#6cc2ff"], 10), gradient(["#0b2a0b", "#3fae3f", "#d6ffb0"], 10)])

    def frame(t: float, p: float, width: int) -> Canvas:
        H, W = art_rows(cap), min(width, 80)
        c = Canvas(W, H)
        shade(c, S, SN, rotation(0.35, t * 0.9, 0.15), cx=W / 2, cy=(H - 3) / 2, scale=(H - 3) * 1.25, dist=3.0,
              colors=pals, groups=land, light=(-0.4, 0.5, -0.75), ambient=0.12, ramp=" .:-=+*#%@")
        return c
    return frame


def dumb_plot(fn_points, title: str = "heart", xr=(-1.5, 1.5), yr=(-1.25, 1.5), cols: int = 64, rows_: int = 18):
    pts = np.asarray(fn_points)

    def frame(t: float, p: float, width: int) -> Canvas:
        W, H = min(width - 1, cols + 9), rows_ + 3
        c = Canvas(W, H)
        x0, x1, y0, y1 = 7, W - 2, 0, H - 3
        c.put(x0, y0, "+" + "-" * (x1 - x0 - 1) + "+", GRAY)
        c.put(x0, y1, "+" + "-" * (x1 - x0 - 1) + "+", GRAY)
        for y in range(y0 + 1, y1):
            c.put(x0, y, "|", GRAY)
            c.put(x1, y, "|", GRAY)
        for k in range(5):
            v = yr[1] - (yr[1] - yr[0]) * k / 4
            y = y0 + round((y1 - y0) * k / 4)
            c.put(0, y, f"{v:6.2f}", GRAY)
            c.put(x0, y, "+", GRAY)
        for k in range(7):
            v = xr[0] + (xr[1] - xr[0]) * k / 6
            x = x0 + round((x1 - x0) * k / 6)
            c.put(x, y1, "+", GRAY)
            c.put(max(0, x - 2), y1 + 1, f"{v:4.1f}", GRAY)
        c.put(x1 - len(title) - 6, y0 + 1, f"{title} ****", WHITE)
        n = int(len(pts) * smooth(seg(p, 0.0, 0.9)))
        for x, y in pts[:n]:
            cx = x0 + 1 + round((x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0 - 2))
            cy = y0 + 1 + round((yr[1] - y) / (yr[1] - yr[0]) * (y1 - y0 - 2))
            c.put(cx, cy, "*", RED, bold=True)
        return c
    return frame
