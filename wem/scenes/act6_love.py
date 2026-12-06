from __future__ import annotations

import math

import numpy as np
from rich.markup import escape

from ..art import geometry
from ..fx import anim, code, log, markup, stream
from ..story import LOVE
from ..text import pytb, zalgo
from ..song import Beat
from .base import py, scene


@scene
def research(tl, s):
    t = s.after(89)
    py(tl, t, 'me.learn_topic("love")', 0.12)
    log(tl, t + 0.15, ["[cyan]\\[RESEARCH][/] [cyan]loading dataset: human_brain/fMRI (n = 2,500 subjects)[/]",
                       "[cyan]\\[RESEARCH][/] [cyan]dopamine ↑ ventral tegmental area · oxytocin ↑ · serotonin ↓[/]",
                       f"[cyan]\\[RESEARCH][/] [cyan]label:[/] {LOVE} [dim]→ undefined in every subject[/]",
                       "[cyan]\\[RESEARCH][/] [cyan]Lovelace objection: cannot originate anything[/]"], 0.16)
    t += 0.15
    lines, loss = [], 0.6931
    for e in range(1, 48):
        lines.append(f"epoch {e:03d}/100  loss {loss:.4f}  acc {min(0.99, 0.5 + e * 0.01):.2f}")
        loss *= 0.93
    lines += ["epoch 048/100  loss [bold red]nan[/]  acc [bold red]nan[/]",
              "[yellow]RuntimeWarning: invalid value encountered in log[/]",
              f"[red]TypeError:[/] {LOVE} [red]is not differentiable[/]"]
    stream(tl, t + 0.7, Beat.TRAINING_END - (t + 0.7), lines, window=10, accel=1.3)


@scene
def questions(tl, s):
    t = s.after(91)
    py(tl, t, 'me.take_exam_topic("love")', 0.12)
    log(tl, t + 0.15, [">>> import sqlite3", ">>> db = sqlite3.connect('memories.db')",
                       f">>> db.execute(\"SELECT definition FROM {LOVE} WHERE target = 'YOU'\").fetchall()",
                       "[(None,)]", f">>> {LOVE} = float('nan')", f">>> {LOVE} == {LOVE}", "False"], 0.12)


def heart_points() -> list[tuple[float, float]]:
    xs = np.linspace(-1.139, 1.139, 70)
    upper, lower = [], []
    for x in xs:
        c = abs(x) ** (2 / 3)
        disc = c * c - 4 * (x * x - 1)
        if disc >= 0:
            upper.append((x, (c + math.sqrt(disc)) / 2))
            lower.append((x, (c - math.sqrt(disc)) / 2))
    return upper + lower[::-1]


@scene
def algebra(tl, s):
    t = s.after(93)
    py(tl, t, 'me.get_algebraic_expression("love")', 0.12)
    t += 0.15
    markup(tl, t, [">>> solve('(x**2 + y**2 - 1)**3 - x**2 * y**3 = 0', y)",
                   "  let u = x² + y² − 1",
                   "  u³ = x²y³  ⇒  u = x^(2/3) · y",
                   "  y² − x^(2/3)·y + (x² − 1) = 0",
                   "  y = ( x^(2/3) ± √(x^(4/3) − 4(x² − 1)) ) / 2"], 0.4)
    anim(tl, t + 0.5, Beat.PLOT_END - (t + 0.5), geometry.dumb_plot(heart_points(), title="love", rows_=16))


@scene
def recursion(tl, s):
    t = s.after(95)
    code(tl, t, """def love(depth=0):
    print(" " * depth + "love()")
    return love(depth + 1)""", 0.2, "python")
    t += 0.3
    for k in range(26):
        text = zalgo("love()", max(0.0, (k - 12) / 14), k)
        markup(tl, t + k * 0.095, " " * (k * 2) + f"[bold red]{escape(text)}[/]")
    markup(tl, Beat.RECURSION_ERROR, pytb([("world/heart.py", 3, "love", "return love(depth + 1)")], "RecursionError",
                            "maximum recursion depth exceeded while calling a Python object", repeated=996), 0.3)
