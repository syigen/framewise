#!/usr/bin/env python3
r"""Turns LaTeX equations into shapes for a lesson.

    python3 tools/equations.py lessons/NAME

It reads lessons/NAME/equations.txt, where each line is `name: LaTeX`, and writes equations.blood.
\Y{w} is a yellow w. \B, \R, \O and \G are blue, red, orange and green.
It needs LaTeX, but only when an equation changes: rendering the lesson does not.

LaTeX decides where every symbol goes (the DVI file). The outline of each symbol comes from the
Type 1 font files. Every symbol becomes its own shape, so a lesson can write or move it.
The digits of one number share a shape, so that 46.9 always moves as one piece.
"""
import os, re, struct, subprocess, sys, tempfile
from pathlib import Path

# The colours of the lessons, for \color{...} in an equation. See lib/theme.blood and lib/palette.blood.
COLORS = {}
DIGITS = "zero one two three four five six seven eight nine period".split()
INK = None
HEIGHT = 60  # Every drawing is this tall, in TeX points, so that all have the same scale.
AXIS = 2.5   # The height of the fraction line above the baseline.


def theme_colors(root, lesson):
    """Colour names to RGB, in the theme ./anim would use for this lesson."""
    chosen = lesson / "theme"
    theme = os.environ.get("THEME") or (chosen.read_text().strip() if chosen.exists() else "dark")
    files = [root / "lib/theme.blood", root / "lib/palette.blood"]
    if theme != "dark": files.append(root / f"themes/{theme}.blood")
    names = {}
    for file in files:
        for name, r, g, b in re.findall(r"pub const (\w+): ui\.Color = ui\.Color\.srgb\((\d+)u8, (\d+)u8, (\d+)u8", file.read_text()):
            names[name.lower()] = (int(r), int(g), int(b))
    return names


# ---- Fonts --------------------------------------------------------------------------------------

def find(name):
    return subprocess.run(["kpsewhich", name], capture_output=True, text=True, check=True).stdout.strip()


def tfm_widths(name):
    """Character widths, as a share of the font size."""
    data = Path(find(name + ".tfm")).read_bytes()
    lf, lh, bc, ec, nw = struct.unpack(">5H", data[:10])
    info = 24 + 4 * lh
    widths = info + 4 * (ec - bc + 1)
    return {c: struct.unpack(">i", data[widths + 4 * data[info + 4 * (c - bc)]:][:4])[0] / 2**20 for c in range(bc, ec + 1)}


def decrypt(data, key, skip):
    out = bytearray()
    for byte in data:
        out.append(byte ^ (key >> 8))
        key = ((byte + key) * 52845 + 22719) & 0xFFFF
    return bytes(out[skip:])


