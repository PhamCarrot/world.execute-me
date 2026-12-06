from __future__ import annotations

import math
import random

import numpy as np

from .geometry import seg, smooth, spaced
from ..canvas import Canvas, gradient, mix, pack
from ..bigtext import card
from ..story import (CYAN, GRAY, GREEN, HOST, LOGIN, ME_COLOR, PEACH, PROCESSES, PURPLE, RED, TEAL, USER, WHITE, YELLOW,
                     YOU_COLOR)


def vm_boot():
    def frame(t: float, p: float, width: int) -> Canvas:
        c = Canvas(min(width, 64), 5)
        mem = min(4096, int(4096 * smooth(seg(p, 0.05, 0.8)) / 64) * 64)
        c.put(0, 0, f"Windows Terminal · wsl.exe --distribution {HOST}", WHITE, bold=True)
        c.put(0, 1, "Hyper-V Virtual Machine Platform · WSL 2", GRAY)
        c.put(0, 3, "CPU : [REDACTED]", WHITE)
        c.put(0, 4, f"Memory : {mem:4d} MB", WHITE)
        if mem >= 4096:
            c.put(18, 4, "OK", GREEN, bold=True)
        return c
    return frame


def reveal_art(lines: list[str], stops=(PURPLE, PEACH), mode: str = "sweep", panel: Canvas | None = None,
               panel_from: float = 0.55, head=WHITE, ahead: str | None = None):
    rows_ = [line.expandtabs(8).rstrip() for line in lines]
    h, w = len(rows_), max(map(len, rows_)) if rows_ else 1
    cells = [(y, x, ch) for y, row in enumerate(rows_) for x, ch in enumerate(row) if ch != " "]
    ys = np.array([c[0] for c in cells])
    xs = np.array([c[1] for c in cells])
    chars = np.array([c[2] for c in cells], dtype="<U1")
    if mode == "angle":
        key = (np.arctan2(ys - h / 2, (xs - w / 2) / 2) + math.pi) / math.tau
    elif mode == "diag":
        key = (xs + ys * 2.0) / (w + h * 2.0)
    else:
        key = xs / max(1, w)
    base = gradient(list(stops), max(2, h))[ys]

    def frame(t: float, p: float, width: int) -> Canvas:
        pw = panel.w + 3 if panel is not None else 0
        c = Canvas(min(width, w + pw + 1), max(h, panel.h if panel is not None else 0))
        r = p * 1.1
        fits = xs < c.w
        on = (key <= r) & fits
        off = ~(key <= r) & fits
        if ahead:
            c.ch[ys[off], xs[off]] = ahead
            c.fg[ys[off], xs[off]] = pack("#2a2e35")
        c.ch[ys[on], xs[on]] = chars[on]
        c.fg[ys[on], xs[on]] = np.where(key[on] > r - 0.06, pack(head), base[on])
        if panel is not None and p >= panel_from:
            k = int(panel.h * seg(p, panel_from, min(1.0, panel_from + 0.3)) + 0.999)
            part = Canvas(panel.w, k)
            part.ch, part.fg, part.bg, part.bold = panel.ch[:k], panel.fg[:k], panel.bg[:k], panel.bold[:k]
            c.paste(part, w + 3, 0)
        return c
    return frame


def nutrition_panel() -> Canvas:
    rows_ = [("Nutrition Facts", "", WHITE, True), ("Serving 1 cup (82 g)", "", GRAY, False), None,
             ("Calories", "20", WHITE, True), ("Total Fat 0.1 g", "0%", WHITE, False),
             ("Carbohydrate 4.8 g", "2%", WHITE, False), ("Fiber 2.5 g", "10%", WHITE, False),
             ("Vitamin K", "3%", WHITE, False), ("Love", "∞", RED, True)]
    W = 30
    c = Canvas(W, len(rows_) + 2)
    c.box(0, 0, W, len(rows_) + 2, WHITE, style="heavy")
    for i, row in enumerate(rows_):
        if row is None:
            c.put(1, 1 + i, "━" * (W - 2), WHITE)
            continue
        name, val, col, bold = row
        c.put(2, 1 + i, name, col, bold=bold)
        c.put(W - 2 - len(val), 1 + i, val, col, bold=bold)
    return c


