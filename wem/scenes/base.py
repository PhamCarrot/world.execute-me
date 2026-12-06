from __future__ import annotations

import hashlib
from collections.abc import Callable
from pathlib import Path

from ..engine import Timeline
from ..fx import decode, typed
from ..story import GREEN, RED, WHITE, YELLOW

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def asset(name: str) -> list[str]:
    return (ASSETS / f"{name}.txt").read_text(encoding="utf-8-sig").splitlines()


SCENES: list[Callable] = []


OPENING: list[Callable] = []


def scene(fn: Callable | None = None, *, opening: bool = False):
    def register(f: Callable) -> Callable:
        (OPENING if opening else SCENES).append(f)
        return f
    return register(fn) if fn else register


def py(tl: Timeline, t: float, command: str, dur: float = 0.2, color=YELLOW, bold: bool = False) -> float:
    return decode(tl, t, command, dur, color, prefix=">>> ", prefix_color=WHITE, bold=bold)


def sh(tl: Timeline, t: float, command: str, dur: float = 0.25, root: bool = False) -> float:
    return typed(tl, t, command, dur, WHITE, prefix="# " if root else "$ ", prefix_color=RED if root else GREEN)


def short_hash(*key) -> str:
    return hashlib.sha1(repr(key).encode()).hexdigest()[:10]
