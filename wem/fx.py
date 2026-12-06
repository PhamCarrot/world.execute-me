from __future__ import annotations

import shutil
from collections.abc import Callable, Iterable
from functools import lru_cache

from rich.syntax import Syntax
from rich.text import Text

from .bigtext import double
from .engine import DHL_BOTTOM, DHL_TOP
from .canvas import Canvas, clip_cells, pack, paint, rich_lines, sgr, wrap_cells
from .engine import Timeline
from .story import CYAN, DIM, DIM_GREEN, GRAY, GREEN, MAGENTA, RED, TEAL, WHITE, YELLOW
from .text import NOISE, mojibake, rng, zalgo


Frame = Callable[[float, float, int], "list[str] | Canvas"]


def rows() -> int:
    return shutil.get_terminal_size((100, 32)).lines


def art_rows(cap: int = 26, reserve: int = 9) -> int:
    return max(8, min(cap, rows() - reserve))


def lines_of(text: str, color=None, width: int = 80, indent: int = 0, bold: bool = False) -> list[str]:
    return [paint(line, color, bold=bold) for line in wrap_cells(text, width, indent)]


def say(tl: Timeline, at: float, text: str, color=WHITE, bold: bool = False, prefix: str = "",
        prefix_color=None) -> float:
    def render(_t: float, width: int) -> list[str]:
        out = lines_of(prefix + text, color, width, len(prefix), bold)
        if prefix and prefix_color:
            first = wrap_cells(prefix + text, width, len(prefix))[0]
            out[0] = paint(prefix, prefix_color, bold=True) + paint(first[len(prefix):], color, bold=bold)
        return out
    return tl.add(at, 0, render)


def markup(tl: Timeline, at: float, source: str | Iterable[str], dur: float = 0.0, keep: bool = True) -> float:
    rows_ = [source] if isinstance(source, str) else list(source)
    return block(tl, at, [Text.from_markup(r) for r in rows_], dur, keep)


def block(tl: Timeline, at: float, renderables, dur: float = 0.0, keep: bool = True) -> float:
    items = renderables if isinstance(renderables, list) else [renderables]

    @lru_cache(maxsize=8)
    def full(width: int) -> tuple[str, ...]:
        out: list[str] = []
        for item in items:
            out += rich_lines(item, width)
        return tuple(out)

    def render(t: float, width: int) -> list[str]:
        lines = full(width)
        if dur <= 0:
            return list(lines)
        return list(lines[:max(1, round(len(lines) * min(1.0, t / dur)))])
    return tl.add(at, dur, render, keep)


def code(tl: Timeline, at: float, source: str, dur: float = 0.6, lang: str = "rust", numbers: bool = False,
         first: int = 1, keep: bool = True) -> float:
    syntax = Syntax(source.strip("\n"), lang, theme="monokai", background_color="default",
                    line_numbers=numbers, start_line=first, word_wrap=False, indent_guides=False)
    return block(tl, at, syntax, dur, keep)


def log(tl: Timeline, at: float, items: Iterable, step: float = 0.12) -> float:
    t = at
    for item in items:
        if isinstance(item, tuple):
            say(tl, t, item[0], item[1])
        else:
            markup(tl, t, item)
        t += step
    return t


def typed(tl: Timeline, at: float, text: str, dur: float, color=GREEN, prefix: str = "", prefix_color=None,
          cursor: bool = True, bold: bool = False, keep: bool = True, ghost: bool = False) -> float:
    def render(t: float, width: int) -> list[str]:
        n = len(text) if dur <= 0 else min(len(text), int(len(text) * t / dur + 0.999 * (t >= dur)))
        shown = text[:n]
        rows_ = wrap_cells(prefix + shown, width - 1, len(prefix))
        out = [paint(r, color, bold=bold) for r in rows_]
        if prefix_color:
            out[0] = paint(prefix, prefix_color, bold=True) + paint(rows_[0][len(prefix):], color, bold=bold)
        if cursor and t < dur:
            out[-1] += paint("█", color)
        if ghost:
            out = [line for pair in zip(out, (paint(" " + r, "#3d4a3d") for r in rows_)) for line in pair]
        return out
    return tl.add(at, dur, render, keep)


