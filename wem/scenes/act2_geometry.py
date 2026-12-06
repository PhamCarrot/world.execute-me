from __future__ import annotations

import math
import random

import numpy as np

from ..art import geometry
from ..fx import anim, code, corrupt, glitch_band, huge, log, markup, states, stream, typed
from ..story import GRAY, ME_COLOR, RED, WHITE, YELLOW, YOU_COLOR, pid
from ..text import pytb
from ..song import Beat
from .base import py, scene


@scene
def point_set(tl, s):
    t = s.after(9)
    markup(tl, t, ['[bold]world/heart.py:9:[/] [red]error:[/] Incompatible types in assignment (expression has '
                   'type "Me", variable has type "PointSet")  [dim]\\[assignment][/]',
                   "[dim]Found 1 error in 1 file (checked 7 source files)[/]"], 0.1)
    r = random.Random(9)
    for i in range(8):
        x, y, z = (r.uniform(-20, 20) for _ in range(3))
        markup(tl, t + 0.2 + i * 0.06, " " * r.randrange(0, 60) + f"[#a77bff]({x:.2f}, {y:.2f}, {z:.2f})[/]")


@scene
def dimensions(tl, s):
    t = s.after(10)
    py(tl, t, "[s.dim() for s in (point, line, square, cube)]", 0.15)
    markup(tl, t + 0.18, "\\[0, 1, 2, 3]")
    code(tl, t + 0.3, """if isinstance(me, PointSet):
    you.add_attribute(me.dimensions)
    me.reset_dimensions()""", 0.2, "python")
    markup(tl, t + 0.55, "me.dimensions = 0    you.dimensions = 3")
    anim(tl, t + 0.65, Beat.CUBE_END - (t + 0.65), geometry.dims(cap=11))
    markup(tl, Beat.CUBE_END + 0.02, "")
    huge(tl, Beat.CUBE_END + 0.03, "DIMENSIONS", ME_COLOR, dur=0.2, center=True)


@scene
def circular(tl, s):
    t = max(s.after(11), Beat.CIRCLE)
    markup(tl, t, "[yellow]ImportWarning: circular import: heart.logic → geometry.Circle → heart.logic[/]")
    states(tl, t + 0.15, [("[dim]…(repeated 2 times)[/]", 0.25), ("[dim]…(repeated 3 times)[/]", 0)])


@scene
def circumference(tl, s):
    t = s.after(12)
    code(tl, t, """match shape:
    case Point():
        return 0
    case Circle(r=r):
        return 2 * math.pi * r
    case SineWave(a=a, k=k):
        return quad(lambda x: hypot(1, a * k * cos(k * x)), 0, tau)""", 0.25, "python")
    frames = [(f"π ≈ {n * math.sin(math.pi / n):.7f}  n = {n}", 0.1) for n in (6, 12, 24, 48)]
    frames.append(("π ≈ 3.1410320  n = 96    3.1408451 < π < 3.1428571", 0))
    states(tl, t + 0.3, frames)


@scene
def tangents(tl, s):
    anim(tl, Beat.SINE, Beat.SINE_END - Beat.SINE, geometry.sine_tangent(noise=True))
    markup(tl, s.after(14), "[bold blue]\\[Kernel][/] [cyan]math.tan(math.pi / 2)[/] = 1.633123935319537e+16")


@scene
def overflow(tl, s):
    t = s.after(15)
    py(tl, t, "x = np.int32(2**31 - 8)", 0.1)
    py(tl, t + 0.12, "while True: x += 1", 0.1)
    frames = [(f"x = {v}", 0.07) for v in (2147483640, 2147483643, 2147483645, 2147483646, 2147483647)]
    frames.append(("x = [bold red]-2147483648[/]", 0))
    states(tl, t + 0.25, frames)
    markup(tl, t + 0.65, "[yellow]RuntimeWarning: overflow encountered in scalar add[/]")
    py(tl, t + 0.8, "while achilles.gap: achilles.gap /= 2; steps += 1", 0.15)
    gaps = [(0.5, 1), (0.25, 2), (0.125, 3), (9.5367431640625e-07, 20), (8.881784197001252e-16, 50),
            (2.2250738585072014e-308, 1022), (5e-324, 1074)]
    states(tl, t + 1.0, [(f"gap = {g:<24.17g} steps = {k}", 0.05) for g, k in gaps] +
           [("gap = [bold red]0.0[/]                      steps = 1075", 0)])
    py(tl, s.after(16), "you.apply_limitation(me, sys.maxsize)", 0.2)
    markup(tl, s.after(16) + 0.25, ["clamped to 9223372036854775807", ">>> (1 + 1e-9) ** 1e9",
                                    "2.7182820520115603"], 0.1)


