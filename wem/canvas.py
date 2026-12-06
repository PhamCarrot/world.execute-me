from __future__ import annotations

import io
import math
import os
from functools import lru_cache, cache
from pathlib import Path

import numpy as np
from rich.cells import cell_len
from rich.console import Console

NONE = -1


def hexrgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    if len(color) == 3:
        color = "".join(ch * 2 for ch in color)
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def pack(color: str | tuple[int, int, int] | int | None) -> int:
    if color is None:
        return NONE
    if isinstance(color, (int, np.integer)):
        return int(color)
    r, g, b = hexrgb(color) if isinstance(color, str) else color
    return (int(r) << 16) | (int(g) << 8) | int(b)


def _rgb(color) -> tuple[int, int, int]:
    if isinstance(color, str):
        return hexrgb(color)
    v = int(color)
    return v >> 16 & 255, v >> 8 & 255, v & 255


def mix(a, b, t: float) -> int:
    (r1, g1, b1), (r2, g2, b2) = _rgb(a), _rgb(b)
    t = min(1.0, max(0.0, t))
    return pack((round(r1 + (r2 - r1) * t), round(g1 + (g2 - g1) * t), round(b1 + (b2 - b1) * t)))


def gradient(stops: list[str], n: int) -> np.ndarray:
    if n == 1:
        return np.array([pack(stops[-1])], np.int64)
    out = []
    for k in range(n):
        x = k / (n - 1) * (len(stops) - 1)
        i = min(int(x), len(stops) - 2)
        out.append(mix(stops[i], stops[i + 1], x - i))
    return np.array(out, np.int64)


def sgr(fg: int, bg: int = NONE, bold: bool = False) -> str:
    codes = ["0"]
    if bold:
        codes.append("1")
    if fg != NONE:
        codes.append(f"38;2;{fg >> 16 & 255};{fg >> 8 & 255};{fg & 255}")
    if bg != NONE:
        codes.append(f"48;2;{bg >> 16 & 255};{bg >> 8 & 255};{bg & 255}")
    return "\x1b[" + ";".join(codes) + "m"


def paint(text: str, color=None, bg=None, bold: bool = False) -> str:
    if color is None and bg is None and not bold:
        return text
    return sgr(pack(color), pack(bg), bold) + text + "\x1b[0m"


def clip_cells(text: str, width: int) -> str:
    if cell_len(text) <= width:
        return text
    out, used = [], 0
    for ch in text:
        w = cell_len(ch)
        if used + w > width:
            break
        out.append(ch)
        used += w
    return "".join(out)


def wrap_cells(text: str, width: int, indent: int = 0) -> list[str]:
    lines, rest, first = [], text, True
    while True:
        room = width - (0 if first else indent)
        if cell_len(rest) <= room:
            lines.append(("" if first else " " * indent) + rest)
            return lines
        cut = clip_cells(rest, room)
        space = cut.rfind(" ")
        if space > room // 2:
            cut = cut[:space]
        lines.append(("" if first else " " * indent) + cut)
        rest = rest[len(cut):].lstrip(" ")
        first = False


_console_cache: dict[int, Console] = {}


def rich_lines(renderable, width: int) -> list[str]:
    console = _console_cache.get(width)
    if console is None:
        console = Console(file=io.StringIO(), width=width, force_terminal=True, color_system="truecolor",
                          legacy_windows=False, emoji=False, highlight=False, soft_wrap=False)
        _console_cache[width] = console
    with console.capture() as cap:
        console.print(renderable, crop=True)
    return cap.get().rstrip("\n").split("\n")


