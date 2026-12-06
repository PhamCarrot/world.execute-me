from __future__ import annotations

import random


from ..art import geometry, screens
from ..fx import anim, bar, code, huge, keys, log, markup, stream, typed
from ..story import GREEN, LOVE, ME_COLOR, WHITE, YOU_COLOR
from ..text import pytb
from ..song import Beat
from .base import py, scene, short_hash


@scene
def boot(tl, s):
    anim(tl, s.after(1), 0.5, screens.vm_boot())
    lines = ["[dim]\\[    0.000000][/] Linux version 6.6.87.2-microsoft-standard-WSL2 (world@thecity)",
             "[dim]\\[    0.000000][/] Command line: init=/sbin/heart quiet",
             "[dim]\\[    0.015625][/] ACPI: RSDP 0x00000000000F0490 000024 (v02 THECITY)",
             "[dim]\\[    0.031250][/] [yellow]ACPI Warning: \\_SB.HEART._PRW: evaluation failed (AE_NOT_FOUND)[/]",
             "[dim]\\[    0.062500][/] Memory: 4096K/4096K available",
             "[dim]\\[    0.125000][/] smpboot: CPU0: \\[REDACTED]"]
    t = s.after(1) + 0.55
    for i, line in enumerate(lines):
        markup(tl, t, line)
        t += max(0.03, 0.14 - i * 0.025)


@scene
def shield(tl, s):
    t = s.after(2)
    py(tl, t, "shield.enable()")

    def stall(p: float) -> float:
        return 0.87 * p / 0.45 if p < 0.45 else 0.87 if p < 0.85 else 1.0
    bar(tl, t + 0.25, s.at(3) - t - 0.3, "PROTECTION", GREEN, size=34, ease=stall,
        done="PROTECTION [██████████████████████████████████] 100%  shield: on")


@scene
def fragments(tl, s):
    t = s.after(3)
    for i in range(8):
        line = (f"write fragment\\[{i}] … [green]ok[/]  [dim]sha1:{short_hash('you', i)}[/]" if i < 7 else
                f"write fragment\\[{i}] … [yellow]checksum mismatch (ignored)[/]")
        markup(tl, t + i * 0.08, line)


@scene
def object_creation(tl, s):
    t = s.after(4)
    code(tl, t, """@dataclass
class Lovable:
    name: str
    age: int
    machine: bool
    heart: int
    loved: bool""", 0.3, "python")
    py(tl, t + 0.35, 'me = Lovable("Me", 0, True, -1, False)', 0.15)
    py(tl, t + 0.55, 'you = Lovable("You", 0, False, -1, False)', 0.15)
    markup(tl, t + 0.75, [f"[{ME_COLOR}]Lovable(name='Me', age=0, machine=True, heart=-1, loved=False)[/]",
                          f"[{YOU_COLOR}]Lovable(name='You', age=0, machine=False, heart=-1, loved=False)[/]"], 0.1)


@scene
def parameters(tl, s):
    keys(tl, s.after(5), "Enter parameters > ",
         "me.age=0 you.age=0 lvoe\b\b\bove=None seed=03108891624980232", cps=42)


@scene
def initialize(tl, s):
    t = s.after(6)
    markup(tl, t, ["[dim]# ──────────────────────────────[/]", "[dim]#  INITIALIZE[/]",
                   "[dim]# ──────────────────────────────[/]"], 0.1)
    markup(tl, t + 0.15, pytb([("world/manager.py", 123, "terminate_world",
                                "raise RuntimeError('no failsafe for graceful termination')")],
                              "RuntimeError", "Failed to terminate the simulated world. No failsafes implemented."),
           0.2)
    log(tl, s.at(7) - 0.2, ["[yellow]warning:[/] bypassing safety checks [bold](--unsafe)[/]",
                            ">>> world.toggle_validity(False)", ">>> world.toggle_telemetry(False)",
                            "[cyan]\\[World][/] booting instance #5 · instances #1–#4: executed"], 0.06)


@scene
def new_world(tl, s):
    for i, line in enumerate(["world = World(5)", "world.add(me)", "world.add(you)"]):
        py(tl, s.after(7) + i * 0.2, line, 0.15)


@scene
def simulation_run(tl, s):
    tl.clear(s.end(8))
    t = s.end(8) + 0.05
    typed(tl, t, "world.start_simulation()", 0.4, WHITE, prefix=">>> ", prefix_color=GREEN)
    typed(tl, t + 0.5, "ast.dump(ast.parse('world.execute(me)'))", 0.45, WHITE, prefix=">>> ", prefix_color=GREEN)
    markup(tl, t + 1.05, "[cyan]Module(body=[Expr(value=Call(func=Attribute(value=Name(id='world'), "
                         "attr='execute'), args=[Name(id='me')]))])[/]")


@scene
def spawn_log(tl, s):
    r = random.Random(1679)
    kinds = [("Star", "1.989e30"), ("Planet", "5.972e24"), ("Moon", "7.342e22"), ("Comet", "2.2e14"),
             ("Nebula", "1.0e33"), ("Particle", "9.109e-31")]
    warnings = {37: "[yellow]RuntimeWarning: entity #002048 overlaps 'you'[/]",
                101: f"[yellow]DeprecationWarning: {LOVE}[yellow]() will be removed in World 2.0[/]",
                173: "[yellow]ResourceWarning: unclosed file 'memories.db'[/]",
                260: "[yellow]RuntimeWarning: gravity of 'me' is not finite[/]",
                333: "[yellow]UserWarning: 'you' has no physical position[/]"}
    lines = []
    for i in range(1, 421):
        if i in warnings:
            lines.append(warnings[i])
        kind, mass = r.choice(kinds)
        pos = ", ".join(f"{r.uniform(-99, 99):6.1f}" for _ in range(3))
        lines.append(f"[dim]spawn[/] entity #{i:06d}  [cyan]{kind:<8}[/] pos=({pos})  m={mass} kg")
    lines += ["[bold green]\\[World][/] 4,096 stars · 1 moon · 2 observers", "[bold green]\\[World][/] tick 0"]

    def bars(t: float, p: float) -> list[str]:
        inner = 1.0 if p >= 1 else (p * 64) % 1.0
        a, b = int(30 * p), int(30 * inner)
        return [f"world [{'█' * a}{'░' * (30 - a)}] {int(100 * p):3d}%",
                f"chunk [{'▓' * b}{'·' * (30 - b)}] {int(100 * inner):3d}%  ({min(64, int(p * 64) + 1)}/64)"]
    stream(tl, s.end(8) + 1.35, Beat.SPAWN_END - (s.end(8) + 1.35), lines, accel=1.5, footer=bars)


@scene
def globe(tl, s):
    anim(tl, Beat.GLOBE, Beat.GLOBE_END - Beat.GLOBE, geometry.globe(cap=18))
    huge(tl, Beat.GLOBE + 0.6 * (Beat.GLOBE_END - Beat.GLOBE), "THE SIMULATION", WHITE, dur=1.0, center=True)
