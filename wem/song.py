from __future__ import annotations

import json
import math
from pathlib import Path

from .story import GREEN, RED


class Song:
    def __init__(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        self.duration = float(data["duration_seconds"])
        self.cues = data["cues"]
        self.starts = sorted({c["at"] for c in self.cues}) + [self.duration]
        self.typed: dict[int, float] = {}

    def at(self, n: int) -> float:
        return self.cues[n - 1]["at"]

    def end(self, n: int) -> float:
        cue = self.cues[n - 1]
        nxt = next(s for s in self.starts if s > cue["at"])
        return min(cue.get("until", math.inf), nxt)

    def text(self, n: int) -> str:
        return self.cues[n - 1]["text"]

    def color(self, n: int) -> str:
        return RED if self.cues[n - 1].get("color") == "red" else GREEN

    def after(self, n: int, pad: float = 0.05) -> float:
        return self.typed[n] + pad

class Beat:
    SPAWN_END = 25.0
    GLOBE, GLOBE_END = 25.1, 29.65
    CUBE_END = 34.15
    CIRCLE = 34.35
    SINE, SINE_END = 38.0, 40.8
    POOL_END = 64.8
    EGGPLANT_END = 77.7
    TOMATO_END = 79.35
    CRON_END = 95.7
    VOID_END = 103.5
    COMPLETE_END = 110.4
    CONNECTION_LOST = 118.22
    DEFRAG_END = 123.7
    STORM_END = 147.0
    COUNT, COUNT_STEP, SIGKILL = 159.25, 0.42, 161.7
    KILLS = (163.5, 164.15, 164.8, 165.45, 166.2, 166.9, 167.6, 168.4, 169.2)
    HTOP_END = 169.95
    TRAPPED = 176.7
    TRAINING_END = 181.05
    PLOT_END = 188.4
    RECURSION_ERROR = 192.35
    OUTRO, OUTRO_END = 193.2, 197.5
    BROKEN_WORLD, BROKEN_WORLD_END = 197.7, 205.9
