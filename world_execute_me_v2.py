from __future__ import annotations

import argparse
import math
import os
import shutil
import sys
from pathlib import Path

try:
    import numpy  # noqa: F401
    import PIL  # noqa: F401
    import rich  # noqa: F401
except ImportError as missing:
    sys.exit(f"Thiếu thư viện '{missing.name}' cho {sys.executable} (Python {sys.version.split()[0]}).\n"
             f"Cài bằng: \"{sys.executable}\" -m pip install -r requirements.txt")

from wem.engine import CAPS, AudioClock, Screen, SilentClock, Timeline, perform
from wem.scenes import build, intro, welcome
from wem.song import Song
from wem.story import LOGIN

ROOT = Path(__file__).resolve().parent
LYRICS = ROOT / "lyrics.en.json"
AUDIO = ROOT / "world.execute(me).m4a"
TRIGGER = "run world.exec"
PROMPT = f"\x1b[1;32m{LOGIN}\x1b[0m:\x1b[1;34m~/world\x1b[0m$ "




def show_welcome(screen: Screen, speed: float) -> None:
    tl = Timeline()
    welcome(tl)
    perform(tl, SilentClock(speed), screen)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not LYRICS.is_file():
        sys.exit(f"Missing {LYRICS.name}: put the timed lyrics file next to {Path(__file__).name}.")
    song = Song(LYRICS)
    parser = argparse.ArgumentParser()
    parser.add_argument("--fast", action="store_true", help="silent preview at 25x speed")
    parser.add_argument("--speed", type=float, default=1.0, help="song and animation speed multiplier")
    parser.add_argument("--no-audio", action="store_true", help="run the same timeline silently")
    parser.add_argument("--trigger", action="store_true", help=f"skip the '{TRIGGER}' prompt")
    parser.add_argument("--fps", type=float, default=30.0, help="redraw rate of animations (default 30)")
    parser.add_argument("--no-sixel", action="store_true", help="draw big words as double-height text, no images")
    parser.add_argument("--list", action="store_true", help="list the lyric cues with their times and exit")
    args = parser.parse_args()
    if args.list:
        for n, cue in enumerate(song.cues, 1):
            m, sec = divmod(cue["at"], 60)
            print(f"C{n:02d}  {int(m):02d}:{sec:06.3f}  {cue['text']}")
        return 0
    if not math.isfinite(args.speed) or args.speed <= 0 or args.fps <= 0:
        parser.error("--speed and --fps must be positive")
    speed = 25.0 if args.fast else args.speed
    tl = build(song)
    screen = Screen()
    wt = "1" if os.environ.get("WT_SESSION") else "0"
    CAPS["sixel"] = screen.tty and not args.no_sixel and os.environ.get("WEM_SIXEL", wt) == "1"
    clock = None
    try:
        screen.begin()
        width = screen.size()[0]
        for clip in tl.clips:
            clip.render(clip.dur, width)
        show_welcome(screen, speed)
        if not args.trigger:
            screen.cursor(True)
            if input(PROMPT if screen.tty else "> ").strip() != TRIGGER:
                return 0
            screen.cursor(False)
        opening = Timeline()
        perform(opening, SilentClock(speed), screen, end=intro(opening))
        player = shutil.which("ffplay")
        if not (args.no_audio or args.fast):
            if player and AUDIO.is_file():
                clock = AudioClock(player, str(AUDIO), speed)
                if not clock.ready():
                    print(f"[Audio] {clock.error or 'FFplay did not start'}. Continuing silently.", file=sys.stderr)
                    clock.close()
                    clock = None
            else:
                print("[Audio] Missing soundtrack or ffplay on PATH. Continuing silently.", file=sys.stderr)
        clock = clock or SilentClock(speed)
        perform(tl, clock, screen, end=max(song.duration, max(c.end for c in tl.clips)), fps=args.fps)
    except (KeyboardInterrupt, EOFError):
        return 130
    except OSError as error:
        if screen.tty or error.errno not in (32, 22):
            raise
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    finally:
        if clock is not None:
            clock.close()
        screen.end()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
