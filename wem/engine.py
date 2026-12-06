from __future__ import annotations

import math
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

Render = Callable[[float, int], list[str]]
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b#[3-6]")
SYNC_ON, SYNC_OFF = "\x1b[?2026h", "\x1b[?2026l"
DHL_TOP, DHL_BOTTOM, SWL = "\x1b#3", "\x1b#4", "\x1b#5"
IMAGE_RE = re.compile(r"\x1b_wem;(\w+);(\d+);(\d+)\x1b\\")
IMAGES: dict[str, str] = {}
CAPS = {"sixel": False}


def image_block(key: str, payload: str, rows: int, col: int, alt: str) -> list[str]:
    IMAGES[key] = payload
    return [f"\x1b_wem;{key};{rows + 1};{col}\x1b\\{alt}"] + [""] * rows


def plain(lines: list[str]) -> list[str]:
    out, skip = [], 0
    for line in lines:
        if skip:
            skip -= 1
            continue
        if line.startswith(DHL_BOTTOM):
            continue
        if m := IMAGE_RE.match(line):
            skip = int(m[2]) - 1
            line = line[m.end():]
        out.append(ANSI_RE.sub("", line).rstrip())
    return out


@dataclass(eq=False)
class Clip:
    start: float
    dur: float
    render: Render
    keep: bool = True
    seq: int = 0

    @property
    def end(self) -> float:
        return self.start + self.dur

    def frame(self, now: float, width: int) -> list[str]:
        return self.render(min(max(0.0, now - self.start), self.dur), width)


class Timeline:
    def __init__(self) -> None:
        self.clips: list[Clip] = []
        self.clears: list[float] = []

    def add(self, start: float, dur: float, render: Render, keep: bool = True) -> float:
        self.clips.append(Clip(start, max(0.0, dur), render, keep, len(self.clips)))
        return start + max(0.0, dur)

    def clear(self, at: float) -> None:
        self.clears.append(at)


class Screen:

    def __init__(self) -> None:
        self.out = sys.stdout
        self.tty = self.out.isatty()
        self.live: list[str] = []

    def size(self) -> tuple[int, int]:
        cols, rows = shutil.get_terminal_size((100, 32))
        return max(30, cols - 1), max(12, rows)

    def draw(self, commit: list[str], live: list[str]) -> None:
        if not self.tty:
            if commit:
                self.out.write("".join(line + "\n" for line in plain(commit)))
                self.out.flush()
            return
        if not commit and live == self.live:
            return
        buf = [SYNC_ON]
        if self.live:
            buf.append("\r" + (f"\x1b[{len(self.live) - 1}A" if len(self.live) > 1 else ""))
        self.emit(buf, commit, True)
        self.emit(buf, live, False)
        buf.append("\x1b[J" + SYNC_OFF)
        self.out.write("".join(buf))
        self.out.flush()
        self.live = list(live)

    @staticmethod
    def emit(buf: list[str], lines: list[str], last_newline: bool) -> None:
        i, n = 0, len(lines)
        while i < n:
            line = lines[i]
            m = IMAGE_RE.match(line)
            if m and (not CAPS["sixel"] or m[1] not in IMAGES or int(m[2]) > n - i):
                line, m = line[m.end():], None
            if m:
                k, col = int(m[2]), int(m[3])
                buf.append(SWL + "\x1b[0m\x1b[K" + ("\n" + SWL + "\x1b[K") * (k - 1))
                buf.append((f"\x1b[{k - 1}A" if k > 1 else "") + "\r" + (f"\x1b[{col}C" if col else ""))
                buf.append("\x1b7" + IMAGES[m[1]] + "\x1b8" + (f"\x1b[{k - 1}B" if k > 1 else "") + "\r")
                i += k
            else:
                head = "" if line.startswith((DHL_TOP, DHL_BOTTOM)) else SWL
                buf.append(head + line + "\x1b[0m\x1b[K")
                i += 1
            if i < n or last_newline:
                buf.append("\n")

    def clear(self) -> None:
        if self.tty:
            self.out.write("\x1b[H\x1b[2J\x1b[H")
            self.out.flush()
        self.live = []

    def cursor(self, visible: bool) -> None:
        if self.tty:
            self.out.write("\x1b[?25h" if visible else "\x1b[?25l")
            self.out.flush()

    def begin(self) -> None:
        if self.tty and os.name == "nt":
            os.system("")
        self.cursor(False)

    def end(self) -> None:
        if self.tty:
            self.draw(self.live, [])
            self.out.write("\x1b[0m")
        self.cursor(True)