class Canvas:

    def __init__(self, w: int, h: int, bg=None) -> None:
        self.w, self.h = max(1, w), max(1, h)
        self.ch = np.full((self.h, self.w), " ", dtype="<U1")
        self.fg = np.full((self.h, self.w), NONE, dtype=np.int64)
        self.bg = np.full((self.h, self.w), pack(bg), dtype=np.int64)
        self.bold = np.zeros((self.h, self.w), dtype=bool)

    def put(self, x: int, y: int, text: str, color=None, bg=None, bold: bool = False) -> None:
        if not 0 <= y < self.h:
            return
        c, b = pack(color), pack(bg)
        for ch in text:
            w = cell_len(ch) or 1
            if x >= 0 and x + w <= self.w:
                if self.ch[y, x] == "" and x > 0:
                    self.ch[y, x - 1] = " "
                self.ch[y, x] = ch
                self.fg[y, x] = c
                self.bold[y, x] = bold
                if b != NONE:
                    self.bg[y, x:x + w] = b
                if w == 2:
                    self.ch[y, x + 1] = ""
            x += w

    def center(self, y: int, text: str, color=None, bg=None, bold: bool = False, x0: int = 0,
               w: int | None = None) -> None:
        w = self.w - x0 if w is None else w
        self.put(x0 + max(0, (w - cell_len(text)) // 2), y, text, color, bg, bold)

    def fill(self, x: int, y: int, w: int, h: int, ch: str = " ", color=None, bg=None) -> None:
        ys, xs = slice(max(0, y), max(0, y + h)), slice(max(0, x), max(0, x + w))
        self.ch[ys, xs] = ch
        if color is not None:
            self.fg[ys, xs] = pack(color)
        if bg is not None:
            self.bg[ys, xs] = pack(bg)

    def box(self, x: int, y: int, w: int, h: int, color=None, title: str = "", style: str = "round") -> None:
        tl, tr, bl, br, hz, vt = {"round": "╭╮╰╯─│", "heavy": "┏┓┗┛━┃", "double": "╔╗╚╝═║",
                                  "sharp": "┌┐└┘─│"}[style]
        self.put(x, y, tl + hz * (w - 2) + tr, color)
        for k in range(1, h - 1):
            self.put(x, y + k, vt, color)
            self.put(x + w - 1, y + k, vt, color)
        self.put(x, y + h - 1, bl + hz * (w - 2) + br, color)
        if title:
            self.put(x + 2, y, f" {title} ", color, bold=True)

    def stamp(self, mask: np.ndarray, x: int, y: int, chars: str | np.ndarray = "█", color=None) -> None:
        mh, mw = mask.shape
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + mw), min(self.h, y + mh)
        if x1 <= x0 or y1 <= y0:
            return
        m = mask[y0 - y:y1 - y, x0 - x:x1 - x]
        region = self.ch[y0:y1, x0:x1]
        if isinstance(chars, np.ndarray):
            region[m] = chars[y0 - y:y1 - y, x0 - x:x1 - x][m]
        else:
            if len(chars) == 1:
                region[m] = chars
            else:
                yy, xx = np.nonzero(m)
                seq = np.array(list(chars))
                region[yy, xx] = seq[(xx + yy * 3) % len(seq)]
        if color is not None:
            fg = self.fg[y0:y1, x0:x1]
            if isinstance(color, np.ndarray) and color.ndim == 2:
                fg[m] = color[y0 - y:y1 - y, x0 - x:x1 - x][m]
            else:
                fg[m] = pack(color)

    def paste(self, other: Canvas, x: int, y: int, transparent: bool = True) -> None:
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + other.w), min(self.h, y + other.h)
        if x1 <= x0 or y1 <= y0:
            return
        sl = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        m = (other.ch[sl] != " ") | (other.bg[sl] != NONE) if transparent else np.ones_like(other.ch[sl], bool)
        for dst, src in ((self.ch, other.ch), (self.fg, other.fg), (self.bg, other.bg), (self.bold, other.bold)):
            dst[y0:y1, x0:x1][m] = src[sl][m]

    def lines(self, trim: bool = True) -> list[str]:
        out = []
        for y in range(self.h):
            ch, fg, bg, bold = self.ch[y], self.fg[y], self.bg[y], self.bold[y]
            end = self.w
            if trim:
                filled = np.flatnonzero((ch != " ") | (bg != NONE))
                end = int(filled[-1]) + 1 if filled.size else 0
            if end == 0:
                out.append("")
                continue
            f, g, k = fg[:end], bg[:end], bold[:end]
            cuts = np.flatnonzero((f[1:] != f[:-1]) | (g[1:] != g[:-1]) | (k[1:] != k[:-1])) + 1
            parts, a = [], 0
            for b in list(cuts) + [end]:
                if fg[a] == NONE and bg[a] == NONE and not bold[a]:
                    parts.append("\x1b[0m" + "".join(ch[a:b]))
                else:
                    parts.append(sgr(int(fg[a]), int(bg[a]), bool(bold[a])) + "".join(ch[a:b]))
                a = b
            out.append("".join(parts) + "\x1b[0m")
        return out


BRAILLE_BITS = np.array([[0x01, 0x08], [0x02, 0x10], [0x04, 0x20], [0x40, 0x80]], dtype=np.int64)
BRAILLE = np.array([" "] + [chr(0x2800 + i) for i in range(1, 256)], dtype="<U1")


