from __future__ import annotations

from collections.abc import Callable

from ..engine import Timeline
from ..fx import huge, lyric
from ..song import Song
from ..story import YELLOW
from . import act0_opening, act1_boot, act2_geometry, act3_senses, act4_loss, act5_execution, act6_love, act7_end
from .base import OPENING, SCENES

__all__ = ["build", "intro", "welcome", "act0_opening", "act1_boot", "act2_geometry", "act3_senses", "act4_loss",
           "act5_execution", "act6_love", "act7_end"]

def welcome(tl: Timeline) -> float:
    return OPENING[0](tl, 0.0)


def intro(tl: Timeline) -> float:
    t = 0.0
    for fn in OPENING[1:]:
        t = fn(tl, t)
    return t


def emphasized(tl: Timeline, song: Song, n: int) -> float:
    words = song.text(n).split()
    k = next(i for i in range(len(words)) if all(w.upper() == w and any(c.isalpha() for c in w) for w in words[i:]))
    head, tail = " ".join(words[:k]), " ".join(words[k:])
    end = lyric(tl, song.at(n), head, max(0.25, 0.034 * len(head)), song.color(n))
    return huge(tl, end, tail, YELLOW, dur=0.35)


def lyric_duration(song: Song, n: int) -> float:
    gap = song.end(n) - song.at(n)
    return min(max(0.3, 0.034 * len(song.text(n))), 0.55 * gap)


LYRIC_STYLE: dict[int, Callable[[Timeline, Song, int], float]] = {
    4: emphasized,
    20: lambda tl, s, n: lyric(tl, s.at(n), s.text(n), lyric_duration(s, n), s.color(n), ghost=True),
}


def build(song: Song) -> Timeline:
    tl = Timeline()
    for n in range(1, len(song.cues) + 1):
        style = LYRIC_STYLE.get(n)
        song.typed[n] = (style(tl, song, n) if style else
                         lyric(tl, song.at(n), song.text(n), lyric_duration(song, n), song.color(n)))
        if song.cues[n - 1].get("clear"):
            tl.clear(song.at(n))
    for fn in SCENES:
        fn(tl, song)
    return tl


