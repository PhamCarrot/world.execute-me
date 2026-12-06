from __future__ import annotations

import json

from rich.markup import escape

from ..art import screens
from ..fx import anim, code, log, markup, states, strike, wall
from ..story import CYAN, ME, RED, WHITE, YOU
from ..text import pytb
from ..song import Beat
from .base import py, scene, sh


@scene
def twelve_machines(tl, s):
    py(tl, s.at(67), "for beat in range(12): world.run_execution()", 0.15, RED, bold=True)
    for k, n in enumerate(range(67, 79)):
        last = n == 78
        anim(tl, s.at(n), (s.end(n) - s.at(n)) if not last else 0.75, screens.era_window(k, s.text(n)), keep=last)


COUNT = [("Eins", "de", "Deutsch", "/aɪns/"), ("dos", "es", "Español", "/dos/"),
         ("trois", "fr", "Français", "/tʁwa/"), ("네", "kr", "한국어", "/ne/"), ("fem", "se", "Svenska", "/fɛmː/"),
         ("六", "cn", "中文", "liù /ljoʊ˥˩/")]


@scene
def count(tl, s):
    for i, (word, lang_code, lang, ipa) in enumerate(COUNT):
        t = Beat.COUNT + i * Beat.COUNT_STEP
        anim(tl, t, Beat.COUNT_STEP, screens.count_card(word), keep=False)
        entry = json.dumps({"n": i + 1, "word": word, "code": lang_code, "lang": lang, "ipa": ipa},
                           ensure_ascii=False)
        markup(tl, t + 0.05, f"[dim]{escape(entry)}[/]")
    markup(tl, Beat.SIGKILL, "[bold red]T-0 → SIGKILL (signal 9)[/]")


@scene
def struck(tl, s):
    wall(tl, s.at(80) + 0.01, 0.2, "HÀNH QUYẾT", CYAN, WHITE)
    strike(tl, s.at(80) + 0.22, s.end(80) - s.at(80) - 0.25, "EXECUTION")


@scene
def htop(tl, s):
    code(tl, s.at(81) + 0.02, "if world.is_executable_by(me):\n    you.set_execution(me.to_execution())", 0.15,
         "python")
    t = s.at(81) + 0.25
    kills = [x - t for x in Beat.KILLS]
    anim(tl, t, Beat.HTOP_END - t, screens.htop(kills))


@scene
def restore(tl, s):
    t = s.after(85)
    sh(tl, t, "restore you --from=/backup/you-2026.tar.zst", 0.35)
    log(tl, t + 0.4, ["[red]sha256 mismatch: expected 8f3a…c2, got 0000…00[/]", "retry 1/3…", "retry 2/3…"], 0.15)
    t = s.after(86)
    log(tl, t, ["retry 3/3…", "[red]zstd: /backup/you-2026.tar.zst: Read error (39) : premature end[/]"], 0.12)
    markup(tl, t + 0.3, pytb([("world/backup.py", 88, "restore", "return pickle.loads(blob)"),
                              ("world/you.py", 1, "__setstate__", "self.heart = Heart(state['heart'])")],
                             "KeyError", "'heart'"), 0.2)
    markup(tl, t + 0.6, "[bold red]Simulating Death…[/]")


@scene
def deadlock(tl, s):
    t = s.after(87)
    py(tl, t, "me.escape(world)", 0.12)
    markup(tl, t + 0.15, "[bold red]PermissionError[/]: [red]\\[Errno 13] world is locked by 'you'[/]")
    t += 0.3
    frames = []
    for k in range(6):
        dots = "." * (k % 4 + 1)
        frames.append(([f"Thread-1 ({ME})  waiting for lock({YOU}){dots}",
                        f"Thread-2 ({YOU}) waiting for lock({ME}){dots}"], 0.1))
    states(tl, t, frames)
    t = s.after(88)
    log(tl, t, [f"[red]deadlock detected:[/] {ME} → {YOU} → {ME}",
                "[bold green]\\[ OK ][/] final sequence complete"], 0.25)
    markup(tl, Beat.TRAPPED, "[bold red]T R A P P E D[/]")