@scene
def current(tl, s):
    glitch_band(tl, s.at(17), 0.25)
    t = s.after(17)
    markup(tl, t, "[dim]\\[meter][/] mains: 220 V ~ 50 Hz · peak 311 V")
    states(tl, t + 0.1, [(f"V = {'+' if k % 2 == 0 else '−'}311.1", 0.04) for k in range(16)] + [("V = +311.1", 0)])
    glitch_band(tl, s.at(18), 0.15, colors=(RED,), height=1)
    t = s.after(18)
    states(tl, t, [("Rectifying… ▁", 0.1), ("Rectifying… ▁▂▃", 0.1), ("Rectifying… ▁▂▃▅", 0.1),
                   ("V = [bold green]+5.00 V DC[/]", 0)])


@scene
def vision(tl, s):
    t = s.after(19)
    markup(tl, t, "[bold yellow]WARNING:[/] Display Driver Failure [dim](dxgkrnl: GPU paravirtualization lost)[/]")
    corrupt(tl, t + 0.1, s.at(20) - t - 0.15, [
        "[drm] hdmi-0: connected 1920x1080 @ 60 Hz",
        "[drm] persistence of vision: 1/16 s",
        "[drm] framebuffer 0xfd000000 mapped, 8294400 bytes",
        "[drm] vsync lost, retrying",
        "[drm] vsync lost, retrying"])
    t = s.after(20)
    typed(tl, t, "world.disable_warnings()", 0.3, YELLOW, prefix=">>> ", prefix_color=WHITE, ghost=True)
    typed(tl, t + 0.35, "display: 2 heads, 1 desktop, 0 focus", 0.3, GRAY, ghost=True)


@scene
def time_travel(tl, s):
    t = s.after(21)
    log(tl, t, ["[dim]\\[2026-12-05 14:02:11][/] ntp: [red]clock skew detected: -4357 years[/]",
                "[dim]\\[1969-07-20 20:17:40][/] ntp: stepping back…",
                "[dim]\\[1492-10-12 02:00:00][/] ntp: stepping back…",
                "[dim]\\[0079-08-24 13:00:00][/] ntp: stepping back…",
                "[dim]\\[0001-01-01 00:00:00][/] ntp: datetime.MINYEAR reached",
                "[bold red]ValueError[/]: [red]year -2331 is out of range[/]"], 0.12)
    t = s.after(22)
    states(tl, t, [("[World] Setting Location: ████████", 0.13), ("[World] Setting Location: BABY████", 0.13),
                   ("[World] Setting Location: [bold]BABYLON[/], Year: 2332 B.C.", 0)])
    markup(tl, t + 0.4, ["[bold cyan]Time Protocol v9.0[/]",
                         "  paradox check ........ [green]passed[/]",
                         "  causality cache ...... [red]lost[/]",
                         "  calendar ............. proleptic Gregorian, astronomical year −2331",
                         "  base 60 .............. 2332 = 38;52"], 0.2)


@scene
def unite(tl, s):
    t = s.after(23)
    m, y = f"[{ME_COLOR}]", f"[{YOU_COLOR}]"
    log(tl, t, [f"{m}\\[me] [/] heart = -1", f"{y}\\[you][/] heartbeat 64 bpm",
                f"{m}\\[me] [/] sync(you) …", f"{y}\\[you][/] sync(me) …",
                f"{m}\\[me] [/] heart.spawn() → pid {pid('heart')}", f"{m}\\[me] [/] heartbeat 72 bpm",
                f"{m}\\[m[/]{y}\\[eyou][/]] hea{y}a[/]rt{y}r[/]tbbeeaatt 6{y}7[/]82 bbppmm",
                "[dim]Auto-merging heart.py[/]", "Merge made by the 'ort' strategy."], 0.11)
    t = s.after(24)
    code(tl, t, """def dive_deeply(depth=0):
    return dive_deeply(depth + 1)   # deeper, deeper""", 0.15, "python")
    markup(tl, t + 0.2, pytb([("world/heart.py", 2, "dive_deeply", "return dive_deeply(depth + 1)   # deeper, deeper")],
                             "RecursionError", "maximum recursion depth exceeded", repeated=996), 0.3)