def decode(tl: Timeline, at: float, text: str, dur: float, color=YELLOW, prefix: str = "", prefix_color=None,
           noise_color=DIM, keep: bool = True, bold: bool = False) -> float:
    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        r = rng(text, int(t * 24))
        locked = int(len(text) * min(1.0, p * 1.15))
        head = text[:locked]
        tail = "".join(c if c == " " else r.choice(NOISE) for c in text[locked:])
        head_line = clip_cells(prefix + head + tail, width - 1)
        cut = len(prefix) + len(head)
        out = (paint(prefix, prefix_color or color, bold=True) + paint(head_line[len(prefix):cut], color, bold=bold)
               + paint(head_line[cut:], noise_color))
        return [out]
    return tl.add(at, dur, render, keep)


def shuffle(tl: Timeline, at: float, text: str, dur: float, color=YELLOW, prefix: str = "", prefix_color=None,
            keep: bool = True, mojibake: bool = False) -> float:
    accented = "".join(c + ("\u0301" if i % 3 == 1 and c.isalpha() else "") for i, c in enumerate(text))
    broken = accented.encode("utf-8").decode("latin-1").replace("\x81", "\\x81")

    def render(t: float, width: int) -> list[str]:
        letters = list(text)
        if mojibake and 0.62 * dur <= t < 0.82 * dur:
            letters = list(broken)
        elif t < dur:
            rng(text, int(t * 20)).shuffle(letters)
        body = clip_cells(prefix + "".join(letters), width - 1)
        return [paint(prefix, prefix_color or color, bold=True) + paint(body[len(prefix):], color)]
    return tl.add(at, dur, render, keep)


def lyric(tl: Timeline, at: float, text: str, dur: float, color=GREEN, ghost: bool = False) -> float:
    return typed(tl, at, text, dur, color, prefix="[Console] ", ghost=ghost)


def bar(tl: Timeline, at: float, dur: float, label: str, color=GREEN, phrases: tuple[str, ...] = (),
        size: int = 40, done: str | None = None, fill: str = "█", empty: str = "░", ease=None,
        glitch: bool = False) -> float:
    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        if ease:
            p = ease(p)
        n = max(8, min(size, width - len(label) - 24))
        k = round(n * p)
        name = label
        if phrases and t < dur:
            name = phrases[min(len(phrases) - 1, int(p * len(phrases)))]
        if glitch and t < dur:
            r = rng(label, int(t * 15))
            name = "".join(r.choice(NOISE) if r.random() < 0.3 else c for c in name)
        if t >= dur and done:
            return [paint(done, color, bold=True)]
        line = f"{name} [" + fill * k + empty * (n - k) + f"] {round(p * 100):3d}%"
        return [paint(clip_cells(line, width - 1), color)]
    return tl.add(at, dur, render)


def anim(tl: Timeline, at: float, dur: float, frame: Frame, keep: bool = True) -> float:
    def render(t: float, width: int) -> list[str]:
        out = frame(t, 1.0 if dur <= 0 else min(1.0, t / dur), width)
        return out.lines() if isinstance(out, Canvas) else out
    return tl.add(at, dur, render, keep)


