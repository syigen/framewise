#!/usr/bin/env python3
"""Build the GitHub Pages site from examples/ and lessons/ into _site/.

Needs only Python and ffmpeg: it shows the committed videos and renders nothing.
Titles and descriptions come from the `///` comment at the top of each lesson.
"""
import html
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
REPO = "https://github.com/syigen/framewise"
HERO = "manim_sine_unit_circle"

# (id, heading, lesson names or prefixes ending in "_", note)
GROUPS = [
    ("lessons", "Lessons", ("sine_wave", "integral", "projectile", "damped_pendulum", "qubit"),
     "Each one answers a question in maths or physics."),
    ("writing", "Writing and formulas", ("text_",), ""),
    ("shapes", "Shapes and animation", ("shapes", "geometry_", "compose_"), ""),
    ("graphs", "Graphs, fields and vectors", ("fields", "scenes_"), ""),
    ("3d", "3D", ("space_",), ""),
    ("media", "Drawings, pictures and sound", ("assets_",), ""),
    ("manim", "Manim gallery ports", ("manim_",),
     "Ported from the examples in Manim Community's gallery (MIT)."),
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
}


def doc_comment(name):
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
    for index, (_, _, members, _) in enumerate(GROUPS):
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


def card(name):
    title, text = describe(name)
    description = f"<p>{html.escape(text)}</p>" if text else ""
    return f"""<figure>
<video controls playsinline preload="none" poster="posters/{name}.jpg" src="videos/{name}.mp4" aria-label="{html.escape(title)}"></video>
<figcaption><h3>{html.escape(title)}</h3>{description}<a href="{REPO}/blob/main/lessons/{name}/main.blood">Source</a></figcaption>
</figure>"""


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "videos").mkdir(parents=True)
    (OUT / "posters").mkdir()

    names = sorted(p.stem for p in (ROOT / "examples").glob("*.mp4"))
    for name in names:
        video = ROOT / "examples" / f"{name}.mp4"
        shutil.copy(video, OUT / "videos" / video.name)
        poster(video, OUT / "posters" / f"{name}.jpg")

    sections = []
    filters = [f'<button type="button" data-group="all" aria-pressed="true">All <span>{len(names)}</span></button>']
    for index, (key, heading, members, note) in enumerate(GROUPS):
        found = [n for n in names if group_of(n) == index]
        if not found:
            continue
        if key == "lessons":
            found.sort(key=members.index)
        intro = f'<p class="note">{html.escape(note)}</p>' if note else ""
        cards = "\n".join(card(n) for n in found)
        filters.append(f'<button type="button" data-group="{key}" aria-pressed="false">{heading} <span>{len(found)}</span></button>')
        sections.append(f'<section class="group" id="{key}"><h2>{heading}</h2>{intro}<div class="grid">\n{cards}\n</div></section>')

    page = (ROOT / "site" / "index.html").read_text()
    for key, value in {"REPO": REPO, "HERO": HERO, "FILTERS": "\n".join(filters), "GALLERY": "\n".join(sections)}.items():
        page = page.replace("{{" + key + "}}", value)
    (OUT / "index.html").write_text(page)
    print(f"built {OUT} with {len(names)} videos")


if __name__ == "__main__":
    main()
