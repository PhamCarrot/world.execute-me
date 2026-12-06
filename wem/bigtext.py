from __future__ import annotations

from functools import lru_cache

from .canvas import clip_cells, paint
from .engine import CAPS, DHL_BOTTOM, DHL_TOP, image_block
from .story import YELLOW


def double(text: str, width: int, color=YELLOW, bg=None, bold: bool = True, center: bool = False,
           fill: bool = False) -> list[str]:
    half = max(1, width // 2 - 1)
    body = clip_cells(text, half)
    if center:
        body = " " * max(0, (half - len(body)) // 2) + body
    if fill:
        body = body.ljust(half)
    line = paint(body, color, bg, bold=bold)
    return [DHL_TOP + line, DHL_BOTTOM + line]


def sixel(mask, fg: str, bg: str) -> str:
    import numpy as np

    from .canvas import hexrgb

    h, w = mask.shape
    pad = (-h) % 6
    m = np.vstack([mask, np.zeros((pad, w), bool)]).astype(np.uint8)
    valid = np.vstack([np.ones((h, w), np.uint8), np.zeros((pad, w), np.uint8)])
    weights = (1 << np.arange(6, dtype=np.uint8))[:, None]

    def pct(color: str) -> str:
        return ";".join(str(round(v * 100 / 255)) for v in hexrgb(color))

    def rle(codes) -> str:
        out, row, i = [], [chr(63 + int(c)) for c in codes], 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            out.append(f"!{j - i}{row[i]}" if j - i > 3 else row[i] * (j - i))
            i = j
        return "".join(out)
    bands = []
    for y in range(0, h + pad, 6):
        on = (m[y:y + 6] * weights).sum(0)
        off = ((valid[y:y + 6] & (1 - m[y:y + 6])) * weights).sum(0)
        bands.append(f"#0{rle(off)}$#1{rle(on)}")
    return f'\x1bP0;1;0q"1;1;{w};{h}#0;2;{pct(bg)}#1;2;{pct(fg)}' + "-".join(bands) + "\x1b\\"


@lru_cache(maxsize=32)
def text_card(text: str, cols: int, rows_: int, fg: str, bg: str, kind: str | None = None, scale: float = 0.62):
    import numpy as np

    from .canvas import glyph_pixels

    w, h = cols * 10, rows_ * 20
    glyph = glyph_pixels(text, int(h * scale), kind) > 0.5
    if glyph.shape[1] > w - 20:
        glyph = glyph_pixels(text, int(h * scale * (w - 20) / glyph.shape[1]), kind) > 0.5
    mask = np.zeros((h, w), bool)
    y, x = (h - glyph.shape[0]) // 2, (w - glyph.shape[1]) // 2
    mask[y:y + glyph.shape[0], x:x + glyph.shape[1]] = glyph
    return sixel(mask, fg, bg)


def card(text: str, width: int, fg: str, bg: str, kind: str | None = None, cols: int = 44, rows_: int = 8,
         key: str = "card") -> list[str]:
    cols = min(cols, width - 2)
    col = max(0, (width - cols) // 2)
    if CAPS["sixel"]:
        return image_block(key, text_card(text, cols, rows_, fg, bg, kind), rows_, col, text)
    band = " " * col + paint(" " * cols, None, bg)
    tall = [line[:3] + " " * (col // 2) + line[3:] for line in double(text, cols + 2, fg, bg, center=True, fill=True)]
    return [band] + tall + [band]