def wall(tl: Timeline, at: float, dur: float, word: str, fg=CYAN, bg=WHITE, height: int | None = None,
         jitter: bool = True) -> float:
    def render(t: float, width: int) -> list[str]:
        h = height or max(6, rows() - 6)
        c = Canvas(width, h, bg=bg)
        unit = word + "  "
        r = rng(word, int(t * 30))
        for y in range(h):
            shift = (y * 3 + (r.randrange(4) if jitter else 0)) % len(unit)
            c.put(0, y, (unit * (width // len(unit) + 3))[shift:shift + width], fg, bg, bold=True)
        return c.lines(trim=False)
    return tl.add(at, dur, render, keep=False)


def glitch_band(tl: Timeline, at: float, dur: float, colors=(RED, TEAL), height: int = 6) -> float:
    def render(t: float, width: int) -> list[str]:
        c = Canvas(width, height)
        r = rng("band", int(t * 20))
        for _ in range(5):
            w = r.randrange(6, max(8, width // 2))
            x = r.randrange(0, max(1, width - w))
            y = r.randrange(0, height)
            hh = r.randrange(1, 3)
            col = r.choice(colors)
            c.fill(x, y, w, hh, " ", bg=col)
            if r.random() < 0.5:
                c.put(x + 1, y, "".join(r.choice(NOISE) for _ in range(max(1, w - 2))), "#000000", col)
        return c.lines(trim=False)
    return tl.add(at, dur, render, keep=False)


def states(tl: Timeline, at: float, frames: list, keep: bool = True) -> float:
    items = [([f] if isinstance(f, str) else list(f), d) for f, d in frames]
    ends, total = [], 0.0
    for _, d in items:
        total += d
        ends.append(total)

    @lru_cache(maxsize=64)
    def frame(k: int, width: int) -> tuple[str, ...]:
        out: list[str] = []
        for line in items[k][0]:
            out += rich_lines(Text.from_markup(line), width)
        return tuple(out)

    def render(t: float, width: int) -> list[str]:
        k = next((i for i, e in enumerate(ends) if t < e), len(items) - 1)
        return list(frame(k, width))
    return tl.add(at, total, render, keep)


def stream(tl: Timeline, at: float, dur: float, lines: list[str], window: int | None = None, accel: float = 1.6,
           footer: Callable[[float, float], list[str]] | None = None, keep: bool = True) -> float:
    @lru_cache(maxsize=2048)
    def line(k: int, width: int) -> str:
        return rich_lines(Text.from_markup(lines[k]), width)[0]

    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        n = max(1, round(len(lines) * p ** accel))
        win = window or max(6, rows() - 12)
        out = [line(k, width) for k in range(max(0, n - win), n)]
        if footer:
            for row in footer(t, p):
                out += rich_lines(Text.from_markup(row), width)
        return out
    return tl.add(at, dur, render, keep)


def keys(tl: Timeline, at: float, prompt: str, script: str, cps: float = 24, color=WHITE, prompt_color=GREEN) -> float:
    dur = len(script) / cps

    def render(t: float, width: int) -> list[str]:
        shown = ""
        for ch in script[:int(len(script) * min(1.0, t / dur)) if dur else len(script)]:
            shown = shown[:-1] if ch == "\b" else shown + ch
        body = clip_cells(prompt + shown, width - 2)
        return [paint(prompt, prompt_color, bold=True) + paint(body[len(prompt):], color)
                + (paint("█", color) if t < dur else "")]
    return tl.add(at, dur, render)


def huge(tl: Timeline, at: float, text: str, color=YELLOW, dur: float = 0.35, center: bool = False,
         keep: bool = True) -> float:
    def render(t: float, width: int) -> list[str]:
        n = len(text) if dur <= 0 or t >= dur else int(len(text) * t / dur)
        return double(text[:n] + ("█" if t < dur else ""), width, color, center=center)
    return tl.add(at, dur, render, keep)


def desync(tl: Timeline, at: float, dur: float, source: list[str], height: int = 14, keep: bool = False) -> float:
    import math

    leaks = ("^[[38;2;255;59;59m", "^[[2J", "^[[?25l", "^[#3", "^[[0m", "^[[K")

    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        r = rng("desync", int(t * 20))
        roll = int(t * (8 + 40 * p * p))
        out, prev = [], ""
        for y in range(height):
            k = (y + roll) % (len(source) + 2)
            if k >= len(source):
                out.append(paint("▀" * (width - 1), "#2a2e35"))
                continue
            text = prev if prev and r.random() < 0.06 + 0.25 * p else source[k]
            prev = text
            if r.random() < 0.2 + 0.6 * p:
                text = mojibake(text)
            if r.random() < 0.1 + 0.4 * p:
                i = r.randrange(0, max(1, len(text)))
                text = text[:i] + r.choice(leaks) + text[i:]
            shift = int((3 + 20 * p) * math.sin(y * 0.8 + t * 13))
            text = " " * shift + text if shift > 0 else text[-shift:]
            if r.random() < 0.05 + 0.2 * p:
                out.append(paint(clip_cells(text, width - 1).ljust(width - 1), "#000000", GREEN))
            else:
                out.append(paint(clip_cells(text, width - 1), GREEN if r.random() > 0.25 else DIM_GREEN))
        return out
    return tl.add(at, dur, render, keep)


def corrupt(tl: Timeline, at: float, dur: float, source: list[str], start: float = 0.15, color=GRAY,
            keep: bool = True) -> float:
    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        level = max(0.0, (p - start) / (1 - start))
        r = rng("corrupt", int(t * 15))
        cursor = (r.randrange(len(source)), r.randrange(8, 60)) if t < dur else None
        out = []
        for y, row in enumerate(source):
            chars = [c if c == " " or r.random() > level * 0.55 else r.choice(NOISE + "░▒▓") for c in row]
            if cursor and cursor[0] == y and cursor[1] < len(chars):
                chars[cursor[1]] = "█"
            shift = int(r.random() * 6 * level) if r.random() < level else 0
            text = clip_cells(" " * shift + "".join(chars), width - 1)
            out.append(paint(text, color if r.random() > level * 0.3 else RED))
        return out
    return tl.add(at, dur, render, keep)


def storm(tl: Timeline, at: float, dur: float, height: int = 12, keep: bool = False, words=("LOVE", "you", "ERROR",
          "SIGSEGV", "0xdeadbeef", "world.execute(me)", "NaN", "undefined")) -> float:
    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        r = rng("storm", int(t * 18))
        out = []
        for y in range(height):
            kind = r.random()
            if kind < 0.12 + 0.2 * p:
                out.append(paint(" " * width, None, "#b00020" if r.random() < 0.5 else "#d8d8d8"))
                continue
            n = r.randrange(width // 3, width - 1)
            body = "".join(r.choice(NOISE + "░▒▓█▀▄") for _ in range(n))
            if r.random() < 0.5:
                w = r.choice(words)
                k = r.randrange(0, max(1, n - len(w)))
                body = body[:k] + w + body[k + len(w):]
            text = zalgo(body[:width - 2], p, (y, int(t * 18)))
            out.append(paint(text, r.choice([RED, WHITE, CYAN, GRAY, MAGENTA])))
        return out
    return tl.add(at, dur, render, keep)


def strike(tl: Timeline, at: float, dur: float, word: str, fg=WHITE, bg="#0b1f6b", mark=RED) -> float:
    def render(t: float, width: int) -> list[str]:
        p = 1.0 if dur <= 0 else min(1.0, t / dur)
        shown = word[:int(len(word) * min(1.0, p / 0.45) + 0.999)]
        k = int(len(word) * max(0.0, min(1.0, (p - 0.5) / 0.35)))
        half = len(word) + 4
        col = max(0, (width // 2 - half) // 2)
        struck = sgr(pack(mark), pack(bg), True) + "[9m" + shown[:k] + "[0m" if k else ""
        inner = (paint("  ", None, bg) + struck + paint(shown[k:], fg, bg, bold=True)
                 + paint(" " * (half - 2 - len(shown)), None, bg))
        band = " " * (col * 2) + paint(" " * (half * 2), None, bg)
        return [band, DHL_TOP + " " * col + inner, DHL_BOTTOM + " " * col + inner, band]
    return tl.add(at, dur, render)