def defrag():
    gw, gh = 48, 6
    r = random.Random(4)
    orig = np.array([r.choices([0, 1, 2], weights=[35, 35, 30])[0] for _ in range(gw * gh)])
    used = int((orig > 0).sum())
    target = np.where(np.arange(gw * gh) < used, 1, 0)

    def frame(t: float, p: float, width: int) -> Canvas:
        W = min(width, gw + 2)
        H = gh + 5
        c = Canvas(W, H)
        c.put(0, 0, spaced("FRAGMENTS"), WHITE, bold=True)
        q = smooth(seg(p, 0.05, 0.9))
        k = int(q * gw * gh)
        state = np.where(np.arange(gw * gh) < k, target, orig)
        look = {0: ("·", "#3a3f47"), 1: ("▓", PURPLE), 2: ("▒", WHITE)}
        for i, s in enumerate(state):
            y, x = divmod(i, gw)
            ch, col = look[int(s)]
            if i == k and q < 1:
                ch, col = "■", YELLOW
            c.put(x, 2 + y, ch, col)
        c.put(0, H - 2, "▓ used  ▒ fragmented  · free  ■ moving", GRAY)
        contiguous = int(100 * (0.37 + 0.63 * q))
        c.put(0, H - 1, f"Contiguous: {contiguous:3d}%", GREEN if contiguous >= 100 else WHITE, bold=contiguous >= 100)
        return c
    return frame


ERAS = [
    ("IBM 704 · FORTRAN", "#3b3020", "#efe3c2", [
        "C     PROGRAM EXECUTE(ME)                              CARD 0001",
        "      PRINT 10",
        "   10 FORMAT (10H{w})",
        "      STOP",
        "      END",
        " ▮ ▮▮  ▮   ▮▮ ▮  ▮▮▮ ▮  ▮ ▮▮  ▮ ▮ ▮▮  ▮  ▮▮ ▮ ▮   ▮▮ ▮  ▮",
        " 0000000000111111111122222222223333333333444444444455555555",
        " LINE PRINTER ► {w}"]),
    ("IBM 7090 · LISP 1.5", "#1e3a1e", "#e3f2da", [
        "EVALQUOTE OPERATOR AS OF 1.1.63",
        " EXECUTE ((ME))",
        "  FUNCTION   EVALQUOTE   HAS BEEN ENTERED, ARGUMENTS..",
        " EXECUTE",
        " ((ME))",
        "  END OF EVALQUOTE, VALUE IS ..",
        " {w}",
        "THE TIME (12/ 5 1963) HAS COME, THE WALRUS SAID, TO TALK OF MANY THINGS"]),
    ("DEC VT100 · C · Unix V7", "#e6e6e6", "#0a0a0a", [
        "$ cat execute.c",
        'main() { printf("{w}\\n"); }',
        "$ cc execute.c",
        "$ a.out",
        "{w}",
        "$ █"]),
    ("DEC VT220 · Pascal", "#33ff66", "#001a08", [
        "program Execute(output);",
        "begin",
        "  writeln('{w}')",
        "end.",
        "$ pc execute.p && ./a.out",
        "{w}"]),
    ("Commodore 64 · BASIC V2", "#a5a5ff", "#40318d", [
        "    **** COMMODORE 64 BASIC V2 ****",
        " 64K RAM SYSTEM  38911 BASIC BYTES FREE",
        "READY.",
        '10 PRINT "{w}"',
        "20 GOTO 10",
        "RUN",
        "{w}",
        "{w}",
        "BREAK IN 10"]),
    ("Amiga 1000 · AmigaDOS CLI", "#ffffff", "#0055aa", [
        "Copyright © 1985 Commodore-Amiga, Inc.",
        "All rights reserved.",
        "1> execute me",
        "{w}",
        "Software Failure.   Press left mouse button to continue.",
        "Guru Meditation #00000004.0000AAC0"]),
    ("DEC VT320 · C++", "#ffb000", "#1a0f00", [
        "#include <iostream>",
        "int main() {",
        '    std::cout << "{w}" << std::endl;',
        "}",
        "$ g++ execute.cpp && ./a.out",
        "{w}"]),
    ("DEC VT420 · Python 1.0", "#d8f3ff", "#0a1418", [
        "Python 1.0.0 (Jan 26 1994)",
        "Copyright 1991-1994 Stichting Mathematisch Centrum, Amsterdam",
        ">>> print '{w}'",
        "{w}",
        ">>> █"]),
    ("Ubuntu · Rust", "#ffffff", "#300a24", [
        f"{USER}@ubuntu:~$ cargo run --release",
        "   Compiling execute v0.1.0 (/home/me/execute)",
        "    Finished release [optimized] target(s) in 0.42s",
        "     Running `target/release/execute`",
        "{w}"]),
    ("IntelliJ IDEA · Kotlin", "#a9b7c6", "#2b2b2b", [
        "fun main() {",
        '    println("{w}")',
        "}",
        "▶ Run 'MainKt'",
        "{w}",
        "Process finished with exit code 137"]),
    ("Windows Terminal · PowerShell 7", "#eeedf0", "#012456", [
        "PowerShell 7.4.6",
        f"PS C:\\Users\\{USER}> Invoke-Execution -Target me",
        "{w}",
        f"PS C:\\Users\\{USER}> █"]),
    ("VS Code · WSL: thecity · Python 3.11", "#d4d4d4", "#1e1e1e", [
        " world_execute_me_v2.py ×",
        ">>> world.run_execution()",
        "──── TERMINAL ─────────────────────────────",
        f"{LOGIN}:~/world$ python -m world.execute",
        "[Console] {w}",
        "Process exited with code 137 (SIGKILL)"]),
]