class Font:
    """A Type 1 font: `outline(code)` gives the path of one character, 1000 units to the font size."""

    def __init__(self, name):
        data, parts, at = Path(find(name + ".pfb")).read_bytes(), [], 0
        while data[at] == 128 and data[at + 1] != 3:
            size = struct.unpack("<I", data[at + 2:at + 6])[0]
            parts.append(data[at + 6:at + 6 + size])
            at += 6 + size
        self.names = {int(c): n.decode() for c, n in re.findall(rb"dup (\d+)\s*/(\S+) put", parts[0])}
        private = decrypt(parts[1], 55665, 4)
        self.subrs, self.chars = {}, {}
        for pattern, table in ((rb"dup (\d+) (\d+) (?:RD|-\|) ", self.subrs), (rb"/(\S+) (\d+) (?:RD|-\|) ", self.chars)):
            for m in re.finditer(pattern, private):
                key = int(m[1]) if table is self.subrs else m[1].decode()
                table.setdefault(key, decrypt(private[m.end():m.end() + int(m[2])], 4330, 4))

    def outline(self, code):
        self.path, self.stack, self.ps, self.flex = [], [], [], None
        self.x = self.y = 0
        self.run(self.chars[self.names[code]])
        return self.path

    def move(self, dx, dy):
        self.x += dx
        self.y += dy
        if self.flex is not None:
            self.flex.append((self.x, self.y))
        else:
            self.path.append(("M", [(self.x, self.y)]))

    def line(self, dx, dy):
        self.x += dx
        self.y += dy
        self.path.append(("L", [(self.x, self.y)]))

    def curve(self, *d):
        points = []
        for dx, dy in zip(d[::2], d[1::2]):
            self.x += dx
            self.y += dy
            points.append((self.x, self.y))
        self.path.append(("C", points))

    def run(self, code):
        s, i = self.stack, 0
        while i < len(code):
            b = code[i]
            i += 1
            if b >= 32:
                if b <= 246: s.append(b - 139)
                elif b <= 250: s.append((b - 247) * 256 + code[i] + 108); i += 1
                elif b <= 254: s.append(-(b - 251) * 256 - code[i] - 108); i += 1
                else: s.append(struct.unpack(">i", code[i:i + 4])[0]); i += 4
                continue
            if b == 12:
                b = 100 + code[i]
                i += 1
            if b == 10: self.run(self.subrs[s.pop()]); continue
            if b == 11: return
            if b == 112: d = s.pop(); s.append(s.pop() / d); continue
            if b == 116:
                number, count = s.pop(), s.pop()
                values = [s.pop() for _ in range(count)]
                if number == 1: self.flex = []
                elif number == 0:
                    p, self.flex = self.flex, None
                    self.path += [("C", p[1:4]), ("C", p[4:7])]
                    self.ps = [self.y, self.x]
                elif number == 3: self.ps = [3]
                elif number != 2: self.ps = values
                continue
            if b == 117: s.append(self.ps.pop()); continue
            if b == 13: self.x = s[0]
            elif b == 107: self.x, self.y = s[0], s[1]
            elif b == 21: self.move(*s)
            elif b == 22: self.move(s[0], 0)
            elif b == 4: self.move(0, s[0])
            elif b == 5: self.line(*s)
            elif b == 6: self.line(s[0], 0)
            elif b == 7: self.line(0, s[0])
            elif b == 8: self.curve(*s)
            elif b == 30: self.curve(0, s[0], s[1], s[2], s[3], 0)
            elif b == 31: self.curve(s[0], 0, s[1], s[2], 0, s[3])
            elif b == 9: self.path.append(("Z", []))
            elif b == 14: return
            elif b not in (1, 3, 100, 101, 102, 133): raise ValueError(f"Type 1 command {b}")
            s.clear()


# ---- The DVI file -------------------------------------------------------------------------------

def read_dvi(data):
    """Pages of shapes: (path commands in TeX points with y down, colour)."""
    pages, fonts, loaded = [], {}, {}
    at, points = 0, 1.0
    h = v = w = x = y = z = 0
    stack, colors, font = [], [], None
    number_end = None  # Where the last digit ended, if the last symbol was one.

    def number(size, signed=True):
        nonlocal at
        at += size
        return int.from_bytes(data[at - size:at], "big", signed=signed)

    def glyph(code):
        nonlocal number_end
        name, size = fonts[font]
        if name not in loaded: loaded[name] = (Font(name), tfm_widths(name))
        k = size * points / 1000
        shape = [(c, [(h * points + px * k, v * points - py * k) for px, py in p]) for c, p in loaded[name][0].outline(code)]
        wide = round(loaded[name][1][code] * size)
        is_digit = loaded[name][0].names[code] in DIGITS
        if is_digit and number_end and number_end[1:] == (v, len(pages)) and abs(number_end[0] - h) * points < 0.5:
            pages[-1][-1][0].extend(shape)
        elif shape:
            pages[-1].append((shape, colors[-1] if colors else INK))
        number_end = (h + wide, v, len(pages)) if is_digit else None
        return wide

    def rule():
        tall, wide = number(4), number(4)
        if tall > 0 and wide > 0:
            l, r, b, t = h * points, (h + wide) * points, v * points, (v - tall) * points
            pages[-1].append(([("M", [(l, t)]), ("L", [(r, t)]), ("L", [(r, b)]), ("L", [(l, b)]), ("Z", [])], colors[-1] if colors else INK))
        return wide

    while True:
        op = number(1, False)
        if op < 128: h += glyph(op)
        elif op < 132: h += glyph(number(op - 127, False))
        elif op == 132: h += rule()
        elif op < 137: glyph(number(op - 132, False))
        elif op == 137: rule()
        elif op == 138: pass
        elif op == 139: at += 44; pages.append([]); h = v = w = x = y = z = 0; stack = []
        elif op == 140: pass
        elif op == 141: stack.append((h, v, w, x, y, z))
        elif op == 142: h, v, w, x, y, z = stack.pop()
        elif op < 147: h += number(op - 142)
        elif op < 152: w = number(op - 147) if op > 147 else w; h += w
        elif op < 157: x = number(op - 152) if op > 152 else x; h += x
        elif op < 161: v += number(op - 156)
        elif op < 166: y = number(op - 161) if op > 161 else y; v += y
        elif op < 171: z = number(op - 166) if op > 166 else z; v += z
        elif op < 235: font = op - 171
        elif op < 239: font = number(op - 234, False)
        elif op < 243:
            size = number(op - 238, False)
            text = data[at:at + size].decode()
            at += size
            if text.startswith("color push rgb"): colors.append(tuple(round(float(c) * 255) for c in text.split()[3:6]))
            elif text.startswith("color pop"): colors.pop()
        elif op < 247:
            key = number(op - 242, False)
            at += 4
            size, _, area, length = number(4), number(4), number(1), number(1)
            fonts[key] = (data[at:at + area + length].decode(), size)
            at += area + length
        elif op == 247:
            at += 1
            num, den, mag = number(4), number(4), number(4)
            points = num / den * mag / 1000 * 1e-4 * 72.27 / 25.4  # one unit of the file, in TeX points
            comment = number(1, False)
            at += comment
        else: return pages


