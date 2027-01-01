#!/usr/bin/env python3
"""Build the GitHub Pages site from examples/ and lessons/ into _site/.

Needs only Python and ffmpeg: it shows the committed videos and renders nothing.
Titles and descriptions come from the `///` comment at the top of each lesson.
"""
import html
import math
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
REPO = "https://github.com/syigen/framewise"

# (id, heading, lesson names or prefixes ending in "_")
GROUPS = [
    ("lessons", "Lessons", ("sine_wave", "integral", "projectile", "damped_pendulum", "qubit")),
    ("writing", "Writing and formulas", ("text_",)),
    ("shapes", "Shapes and animation", ("shapes", "geometry_", "compose_")),
    ("graphs", "Graphs, fields and vectors", ("fields", "scenes_")),
    ("3d", "3D", ("space_",)),
    ("themes", "Themes", ("themes_",)),
    ("media", "Drawings, pictures and sound", ("assets_",)),
    ("manim", "Manim gallery ports", ("manim_",)),
]
TITLES = {
    "assets_svg": "SVG drawings", "assets_sound": "Sound and sections", "assets_images": "Images",
    "compose_groups": "Groups", "compose_tracker": "Tracker",
    "geometry_effects": "Effects", "geometry_marks": "Angles and labels",
    "scenes_graphs": "Graphs and polyhedra", "scenes_vectors": "Linear transformations",
    "scenes_zoom": "Zoom and sample spaces",
    "space_conics": "Conic sections", "space_helix": "Helix", "space_saddle": "Saddle",
    "space_solids": "Solids", "space_surfaces": "Surfaces",
    "text_math": "Formulas", "text_tables": "Code and tables", "text_writing": "Writing",
    "fields": "Fields and charts",
    "themes_dark": "Dark theme", "themes_light": "Light theme", "themes_chalkboard": "Chalkboard theme",
    "themes_neon": "Neon theme", "themes_blue_glow": "Blue glow theme",
}


def lesson_of(name):
    """The lesson a video was made from: themes_light.mp4 is lessons/themes in another theme."""
    return "themes" if name.startswith("themes_") else name


def doc_comment(name):
    name = lesson_of(name)
    source = ROOT / "lessons" / name / "main.blood"
    lines = []
    if source.exists():
        for line in source.read_text().splitlines():
            if not line.startswith("///"):
                break
            lines.append(line[3:].strip())
    return " ".join(lines).replace("`", "")


def describe(name):
    """Return (title, description) for a lesson."""
    text = doc_comment(name)
    first, _, rest = text.partition(". ")
    if name.startswith("manim_"):
        return first.rstrip("."), ""
    title = TITLES.get(name) or name.replace("_", " ").capitalize()
    # Drop an opening that only repeats the title, as in "Groups: arrange them".
    head, colon, tail = text.partition(": ")
    if colon and head == title:
        rest = tail
    elif not (rest and len(first.split()) <= 4):
        rest = text
    return title, rest[:1].upper() + rest[1:]


def group_of(name):
    for index, (_, _, members) in enumerate(GROUPS):
        if any(name == m or (m.endswith("_") and name.startswith(m)) for m in members):
            return index
    raise SystemExit(f"{name}: add it to a category in GROUPS in site/build.py")


def poster(video, image):
    """Take a frame three quarters of the way through, when the picture is mostly drawn."""
    seconds = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(video)], text=True))
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", f"{seconds * 0.75:.2f}", "-i", str(video),
         "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", str(image)], check=True)



def path(count, point):
    """Join count + 1 points, point(0) to point(1), into SVG path data."""
    return "".join(f"{'L' if i else 'M'}{x:.1f} {y:.1f}"
                   for i, (x, y) in enumerate(point(i / count) for i in range(count + 1)))


def ellipse(cx, cy, rx, ry):
    return path(48, lambda u: (cx + rx * math.cos(u * math.tau), cy + ry * math.sin(u * math.tau)))


def bars():
    heights = (30 + 90 * math.sin((i + 0.5) / 10 * 2.6) for i in range(10))
    return "".join(f"M{50 + i * 22} 155v{-h:.1f}h22v{h:.1f}z" for i, h in enumerate(heights))


def arrows():
    d = ""
    for x in range(40, 281, 40):
        for y in range(25, 166, 35):
            a = math.atan2(x - 160, 95 - y)
            dx, dy = math.cos(a) * 11, math.sin(a) * 11
            tip = f"{x + dx:.1f} {y + dy:.1f}"
            wings = [f"L{x + dx - 8 * math.cos(a + w):.1f} {y + dy - 8 * math.sin(a + w):.1f}"
                     for w in (0.5, -0.5)]
            d += f"M{x - dx:.1f} {y - dy:.1f}L{tip}{wings[0]}M{tip}{wings[1]}"
    return d