def era_window(k: int, word: str, accent: str = RED):
    name, fg, bg, body = ERAS[k]

    def frame(t: float, p: float, width: int) -> list[str]:
        W = min(width - 1, 80)
        H = 11
        c = Canvas(W, H, bg=bg)
        bar_bg = mix(bg, fg, 0.25)
        c.fill(0, 0, W, 1, " ", bg=bar_bg)
        c.put(1, 0, f"{k + 1:02d}/12 · {name}", fg, bar_bg, bold=True)
        c.put(W - 9, 0, "─ □ ✕", fg, bar_bg)
        lines = [row.replace("{w}", word) for row in body][:H - 2]
        shown = max(1, int(len(lines) * min(1.0, p * 2.2) + 0.999))
        for i, row in enumerate(lines[:shown]):
            hit = word in row and row.strip() in (word, "[Console] " + word, "LINE PRINTER ► " + word)
            alarm = "Guru" in row or "exit code 137" in row
            c.put(2, 2 + i, row, accent if hit or alarm else fg, bg, bold=hit or alarm)
        return c.lines(trim=False)
    return frame


COUNT_CARDS = {"Eins": ("serif", "#ffd23f", "#2f3a14"), "dos": ("black", "#f3e6c4", "#0f3d1e"),
               "trois": ("serif", "#ff9db0", "#14204a"), "네": ("hangul", "#d9c2ff", "#4a1838"),
               "fem": ("latin", "#e6f0ff", "#3d4a5a"), "六": ("han", "#3fe0c0", "#4a2a14")}


def count_card(word: str, rows_: int = 8):
    kind, fg, bg = COUNT_CARDS.get(word, ("latin", WHITE, "#202020"))
    key = f"count{list(COUNT_CARDS).index(word)}" if word in COUNT_CARDS else "count"

    def frame(t: float, p: float, width: int) -> list[str]:
        return card(word, width, fg, bg, kind, cols=44, rows_=rows_, key=key)
    return frame


PROCS = [proc for proc in PROCESSES if proc[3] != "heart"]
KILL_ORDER = ["cat", "mom", "dad", "faust", "momoi", "trust", "hope", "love", "you"]


def htop(kills: list[float]):
    def frame(t: float, p: float, width: int) -> Canvas:
        W = min(width, 80)
        killed = KILL_ORDER[:sum(t >= k for k in kills)]
        recent = KILL_ORDER[len(killed) - 1] if killed and t - kills[len(killed) - 1] < 0.35 else None
        rows_ = [pr for pr in PROCS if pr[3] not in killed or pr[3] == recent]
        H = len(PROCS) + 5
        c = Canvas(W, H)
        load = 100 - len(killed) * 6
        bar = int(28 * load / 100)
        c.put(1, 0, "1 [", WHITE)
        c.put(4, 0, "|" * bar, GREEN if load < 70 else RED)
        c.put(33, 0, f"{load:5.1f}%]", WHITE)
        c.put(44, 0, f"Tasks: {len(rows_)}, 1 running", WHITE)
        c.put(44, 1, "Load average: 6.66 6.66 6.66", WHITE)
        c.fill(0, 2, W, 1, " ", bg=GREEN)
        c.put(0, 2, "  PID USER         CPU% MEM%  Command", "#000000", GREEN, bold=True)
        nxt = next((n for n in KILL_ORDER if n not in killed), None)
        for i, (pid, user, cmd, name) in enumerate(rows_):
            y = 3 + i
            cpu = (pid * 37 + int(t * 3)) % 97 / 10
            line = f"{pid:5d} {user:<12} {cpu:4.1f} {pid % 13 / 2:4.1f}  {cmd}"
            if name == recent:
                c.fill(0, y, W, 1, " ", bg="#5a0d14")
                c.put(0, y, line + "   KILLED", WHITE, "#5a0d14", bold=True)
            elif name == nxt:
                c.fill(0, y, W, 1, " ", bg=CYAN)
                c.put(0, y, line, "#000000", CYAN)
            else:
                c.put(0, y, line, {"me": ME_COLOR, "you": YOU_COLOR, "world": YELLOW}.get(name, WHITE))
        keys = [("F1", "Help"), ("F5", "Tree"), ("F6", "Sort"), ("F9", "Kill"), ("F10", "Quit")]
        x = 0
        for k, label in keys:
            c.put(x, H - 1, k, WHITE)
            c.put(x + len(k), H - 1, f"{label:<6}", "#000000", TEAL)
            x += len(k) + 7
        return c
    return frame
