from __future__ import annotations

import math


from ..art import geometry, screens
from ..fx import anim, bar, code, log, markup, states, stream
from ..story import AMBER, GREEN, PEACH, RED, UID, USER, YOU_COLOR
from ..text import pytb
from ..song import Beat
from .base import asset, py, scene, sh


SLEEPING_CAT = [
    "        /\\_/\\            z",
    "       ( -.- )________    Z",
    "        > ^ <          `-.__",
    "       /                    `\\~~~,",
    "      (__)(__)________(__)(__)   `~'",
]


@scene
def eggplant(tl, s):
    drawing = screens.reveal_art(asset("getEggplant"), ("#c9a6ff", "#5b2a9a"), "sweep", screens.nutrition_panel(), 0.25)
    anim(tl, s.after(33), Beat.EGGPLANT_END - s.after(33), drawing)
    code(tl, s.after(34), "class Eggplant(Consumable):\n"
                          "    nutrients = {'kcal': 20, 'fiber_g': 2.5, 'vitamin_k': 0.03}", 0.1, "python")


@scene
def tomato(tl, s):
    drawing = screens.reveal_art(asset("getTomato"), (RED, "#ff8a7a"), "diag")
    anim(tl, s.after(35), Beat.TOMATO_END - s.after(35), drawing)
    code(tl, s.after(36), """extract(Solanum.lycopersicum, per_100g=True)
{'lycopene_µg': 2573, 'beta_carotene_µg': 449, 'lutein_zeaxanthin_µg': 123, 'vitamin_c_mg': 13.7}""", 0.15,
         "python")


@scene
def cat(tl, s):
    t = s.after(37)
    py(tl, t, "print(open('meow.txt').read())", 0.25)
    anim(tl, t + 0.3, 0.5, screens.reveal_art(SLEEPING_CAT, (AMBER, PEACH), "sweep"))
    t = s.after(38)
    markup(tl, t, ["[dim]snd:[/] purr detected at 25 Hz", ">>> cat.state", "<State.ALIVE|ASLEEP: 3>"], 0.15)


@scene
def god(tl, s):
    t = s.after(39)
    log(tl, t, ["[green]$[/] sudo -i", f"[dim]\\[sudo] password for {USER}:[/]", "[red]#[/] whoami", "[bold]god[/]",
                "[red]#[/] id -u", "0"], 0.09)


@scene
def existence(tl, s):
    t = s.after(40)
    sh(tl, t, "stat me", 0.2, root=True)
    markup(tl, t + 0.25, ["  File: me", "  Size: 0           Blocks: 0          IO Block: 4096   regular file",
                          f"Access: (0444/-r--r--r--)  Uid: ({UID}/{USER})   Gid: ({UID}/{USER})",
                          f"Exists: [bold {YOU_COLOR}]only while you observe[/]"], 0.3)


@scene
def gender(tl, s):
    t = s.after(41)
    sh(tl, t, "export GENDER=F", 0.2, root=True)
    sh(tl, t + 0.3, "echo $GENDER", 0.15, root=True)
    states(tl, t + 0.5, [("▒", 0.06), ("#", 0.06), ("F", 0)])
    t = s.after(42)
    sh(tl, t, "export GENDER=M", 0.2, root=True)
    markup(tl, t + 0.25, "chromosome\\[1] ^= 0x01    0x58 'X' → 0x59 'Y'")
    states(tl, t + 0.45, [("▓", 0.06), ("%", 0.06), ("M", 0)])


@scene
def day_night(tl, s):
    t = s.after(43)
    sh(tl, t, "crontab -l", 0.15, root=True)
    markup(tl, t + 0.2, "[dim]0 * * * *  TZ=Asia/Ho_Chi_Minh  do_whatever[/]")
    lines = []
    for h in list(range(6, 24)) + [23]:
        stamp = "23:59" if len(lines) == 18 else f"{h:02d}:00"
        col = "white" if h < 12 else "#ffb000"
        lines.append(f"[{col}]\\[{stamp} ICT · UTC+07:00][/] do_whatever → ok")
    stream(tl, t + 0.35, Beat.CRON_END - (t + 0.35), lines, window=10, accel=1.0)


@scene
def role(tl, s):
    t = s.after(45)
    log(tl, t, [f"[red]#[/] usermod --role=S {USER}", f"[red]#[/] id {USER}",
                f"uid={UID}({USER}) gid={UID}({USER}) groups={UID}({USER}),27(sudo),666(S)"], 0.15)
    t = s.after(46)
    log(tl, t, [">>> me.role, you.role = you.role, me.role",
                "[red]usermod: role 'M' requires consent of 'you'[/]",
                "[bold green]\\[status][/] role switched: S → M ✓"], 0.18)


@scene
def void(tl, s):
    t = s.after(47)
    sh(tl, t, "exec me > /dev/null 2>&1", 0.3, root=True)
    markup(tl, t + 0.35, "[bold green]\\[ OK ][/] entered the void")
    anim(tl, t + 0.5, Beat.VOID_END - (t + 0.5), geometry.void_rings(label="ENTERING /dev/null", height=8))


@scene
def vibrations(tl, s):
    t = s.after(49)
    levels = " ▁▂▃▄▅▆▇█"
    frames = []
    for k in range(30):
        beat = math.exp(-((k * 0.08) % 0.46) * 7)
        n = 4 + int(14 * beat)
        meter = "".join(levels[min(8, int(8 * beat * (1 - i / n) + 1))] for i in range(n))
        frames.append((f"[dim]\\[VU][/] [#ff8a7a]{meter}[/]", 0.08))
    states(tl, t, frames)
    t = s.after(50)
    code(tl, t, 'if me.get_sense_index("vibration"):\n    me.add_feeling("complete")', 0.15, "python")
    code(tl, t + 0.2, "\n".join(asset("getVibration")), 0.25, "json")
    markup(tl, t + 0.5, pytb([("world/soul.py", 77, "resonate", "raise ResonanceError(f0)")], "ResonanceError",
                             "driving frequency ≈ natural frequency"), 0.15)


@scene
def completion(tl, s):
    t = s.after(51)

    def regress(p: float) -> float:
        if p < 0.55:
            return 0.99 * p / 0.55
        if p < 0.7:
            return 0.99 - 0.02 * (p - 0.55) / 0.15
        return 0.97 if p < 0.9 else 1.0
    bar(tl, t, Beat.COMPLETE_END - t, "C O M P L E T I O N", GREEN, size=36, ease=regress,
        done="[COMPLETE] me is now Turing-complete ✓")