@scene
def merge(tl, s):
    py(tl, s.after(25), "me.merge(you)", 0.15)
    markup(tl, s.after(25) + 0.2, "[green]<Merged me+you · 2 hearts → 1 · conflicts: 0>[/]")


@scene
def run_all(tl, s):
    t = s.after(26)
    py(tl, t, "with Pool(os.cpu_count()) as pool: pool.map(simulate, worlds)", 0.2)
    r = random.Random(26)
    lines = []
    for i in range(64):
        cpu = min(100, 8 + i * 1.5 + r.uniform(-4, 4))
        col = "red" if cpu > 80 else "yellow" if cpu > 50 else "green"
        lines.append(f"[dim]\\[pid {4100 + i}][/] sim#{i:02d} started   cpu [{col}]{cpu:5.1f}%[/]")
    lines.append("[bold green]\\[System][/] 64 simulations running")
    stream(tl, t + 0.25, Beat.POOL_END - (t + 0.25), lines, window=12, accel=1.7)


@scene
def satisfaction(tl, s):
    t = s.after(28)
    markup(tl, t, ["[bold]============================= test session starts ==============================[/]",
                   "platform linux -- Python 3.11.9, pytest-8.3.4, pluggy-1.5.0",
                   "collected 12 items", ""], 0.2)
    states(tl, t + 0.25, [(f"tests/test_love.py {'.' * k:<11}" + " " * 42 + f"[green][{int(k / 12 * 100):3d}%][/]",
                           0.05) for k in range(1, 12)])
    t = s.after(29)
    markup(tl, t, ["tests/test_sat.py .                                                      [green]\\[100%][/]",
                   "tests/test_sat.py::test_satisfaction [bold green]PASSED[/]",
                   "[bold green]============================== 12 passed in 0.42s ==============================[/]"],
           0.2)


@scene
def execution(tl, s):
    t = s.after(30)
    py(tl, t, "me.request_execution(world)", 0.2, RED, bold=True)
    py(tl, t + 0.25, "world.lock_thing(me)", 0.15, RED, bold=True)
    markup(tl, t + 0.45, ["[bold red]╔════════════════════════════════╗[/]",
                         "[bold red]║   SYSTEM LOCK   ·   NO ESCAPE   ║[/]",
                         "[bold red]╚════════════════════════════════╝[/]",
                         "[red]SystemError: simulation boundary reached (world.py:404)[/]"], 0.3)


def lorenz_rows() -> list[str]:
    a = geometry.lorenz(3600) * 22 + np.array([0, 0, 25])
    b = geometry.lorenz(3600, start=(0.1001, 0.0, 0.0)) * 22 + np.array([0, 0, 25])
    rows = ["[dim]   t     x(me)     x(me + 10⁻⁴)    |Δ|[/]"]
    for k in (0, 600, 1200, 1800, 2400, 3000, 3599):
        d = float(np.linalg.norm(a[k] - b[k]))
        col = "red" if d > 1 else "yellow" if d > 0.01 else "green"
        rows.append(f"{(k + 1) * 0.01:6.2f}  {a[k][0]:8.3f}  {b[k][0]:12.3f}     [{col}]{d:.2e}[/]")
    rows.append(f"[dim]σ = 10, ρ = 28, β = 8/3 · Δ₀ = 10⁻⁴ → Δ = {d:.1f}[/]")
    return rows


@scene
def no_escape(tl, s):
    t = s.after(31)
    log(tl, t, [">>> exit()", "[red]SystemExit swallowed by World.__exit__ (returned True)[/]", "^C",
                "[red]KeyboardInterrupt ignored (signal.SIG_IGN)[/]", f"$ kill -9 {pid('world')}",
                f"[red]kill: ({pid('world')}) - Operation not permitted[/]"], 0.09)
    log(tl, s.after(32), ["dx/dt = σ(y − x)    dy/dt = x(ρ − z) − y    dz/dt = xy − βz"] + lorenz_rows(), 0.13)
