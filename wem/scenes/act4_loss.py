from __future__ import annotations


from rich.markup import escape

from ..art import screens
from ..fx import anim, code, decode, glitch_band, log, markup, say, storm, typed, wall
from ..story import GRAY, GREEN, RED, STACK, USER, WHITE, YOU, pid
from ..text import hexdump, pytb
from ..song import Beat
from .base import scene, sh


@scene
def abandoned(tl, s):
    markup(tl, s.after(52), "[bold red]ERROR[/] [red]heart: peer 'you' heartbeat timeout (3 missed)[/]")
    who = [("mom", "ECONNRESET"), ("dad", "ETIMEDOUT"), ("momoi", "EHOSTUNREACH"), ("faust", "EPIPE"),
           ("dragonfruit", "ENETDOWN"), (YOU, "ConnectionResetError: [Errno 104] Connection reset by peer")]
    for (name, why), n in zip(who, range(53, 59)):
        markup(tl, s.after(n) + (0.12 if n == 54 else 0), f"[bold red]ERROR[/] [red]chat: {name} left "
               f"#sunday-dinner ({escape(why)})[/]")
    markup(tl, s.after(59), "[bold red]ERROR[/] [red]chat: #sunday-dinner has 1 member: me[/]")
    markup(tl, Beat.CONNECTION_LOST, "[bold red]\\[Network] CONNECTION LOST[/]")


@scene
def moved(tl, s):
    markup(tl, s.after(60), pytb([("world/heart.py", 42, "hold", "me.hold(you)")], "UnboundLocalError",
                                 "cannot access local variable 'you' where it is not associated with a value",
                                 caret="        ^^^"), 0.3)


@scene
def defragment(tl, s):
    anim(tl, s.after(61), Beat.DEFRAG_END - s.after(61), screens.defrag())
    log(tl, s.after(62), [">>> del memories[:]", ">>> gc.collect()", "1679", ">>> sys.getrefcount(you)", "3",
                          ">>> \\[type(r).__name__ for r in gc.get_referrers(you)]", "\\['Heart', 'list']",
                          "[yellow]thermal:[/] 1679 bits erased · heat ≥ kT·ln2 × 1679 = 4.82e-18 J",
                          '>>> me.remove_feeling("disheratened")',
                          "[bold red]KeyError[/]: [red]'disheratened'[/]"], 0.08)


@scene
def disheartened(tl, s):
    t = s.at(63) + 0.05
    log(tl, t, [f"$ renice -n 19 -p {pid('heart')}", f"{pid('heart')} (process ID) old priority 0, new priority 19",
                "[yellow]heart.service: degraded[/]"], 0.15)
    for i, (text, col) in enumerate([("heart: tick", "#9a9a9a"), ("heart: tick", "#7a7a7a"),
                                     ("heart: tick", "#5a5a5a"), ("heart: …", "#3a3a3a")]):
        say(tl, t + 0.55 + i * (0.2 + i * 0.08), text, col)


@scene
def challenge(tl, s):
    t = s.after(64)
    typed(tl, t, "sudo challenge --target=god", 0.6, WHITE, prefix="$ ", prefix_color=GREEN)
    say(tl, t + 0.8, f"[sudo] password for {USER}: ", GRAY)
    say(tl, t + 1.6, "Sorry, try again.", WHITE)
    say(tl, t + 1.9, f"[sudo] password for {USER}: ", GRAY)
    t = s.after(65) + 0.3
    markup(tl, t, f"[bold red]{USER} is not in the sudoers file. This incident will be reported.[/]")
    code(tl, t + 0.3, """try:
    me.set_opinion(me.get_opinion_index("you are here"), False)
except IllegalArgumentError:
    world.announce("God is always true.")""", 0.25, "python")
    markup(tl, t + 0.7, pytb([("world/me.py", 64, "set_opinion", "raise IllegalArgumentError(index)")],
                             "IllegalArgumentError", "opinion 'you are here' cannot be False"), 0.2)
    markup(tl, t + 1.05, "[bold white]\\[world.announce][/] [bold]God is always true.[/]")