# Shorter wording for cards whose lesson comment is long
CARD_TEXT = {
    "damped_pendulum": "A swing that dies away over ten seconds.",
    "qubit": "From the ket to the density matrix, then the Bloch ball built from it.",
}

# The large cards: (lesson, extra classes, drawing layers from back to front)
FEATURED = [
    ("sine_wave", "wide", {"thin": "M15 95H305", "line": ellipse(65, 95, 42, 42),
        "main": path(40, lambda u: (115 + 180 * u, 95 - 42 * math.sin(u * 9.42)))}),
    ("integral", "wine", {"fill": bars(), "thin": "M30 155H290M50 170V20",
        "main": path(30, lambda u: (50 + 220 * u, 125 - 90 * math.sin(u * 2.6)))}),
    ("projectile", "red", {"thin": "M20 160H300", "main": "M35 160Q160 -100 285 160",
        "line": "M92 72h46m-9 -6l9 6l-9 6M92 72v-42m-6 9l6 -9l6 9"
                "M228 72h46m-9 -6l9 6l-9 6M228 72v42m-6 -9l6 9l6 -9"}),
    ("damped_pendulum", "wine", {"thin": "M35 20H105M70 20L112 118", "line": ellipse(117, 130, 13, 13),
        "main": path(80, lambda u: (150 + 150 * u, 95 - 62 * math.exp(-2 * u) * math.cos(26 * u)))}),
    ("qubit", "red", {"thin": ellipse(160, 95, 72, 22) + "M160 12V178", "line": ellipse(160, 95, 72, 72),
        "main": "M160 95L204 48m-15 4l15 -4l-3 15"}),
    ("space_helix", "", {"thin": "M30 172H290", "line": ellipse(160, 158, 60, 12),
        "main": path(120, lambda u: (160 + 60 * math.cos(u * 25.13),
                                     145 - 115 * u + 12 * math.sin(u * 25.13)))}),
    ("space_conics", "wine", {"fill": "M70 122L215 78L265 104L120 150Z",
        "thin": "M105 25L215 165M215 25L105 165",
        "line": ellipse(160, 25, 55, 11) + ellipse(160, 165, 55, 11), "main": ellipse(160, 118, 28, 10)}),
    ("fields", "wide", {"line": arrows(), "main": ellipse(160, 95, 62, 54)}),
]
STYLES = {
    "fill": 'fill="var(--soft)" stroke="var(--edge)" stroke-width="2"',
    "thin": 'stroke="currentColor" stroke-width="3"',
    "line": 'stroke="currentColor" stroke-width="4"',
    "main": 'stroke="var(--main)" stroke-width="6"',
}

def link(name, body, classes=""):
    """A link to the video. The page's script opens it in a viewer."""
    title, text = describe(name)
    attrs = f' class="{classes}"' if classes else ""
    return (f'<a{attrs} href="videos/{name}.mp4" data-name="{name}" data-title="{html.escape(title)}" '
            f'data-text="{html.escape(text)}" '
            f'data-source="{REPO}/blob/main/lessons/{lesson_of(name)}/main.blood">{body}</a>')


def card(name, classes, layers):
    title, text = describe(name)
    text = CARD_TEXT.get(name, text)
    drawing = "".join(f'<path d="{d}" {STYLES[key]}></path>' for key, d in layers.items())
    body = (f'<svg viewBox="0 0 320 190" aria-hidden="true">{drawing}</svg>'
            f'<b>{html.escape(title)}</b><span>{html.escape(text)}</span>')
    return link(name, body, f"card {classes}".strip())


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "videos").mkdir(parents=True)
    (OUT / "posters").mkdir()

    names = sorted(p.stem for p in (ROOT / "examples").glob("*.mp4"))
    for name in names:
        video = ROOT / "examples" / f"{name}.mp4"
        shutil.copy(video, OUT / "videos" / video.name)
        poster(video, OUT / "posters" / f"{name}.jpg")

    lists = []
    for index, (key, heading, members) in enumerate(GROUPS):
        found = [n for n in names if group_of(n) == index]
        if not found:
            continue
        if key == "lessons":
            found.sort(key=members.index)
        items = "\n".join(link(n, html.escape(describe(n)[0])) for n in found)
        lists.append(f'<details data-heading="{heading}"{"" if lists else " open"}>'
                     f'<summary>{heading}<span>{len(found)}</span></summary><div class="items">\n{items}\n</div></details>')

    cards = "\n".join(card(*f) for f in FEATURED if f[0] in names)
    page = (ROOT / "site" / "index.html").read_text()
    for key, value in {"REPO": REPO, "COUNT": str(len(names)), "CARDS": cards, "LISTS": "\n".join(lists)}.items():
        page = page.replace("{{" + key + "}}", value)
    (OUT / "index.html").write_text(page)
    print(f"built {OUT} with {len(names)} videos")


if __name__ == "__main__":
    main()