class Plot:

    def __init__(self, cols: int, rows: int) -> None:
        self.cols, self.rows = cols, rows
        self.W, self.H = cols * 2, rows * 4
        self.bits = np.zeros((self.H, self.W), dtype=bool)
        self.color = np.full((rows, cols), NONE, dtype=np.int64)

    def dots(self, xs, ys, color=None) -> None:
        xs = np.rint(np.asarray(xs, float)).astype(int)
        ys = np.rint(np.asarray(ys, float)).astype(int)
        ok = (xs >= 0) & (xs < self.W) & (ys >= 0) & (ys < self.H)
        xs, ys = xs[ok], ys[ok]
        self.bits[ys, xs] = True
        if color is not None:
            if isinstance(color, (str, tuple, int, np.integer)):
                self.color[ys // 4, xs // 2] = pack(color)
            else:
                self.color[ys // 4, xs // 2] = np.asarray(color, np.int64)[ok]

    def line(self, x0, y0, x1, y1, color=None) -> None:
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        t = np.linspace(0, 1, max(2, n))
        self.dots(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, color)

    def poly(self, pts, color=None, closed: bool = True) -> None:
        P = np.asarray(list(pts) if not isinstance(pts, np.ndarray) else pts, float).reshape(-1, 2)
        if closed and len(P) > 1:
            P = np.vstack([P, P[:1]])
        if len(P) < 2:
            if len(P):
                self.dots(P[:, 0], P[:, 1], color)
            return
        a, d = P[:-1], P[1:] - P[:-1]
        n = np.minimum(np.abs(d).max(axis=1).astype(int) + 1, 4000)
        n = np.maximum(n, 2)
        idx = np.repeat(np.arange(len(a)), n)
        starts = np.repeat(np.cumsum(n) - n, n)
        f = (np.arange(int(n.sum())) - starts) / np.repeat(n - 1, n)
        q = a[idx] + d[idx] * f[:, None]
        self.dots(q[:, 0], q[:, 1], color)

    def circle(self, cx, cy, r, color=None, start: float = 0.0, sweep: float = math.tau) -> None:
        n = max(16, int(abs(sweep) * r * 1.5))
        t = start + np.linspace(0, sweep, n)
        self.dots(cx + r * np.cos(t), cy + r * np.sin(t) * 1.0, color)

    def cells(self) -> tuple[np.ndarray, np.ndarray]:
        b = self.bits.reshape(self.rows, 4, self.cols, 2)
        code = (b * BRAILLE_BITS[None, :, None, :]).sum(axis=(1, 3))
        return BRAILLE[code], code > 0

    def draw(self, canvas: Canvas, x: int, y: int, color=None) -> None:
        chars, mask = self.cells()
        col = self.color.copy()
        if color is not None:
            col[col == NONE] = pack(color)
        canvas.stamp(mask, x, y, chars, col)


RAMP = ".,-~:;=!*#$@"


def rotation(ax: float = 0.0, ay: float = 0.0, az: float = 0.0) -> np.ndarray:
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def project(P: np.ndarray, R: np.ndarray, cx: float, cy: float, scale: float, dist: float,
            aspect: float = 2.0, offset=(0.0, 0.0, 0.0)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    Q = P @ R.T + np.asarray(offset, float)
    ooz = 1.0 / np.maximum(Q[:, 2] + dist, 1e-6)
    return cx + scale * aspect * Q[:, 0] * ooz, cy - scale * Q[:, 1] * ooz, ooz


def to_dots(P: np.ndarray, R: np.ndarray, cx: float, cy: float, scale: float, dist: float,
            offset=(0.0, 0.0, 0.0)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x, y, ooz = project(P, R, cx, cy, scale, dist, 2.0, offset)
    return x * 2, y * 4, ooz


def shade(canvas: Canvas, P: np.ndarray, N: np.ndarray, R: np.ndarray, *, cx: float, cy: float,
          scale: float, dist: float, light=(0.0, 0.6, -0.8), ramp: str = RAMP, colors=None,
          chars: str | None = None, ambient: float = 0.0, aspect: float = 2.0, offset=(0.0, 0.0, 0.0),
          groups: np.ndarray | None = None, keep=None) -> None:
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    xs, ys, ooz = project(P, R, cx, cy, scale, dist, aspect, offset)
    L = np.asarray(light, float)
    L /= np.linalg.norm(L)
    lum = np.clip((N @ R.T) @ L * (1 - ambient) + ambient, 0.0, 1.0)
    xi, yi = np.floor(xs).astype(int), np.floor(ys).astype(int)
    ok = (xi >= 0) & (xi < canvas.w) & (yi >= 0) & (yi < canvas.h)
    if keep is not None:
        ok &= keep.reshape(-1)
    grp = groups.reshape(-1)[ok] if groups is not None else None
    xi, yi, ooz, lum = xi[ok], yi[ok], ooz[ok], lum[ok]
    order = np.argsort(ooz, kind="stable")
    flat = yi[order] * canvas.w + xi[order]
    best = np.full(canvas.w * canvas.h, -1.0)
    best[flat] = lum[order]
    hit = best >= 0
    level = best[hit]
    if chars:
        yy, xx = np.divmod(np.flatnonzero(hit), canvas.w)
        seq = np.array(list(chars))
        glyphs = seq[(xx + yy) % len(seq)]
    else:
        glyphs = np.array(list(ramp))[np.minimum((level * len(ramp)).astype(int), len(ramp) - 1)]
    canvas.ch.reshape(-1)[hit] = glyphs
    if colors is not None:
        colors = np.asarray(colors)
        idx = np.minimum((level * colors.shape[-1]).astype(int), colors.shape[-1] - 1)
        if colors.ndim == 2 and grp is not None:
            gbest = np.zeros(canvas.w * canvas.h, dtype=int)
            gbest[flat] = grp[order]
            canvas.fg.reshape(-1)[hit] = colors[gbest[hit], idx]
        else:
            canvas.fg.reshape(-1)[hit] = colors.reshape(-1, colors.shape[-1])[0][idx]


def sphere(r: float = 1.0, nu: int = 120, nv: int = 60) -> tuple[np.ndarray, np.ndarray]:
    u = np.linspace(0, math.tau, nu, endpoint=False)[:, None]
    v = np.linspace(-math.pi / 2, math.pi / 2, nv)[None, :]
    N = np.stack([np.cos(v) * np.cos(u), np.sin(v) * np.ones_like(u), np.cos(v) * np.sin(u)], -1)
    return N * r, N


def cube_mesh(n: int = 3) -> tuple[np.ndarray, list[tuple[int, int]]]:
    V = np.array([[(i >> k & 1) * 2 - 1 for k in range(n)] for i in range(2 ** n)], float)
    E = [(i, j) for i in range(2 ** n) for j in range(i + 1, 2 ** n) if bin(i ^ j).count("1") == 1]
    return V, E


FONT_DIRS = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", Path("/usr/share/fonts"),
             Path("/System/Library/Fonts"), Path.home() / ".fonts"]
FONT_CANDIDATES = {
    "latin": ["arialbd.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "Helvetica.ttc"],
    "serif": ["georgiab.ttf", "timesbd.ttf", "DejaVuSerif-Bold.ttf"],
    "black": ["impact.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"],
    "mono": ["consolab.ttf", "CascadiaMono.ttf", "DejaVuSansMono-Bold.ttf"],
    "hangul": ["malgunbd.ttf", "malgun.ttf", "NotoSansCJK-Bold.ttc", "AppleSDGothicNeo.ttc"],
    "han": ["msyhbd.ttc", "msyh.ttc", "YuGothB.ttc", "simsun.ttc", "NotoSansCJK-Bold.ttc"],
    "kana": ["YuGothB.ttc", "msgothic.ttc", "msyh.ttc", "NotoSansCJK-Bold.ttc"],
}


@cache
def _font_path(kind: str) -> str | None:
    for name in FONT_CANDIDATES.get(kind, []) + FONT_CANDIDATES["latin"]:
        for folder in FONT_DIRS:
            hit = folder / name
            if hit.is_file():
                return str(hit)
            if folder.is_dir() and folder != FONT_DIRS[0]:
                found = next(folder.rglob(name), None)
                if found:
                    return str(found)
    return None


def script_of(text: str) -> str:
    for ch in text:
        o = ord(ch)
        if 0xAC00 <= o <= 0xD7AF:
            return "hangul"
        if 0x4E00 <= o <= 0x9FFF:
            return "han"
        if 0x3040 <= o <= 0x30FF:
            return "kana"
    return "latin"


@lru_cache(maxsize=256)
def glyph_pixels(text: str, height: int, kind: str | None = None) -> np.ndarray:
    from PIL import Image, ImageDraw, ImageFont

    kind = kind or script_of(text)
    path = _font_path(kind)
    size = 160
    font = ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    left, top, right, bottom = font.getbbox(text)
    img = Image.new("L", (right - left + 20, bottom - top + 20), 0)
    ImageDraw.Draw(img).text((10 - left, 10 - top), text, fill=255, font=font)
    box = img.getbbox()
    if not box:
        return np.zeros((height, 1))
    img = img.crop(box)
    width = max(1, round(img.width * height / img.height))
    return np.asarray(img.resize((width, height), Image.BOX), dtype=np.float32) / 255.0