@scene
def illegal_arguments(tl, s):
    t = s.after(66)
    for i, arg in enumerate(["illegal argument", "(*&(%#)()_%(#", "illegal argument"]):
        decode(tl, t + i * 0.28, f"ValueError: {arg}", 0.25, RED, prefix="[Console] ", noise_color="#7a0a0a")


@scene
def chained(tl, s):
    first = pytb([("world/god.py", 1, "challenge", "return god(me)")], "TypeError", "'God' object is not callable")
    second = pytb([("world/execute.py", 1679, "execute", "challenge(god)"),
                   ("world/god.py", 1, "challenge", "raise IllegalArgumentError(you)")],
                  "IllegalArgumentError", "you have made some illegal arguments")
    markup(tl, s.end(66) + 0.02, first + ["", "During handling of the above exception, another exception occurred:",
                                         ""] + second, 0.8)


@scene
def fatal(tl, s):
    markup(tl, s.end(66) + 0.95, ["[bold red]Fatal Python error: Segmentation fault[/]", "",
                                  "Current thread 0x00001a2c (most recent call first):",
                                  '  File "world/god.py", line 1 in challenge',
                                  '  File "world/execute.py", line 1679 in execute',
                                  '  File "<frozen runpy>", line 88 in _run_code',
                                  "",
                                  "[dim]Extension modules: numpy.core._multiarray_umath, PIL._imaging (total: 2)[/]"],
           0.5)


@scene
def core_dump(tl, s):
    t = s.end(66) + 1.6
    sh(tl, t, f"xxd core.{pid('heart')} | head -8", 0.2)
    data = (b"\x7fELF\x02\x01\x01\x00" + b"\x00" * 8 + b"LOVE\x00\x00\x00\x00you\x00stay\x00" +
            b"\xde\xad\xbe\xef" * 2 + b"world.execute(me)\x00\xff\x00me\x00" + bytes(range(0x30, 0x48)))
    marks = set(range(data.index(b"LOVE"), data.index(b"LOVE") + 4))
    markup(tl, t + 0.25, hexdump(data, 0x7ffd5e1f0000, marks), 0.6)


@scene
def segfault(tl, s):
    t = s.end(66) + 2.62
    wall(tl, t + 0.1, 0.35, "LỖI PHÂN ĐOẠN", WHITE, "#b00020")
    markup(tl, t + 0.5, "[bold red]Segmentation fault (core dumped)[/]")


@scene
def kernel_oops(tl, s):
    markup(tl, s.end(66) + 3.4, ["[red]BUG: unable to handle page fault for address: 000000000000dead[/]",
                                 "#PF: supervisor write access in kernel mode",
                                 "Oops: 0002 \\[#1] PREEMPT SMP NOPTI",
                                 f"CPU: 0 PID: {pid('heart')} Comm: heart Tainted: G      D     "
                                 "6.6.87.2-microsoft-standard-WSL2",
                                 "RIP: 0010:heart_beat+0x42/0x1679",
                                 "Call Trace:", " <TASK>", "  world_execute+0x7f/0x1979",
                                 "  do_syscall_64+0x5d/0x90", " </TASK>",
                                 "[bold red]Kernel panic - not syncing: Attempted to kill init! "
                                 "exitcode=0x0000000b[/]"], 0.9)


@scene
def traceroute(tl, s):
    hops = [f" {k}  [cyan]{name:<12}[/] {ms:.2f} ms" for k, (name, ms) in
            enumerate(zip(STACK, (0.42, 0.87, 1.33, 2.71, 4.09)), 1)]
    log(tl, s.end(66) + 4.6, ["[white]$ traceroute god[/]", "traceroute to god (0.0.0.0), 30 hops max"] + hops +
        [" 6  [dim]* * *[/]", " 7  [dim]* * *[/]"], 0.2)


@scene
def noise_storm(tl, s):
    storm(tl, s.end(66) + 6.6, Beat.STORM_END - (s.end(66) + 6.6), height=14)
    markup(tl, Beat.STORM_END + 0.02, "[red]system integrity: 0%[/]")
    glitch_band(tl, Beat.STORM_END + 0.1, 0.7, height=8)