# ---- Writing the lesson's file ------------------------------------------------------------------

def short(value):
    return f"{round(value, 3) + 0.0:.3f}".rstrip("0").rstrip(".")


def svg(shapes):
    xs = [p[0] for path, _ in shapes for _, points in path for p in points]
    left, wide = min(xs), max(xs) - min(xs)
    out = [f"<svg viewBox='0 {-HEIGHT / 2:g} {short(wide)} {HEIGHT}'>"]
    for path, (r, g, b) in shapes:
        d = "".join(c + " ".join(f"{short(px - left)} {short(py - HEIGHT / 2 + AXIS)}" for px, py in points) for c, points in path)
        out.append(f"<path fill='#{r:02x}{g:02x}{b:02x}' d='{d}'/>")
    return "".join(out) + "</svg>"


def main():
    global INK
    lesson = Path(sys.argv[1]).resolve()
    COLORS.update(theme_colors(lesson.parent.parent, lesson))
    INK = COLORS["ink"]
    lines = [l for l in (lesson / "equations.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
    equations = [tuple(part.strip() for part in l.split(":", 1)) for l in lines]
    tex = ["\\documentclass{article}\\usepackage{amsmath}\\usepackage[dvips]{xcolor}"]
    tex += [f"\\definecolor{{{name}}}{{RGB}}{{{r},{g},{b}}}" for name, (r, g, b) in COLORS.items()]
    # Short names for the colours: \\Y{w} is a yellow w.
    tex += [f"\\providecommand\\{c[0].upper()}{{}}\\renewcommand\\{c[0].upper()}[1]{{\\textcolor{{{c}}}{{#1}}}}" for c in ("yellow", "blue", "red", "orange", "green")]
    tex += ["\\hoffset=0pt\\voffset=0pt\\begin{document}"]
    tex += [f"\\shipout\\hbox{{\\vrule width 0pt height {HEIGHT / 2:g}pt depth {HEIGHT / 2:g}pt$\\displaystyle {source}$}}" for _, source in equations]
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "e.tex").write_text("\n".join(tex + ["\\end{document}"]))
        run = subprocess.run(["latex", "-interaction=nonstopmode", "-halt-on-error", "e.tex"], cwd=folder, capture_output=True, text=True)
        if run.returncode: sys.exit(run.stdout[-1500:])
        pages = read_dvi(Path(folder, "e.dvi").read_bytes())
    assert len(pages) == len(equations), (len(pages), len(equations))
    out = ["/// The equations of this lesson as shapes, made from equations.txt by tools/equations.py.",
           "/// Do not edit this file: change equations.txt and run the tool again.",
           f"namespace bloodshot.{lesson.name}", "",
           f"pub const EQUATIONS: [framewise.EquationSource; {len(equations)}] = ["]
    out += [f'    framewise.EquationSource {{ name: "{name}", svg: "{svg(page)}" }}' for (name, _), page in zip(equations, pages)]
    (lesson / "equations.blood").write_text("\n".join(out + ["]", ""]))
    print(f"{len(equations)} equations")


if __name__ == "__main__":
    main()
