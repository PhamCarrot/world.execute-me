from __future__ import annotations

import random


NOISE = "!<>-_\\/[]{}=+*^?#%&@$01"


def rng(*key) -> random.Random:
    return random.Random(hash(key))


def mojibake(text: str) -> str:
    return "".join("¿" if 0x80 <= ord(c) < 0xA0 else c for c in text.encode("utf-8").decode("latin-1"))


ZALGO = [chr(c) for c in range(0x300, 0x36F)]


def zalgo(text: str, amount: float, seed=0) -> str:
    r = rng("zalgo", seed, text)
    out = []
    for ch in text:
        out.append(ch)
        if ch != " ":
            out.extend(r.choice(ZALGO) for _ in range(int(r.random() * 4 * amount)))
    return "".join(out)


def hexdump(data: bytes, addr: int = 0, mark: set[int] | None = None) -> list[str]:
    out = []
    for off in range(0, len(data), 16):
        chunk = data[off:off + 16]
        cells = []
        for i in range(0, 16, 2):
            pair = ""
            for j in (i, i + 1):
                if j < len(chunk):
                    hx = f"{chunk[j]:02x}"
                    pair += f"[bold red]{hx}[/]" if mark and off + j in mark else hx
                else:
                    pair += "  "
            cells.append(pair)
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        out.append(f"[dim]{addr + off:08x}:[/] " + " ".join(cells) + "  " + escape_markup(text))
    return out


def escape_markup(text: str) -> str:
    from rich.markup import escape

    return escape(text)


def pytb(frames: list[tuple[str, int, str, str]], exc: str, msg: str, caret: str = "", notes: tuple[str, ...] = (),
         repeated: int = 0) -> list[str]:
    out = ["[bold]Traceback (most recent call last):[/]"]
    for k, (file, no, func, src) in enumerate(frames):
        out.append(f'  File "[magenta]{file}[/]", line [magenta]{no}[/], in [magenta]{escape_markup(func)}[/]')
        out.append(f"    {escape_markup(src)}")
        if caret and k == len(frames) - 1:
            out.append(f"    [bold red]{caret}[/]")
        if repeated and k == len(frames) - 1:
            out.append(f"  [dim]\\[Previous line repeated {repeated} more times][/]")
    out.append(f"[bold red]{exc}[/]: [red]{escape_markup(msg)}[/]")
    out += list(notes)
    return out