class SilentClock:
    def __init__(self, speed: float = 1.0) -> None:
        self.speed = speed
        self.origin = time.perf_counter()

    def now(self) -> float:
        return (time.perf_counter() - self.origin) * self.speed

    def close(self) -> None:
        pass


class AudioClock:

    STAT = re.compile(rb"^\s*(-?\d+\.\d+) M-A:")

    def __init__(self, player: str, source: str, speed: float = 1.0) -> None:
        self.speed = speed
        self.position: float | None = None
        self.stamp = 0.0
        self.last = 0.0
        self.finished = False
        self.error: str | None = None
        args = [player, "-hide_banner", "-loglevel", "info", "-stats", "-nodisp", "-vn", "-autoexit",
                "-sync", "audio"]
        if speed != 1:
            count = max(1, math.ceil(abs(math.log2(speed))))
            args += ["-af", ",".join([f"atempo={speed ** (1 / count):.12g}"] * count)]
        args.append(source)
        self.process = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                        stderr=subprocess.PIPE,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        tail, diagnostic = b"", b""
        assert self.process.stderr is not None
        while chunk := self.process.stderr.read1(4096):
            records = (tail + chunk).replace(b"\n", b"\r").split(b"\r")
            tail = records.pop()
            for record in records:
                if match := self.STAT.match(record):
                    self.position = float(match[1]) * self.speed
                    self.stamp = time.perf_counter()
                elif record.strip() and b"M-A:" not in record:
                    diagnostic = record.strip()
        if self.process.wait() and self.position is None:
            self.error = diagnostic.decode(errors="replace") or "FFplay exited"
        self.finished = True

    def ready(self, timeout: float = 5.0) -> bool:
        limit = time.perf_counter() + timeout
        while self.position is None and not self.finished and time.perf_counter() < limit:
            time.sleep(0.02)
        return self.position is not None

    def now(self) -> float:
        if self.position is None:
            return 0.0
        elapsed = time.perf_counter() - self.stamp
        drift = elapsed if self.finished else min(0.25, elapsed)
        self.last = max(self.last, self.position + drift * self.speed)
        return self.last

    def close(self) -> None:
        if self.process.poll() is None:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.process.pid)],
                               capture_output=True, check=False)
            else:
                self.process.terminate()
            self.process.wait()


def perform(tl: Timeline, clock, screen: Screen, *, end: float | None = None, fps: float = 30.0) -> None:
    clips = sorted(tl.clips, key=lambda c: (c.start, c.seq))
    clears = sorted(t for t in tl.clears if t > 0)
    stop = end if end is not None else max([c.end for c in clips] + clears + [0.0])
    pending: list[Clip] = []
    i = ci = 0
    period = 1.0 / fps
    tick = time.perf_counter()
    while True:
        now = clock.now()
        width, rows = screen.size()
        commit: list[str] = []
        while True:
            next_clip = clips[i].start if i < len(clips) else math.inf
            next_clear = clears[ci] if ci < len(clears) else math.inf
            if min(next_clip, next_clear) > now:
                break
            if next_clear <= next_clip:
                for clip in pending:
                    if clip.keep:
                        commit += clip.frame(next_clear, width)
                pending.clear()
                screen.draw(commit, [])
                commit = []
                screen.clear()
                ci += 1
            else:
                pending.append(clips[i])
                i += 1
        pending = [c for c in pending if c.keep or now < c.end]
        while pending and now >= pending[0].end:
            clip = pending.pop(0)
            commit += clip.frame(now, width)
        frames = [c.frame(now, width) for c in pending]
        budget = rows - 2
        total = sum(map(len, frames))
        for k, clip in enumerate(pending):
            if total > budget and not clip.keep and len(frames[k]) > 1:
                cut = min(len(frames[k]) - 1, total - budget)
                frames[k] = frames[k][:-cut]
                total -= cut
        while pending and total > budget:
            clip, frame = pending.pop(0), frames.pop(0)
            total -= len(frame)
            if clip.keep:
                commit += clip.render(clip.dur, width)
        screen.draw(commit, [line for frame in frames for line in frame][-budget:] if frames else [])
        if (i >= len(clips) and not pending and ci >= len(clears) and now >= stop):
            break
        tick += period
        delay = tick - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
        else:
            tick = time.perf_counter()
