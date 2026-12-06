from __future__ import annotations

import random


from ..art import screens
from ..fx import anim, bar, log, markup, shuffle, states
from ..story import CYAN, GREEN, MOON, PROFILE, WHITE
from ..text import NOISE
from .base import scene
from ..engine import Timeline


def welcome_lines() -> list[str]:
    info = PROFILE
    width = max(map(len, MOON))
    top = max(0, (len(MOON) - len(info)) // 2)
    out = []
    for i, logo in enumerate(MOON):
        k = i - top
        out.append(logo.ljust(width) + "\t" + info[k] if 0 <= k < len(info) else logo)
    return out


def corrupted_profile() -> list[str]:
    r = random.Random(61)
    out = []
    for line in welcome_lines():
        logo, tab, info = line.partition("\t")
        key, colon, value = info.partition(": ")
        if key == "OS":
            value = "^%^%^#$%#$&^*&^&^&%^%^&*"
        elif colon and key not in ("Host", "Terminal"):
            value = "".join(c if c == " " or r.random() > 0.4 else r.choice(NOISE) for c in value)
        out.append(logo + tab + key + colon + value if tab else line)
    return out


@scene(opening=True)
def welcome(tl: Timeline, t: float) -> float:
    return anim(tl, t, 0.9, screens.reveal_art(welcome_lines(), (GREEN, "#a77bff"), "sweep"))


@scene(opening=True)
def python_build(tl: Timeline, t: float) -> float:
    t += 0.15
    markup(tl, t, "[dim]Resolving dependencies…[/]")
    markup(tl, t + 0.3, "  [cyan]numpy[/] 1.26.3 · [cyan]rich[/] 15.0.0 · [cyan]pillow[/] 13.0.0 · "
                        "[cyan]heart[/] 0.1.0 [dim](local)[/]")
    markup(tl, t + 0.6, "Listing 'world'...")
    markup(tl, t + 0.8, "Compiling 'world/__init__.py'...")
    states(tl, t + 1.0, [("Compiling 'world/heart.py'...", 0.25), ("Compiling 'world/he▒rt.py'... [red]✗[/]", 0.2),
                         ("Compiling 'world/heart.py'... [dim](retry)[/]", 0.25), ("Compiling 'world/heart.py'...", 0)])
    markup(tl, t + 1.75, "[yellow]world/heart.py:12:5: F841[/] Local variable `feelings` is assigned to but never used")
    for i, mod in enumerate(("me", "you", "execute")):
        markup(tl, t + 2.0 + i * 0.15, f"Compiling 'world/{mod}.py'...")
    bar(tl, t + 2.5, 0.7, "Building wheel", CYAN, size=30, done="Building wheel [==============================] done",
        fill="=", empty=" ")
    markup(tl, t + 3.3, "[bold green]Built[/] world_execute_me-1.0.0-py3-none-any.whl [dim](7 modules, 3.14 s)[/]")
    markup(tl, t + 3.5, "[dim]$ python -m world.execute[/]")
    return t + 3.9


@scene(opening=True)
def runtime_checks(tl: Timeline, t: float) -> float:
    return log(tl, t, ["[bold green]\\[  OK  ][/] Memory pool mapped [dim]..........[/] 4096K",
                       "[bold green]\\[  OK  ][/] Entropy source stable [dim].......[/] 0.9997",
                       "[bold yellow]\\[ WARN ][/] Emotion module [dim]..............[/] [yellow]not found[/]",
                       "[bold green]\\[  OK  ][/] Permission granted [dim]..........[/] [bold]EXECUTE[/]"], 0.28) + 0.3


@scene(opening=True)
def credits(tl: Timeline, t: float) -> float:
    shuffle(tl, t, "Song: World.Execute(Me)", 0.9, WHITE, mojibake=True)
    shuffle(tl, t + 1.0, "Producer: Mili", 0.7, WHITE, mojibake=True)
    return t + 1.7 + 2.0
