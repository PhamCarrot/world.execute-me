from __future__ import annotations


from rich.markup import escape

from ..art import screens
from ..fx import anim, bar, desync, huge, log, markup, storm, wall
from ..story import CYAN, GREEN, LOGIN, WHITE, YOU_COLOR, pid
from ..text import pytb, zalgo
from ..song import Beat
from .base import py, scene
from .act0_opening import corrupted_profile, welcome_lines


@scene
def outro_desync(tl, s):
    lines = [f"[Console] {s.text(n)}" for n in range(1, len(s.cues) + 1)]
    desync(tl, Beat.OUTRO, Beat.OUTRO_END - Beat.OUTRO, lines, height=16)
    markup(tl, Beat.OUTRO_END + 0.02, "[red]vsync: lost · frame buffer replayed from scrollback[/]")


@scene
def corrupted_world(tl, s):
    t = Beat.BROKEN_WORLD
    markup(tl, t, f"[bold white]{LOGIN}[/]  [dim]· override: ROOT · status: Escalating[/]")
    anim(tl, t + 0.15, 0.8, screens.reveal_art(corrupted_profile(), ("#ff3b3b", "#7a0a0a"), "sweep", ahead="·"))
    log(tl, t + 1.05, ["[red]4129@$_(921242421[/]", "[red]42@#@!#24124[/]"], 0.12)
    bar(tl, t + 1.35, 2.4, "You", YOU_COLOR, phrases=("4$@(*&$J$@", "Y@$@$%%#", "$%#%.", "You"), glitch=True)
    markup(tl, t + 3.9, pytb([("world/simulation.py", 1, "create", "open('World.pak', 'rb')")], "FileNotFoundError",
                             "[Errno 2] No such file or directory: 'World.pak'"), 0.2)
    log(tl, t + 4.5, ["[yellow]\\[kernel][/] CPU0: core temperature above threshold (101°C)",
                      "[yellow]\\[kernel][/] thermal throttling engaged",
                      "[dim]01001100 01001111 01010110 01000101[/]"], 0.25)
    storm(tl, t + 5.4, Beat.BROKEN_WORLD_END - (t + 5.4), height=8)


@scene
def last_wall(tl, s):
    wall(tl, s.after(98), s.end(98) - s.after(98) - 0.02, "HÀNH QUYẾT", CYAN, WHITE)


@scene
def shutdown(tl, s):
    t = s.end(98) + 0.05
    py(tl, t, "World.new()", 0.15)
    markup(tl, t + 0.2, pytb([("world/__init__.py", 1, "new", "return World.load('World.pak')")], "FileNotFoundError",
                             "[Errno 2] No such file or directory: 'World.pak'"), 0.2)
    py(tl, t + 0.5, "World(6)", 0.12)
    markup(tl, t + 0.68, "[bold red]RuntimeError[/]: [red]cannot create World #6: worlds #1–#5 were executed[/]")
    py(tl, t + 0.9, "World.new(seed=0)", 0.12)
    markup(tl, t + 1.08, "[bold red]OverflowError[/]: [red]entropy exceeds maximum[/]")
    for i in range(2):
        markup(tl, t + 1.22 + i * 0.1, f"[red]{escape(zalgo('ERROR world.new: no world left to create', 0.6, i))}[/]")
    py(tl, t + 1.55, "exit()", 0.1)
    markup(tl, t + 1.75, ["Exception ignored in: <function Heart.__del__ at 0x7f3a2c1e0d60>"] +
           pytb([("world/heart.py", 77, "__del__", "self.owner.release(self)")], "ReferenceError",
                "weakly-referenced object no longer exists"), 0.3)
    markup(tl, t + 2.15, "[yellow]ResourceWarning: unclosed file <_io.BufferedReader name='memories.db'>[/]")
    log(tl, t + 2.5, ["         Stopping heart.service - Heart Daemon...",
                      f"[bold red]\\[FAILED][/] Failed to stop heart.service - Heart Daemon: process {pid('heart')} "
                      "dumped core (status=11/SEGV).",
                      "         Stopping you.service - You...",
                      "[bold red]\\[FAILED][/] Failed to stop you.service - You: Unit you.service not loaded.",
                      "[bold green]\\[  OK  ][/] Unmounted memories.mount - /var/lib/memories.",
                      "[bold green]\\[  OK  ][/] Stopped target world.target - Simulated World.",
                      "[bold green]\\[  OK  ][/] Reached target shutdown.target - System Shutdown.",
                      "[bold green]\\[  OK  ][/] Finished systemd-poweroff.service - System Power Off.",
                      "[dim]\\[ 1679.617000][/] reboot: Power down"], 0.2)
    markup(tl, t + 4.5, ["", "[dim]\\[process exited with code 0 (0x00000000)][/]",
                         "[dim]You can now close this terminal with Ctrl+D, or press Enter to restart.[/]"], 0.2)
    huge(tl, t + 5.3, "world.execute(me);", WHITE, dur=0.6)


@scene
def welcome_again(tl, s):
    anim(tl, s.end(98) + 6.75, 0.6, screens.reveal_art(welcome_lines(), (GREEN, "#a77bff"), "sweep"))
