---
name: framewise
description: Make animated maths and science lesson videos as code with Framewise (Blood + Bloodshot). Use when asked to create, edit, check or render a lesson, explain a concept as an animation, or port a Manim scene in this repository.
---

# Framewise

One lesson is one film: `lessons/<name>/main.blood`. A frame is a pure function of time, so there is
no timeline of `play` calls. You describe the picture at time `t`.

## Setup

Runs on macOS 15+ (Apple Silicon), Linux and Windows x64 (experimental). The README's Quick start lists
what each needs. On Windows, type `.\anim.cmd` for `./anim`, and clone with
`git clone -c core.autocrlf=input`. `./anim ui` is macOS only.

Everything below runs inside the Framewise project folder, and all paths are relative to it. If the
current folder has no `./anim`, use `~/framewise`. If that does not exist, tell the user you are
about to download it, then:

```sh
git clone https://github.com/syigen/framewise.git ~/framewise
cd ~/framewise
./anim setup        # fetches the engine; the first build takes a few minutes
```

When you finish a lesson, give the user the full path of the video.

## Workflow

1. Plan the lesson: the one question it answers, then 3 to 5 beats with start times in seconds.
2. `./anim new <name>` (lower_snake_case). It copies `lessons/sine_wave`.
3. Edit `lessons/<name>/main.blood`.
4. `./anim check <name>` and fix every finding until it prints `CLEAN`.
5. `./anim still <name> <frame>` (frame = seconds × 60) and **look at the PNG** in `out/`. Check several
   beats: `CLEAN` does not prove the picture is right. `./anim strip <name>` gives an overview.
6. `./anim render <name>` writes `out/<name>.mp4`. Add `--gif` for `out/<name>.gif` as well (no sound).

`./anim list` shows all lessons. `./anim ui` opens a visual editor.

## A complete lesson

Replace the whole file with this shape. Change the namespace to `bloodshot.<name>`, the title, the
duration and the body of `draw`; keep the rest.

```blood
/// Parabola. The graph of y = x² draws itself.
namespace bloodshot.parabola

@derive(Copy)
pub struct Lesson { pub unused: u8 }

impl bloodshot.Painter for Lesson {
    fn draw(r: Lesson, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        let t = bloodshot.secs(sample.t_ns)
        let ax = framewise.Axes { x: 280.0, y: 130.0, w: 400.0, h: 340.0, x_min: -3.0, x_max: 3.0, y_min: -1.0, y_max: 9.0 }
        v.stack("root", ui.Box { w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut v =>
            framewise.background(mut v)
            let sk = bloodshot.Sketch.new()
            ax.grid(mut sk, 1.0, 1.0, framewise.anim(t, 0.3, 1.0))
            ax.plot(mut sk, { x => x * x }, framewise.linear(t, 1.5, 3.0), framewise.YELLOW)
            framewise.strokes(mut v, "strokes", sk)

            let title = bloodshot.TextSpec { x: 70.0, y: 56.0, size_pt: 34.0, face: ui.FACE_SEMIBOLD, ink: framewise.INK }
            framewise.label(mut v, mut stage, "title", "What does y = x² look like?", title, framewise.anim(t, 0.0, 0.8))
        }
    }
}

priv fn film() -> bloodshot.Scene<Lesson> fails { bloodshot.Error } {
    framewise.film("Parabola", 6, Lesson { unused: 0u8 })?
}

priv fn bind_controls(mut _p: bloodshot.FilmParams) -> Result<u8, bloodshot.Error> { .Ok(0u8) }

priv fn build_film(_s: u8) -> Result<bloodshot.Scene<Lesson>, bloodshot.Error> {
    try { .Ok(film()?) } catch { e => .Err(e) }
}

pub fn main() -> u8 {
    provide { bloodshot.FilmHost } {
        bloodshot.run_parametric_cli(std.os.args(), bind_controls, build_film)
    }
}
```

## Library

Everything is in `lib/` under `framewise`. Read the file before using something not listed here.

| Need | Use | File |
|---|---|---|
| Progress 0..1 | `anim(t, start, dur)` eased, `linear(...)`, `run(..., Rate.Smooth)`, `lerp` | `timing`, `rate` |
| Axes and graphs | `Axes.at`, `.grid`, `.plot`, `.vector`, `.graph`, `.area`, `.riemann`, `.field`, `.bar` | `axes`, `graphing` |
| Text | `label` (top-left, rises in), `text_at` (centred, fades), `write`, `retype`, `letters` (per letter) | `draw`, `stage`, `text` |
| Headings and lists | `title`, `bullets` | `text` |
| Numbers | `decimal`, `ax.numbers`, `line_numbers` | `text` |
| Code listing | `code(mut v, mut stage, key, lines, left, top, size, p, mark)` | `text` |
| Tables and matrices | `Table.of`, `Matrix.of`, then `.draw`, `.cell_box`, `.row_box` | `table`, `matrix` |
| Equations | `tex(mut v, mut stage, key, "\\frac{-b}{2a}", centre, size, p)` | `tex` |
| Fading a whole section | `fade_begin(v, mut stage, presence(t, start, end))` ... `fade_end(v, mut stage)` | `text` |
| Shapes | `Mobject.circle`, `.square`, `.polygon`, `.arrow`, `.brace`, ... then `.stroked`, `.filled`, `.draw(mut v, key)` | `mobject` |
| Shape animation | `.create(p)`, `.fade_in(p)`, `.grow(p)`, `.morph(to, p)`, `.indicate(p)` | `mobject` |
| Angles and tips | `Mobject.angle(seg(a, b), seg(c, d))`, `.right_angle`, `angle_value`, `.tipped(.Stealth)` | `geometry` |
| Labels on shapes | `boxed_label`, `labeled_line`, `labeled_arrow`, `labeled_shape` | `geometry` |
| Drawing the eye | `VGroup.flash(at, p)`, `Mobject.circumscribe(m.bounds(), p)`, `.focus_on`, `.passing_flash` | `effects` |
| A presenter's laser pointer | `Laser.new().point(at, start, hold).underline(a, b, start, dur).circle(rect, start, dur)`, then `.draw(mut v, "laser", t)` last, over everything (see `lessons/laser_pointer`) | `pointer` |
| Matching and bending | `VGroup.morph_matching`, `.homotopy`, `.complex_homotopy`, `.phase_flow` | `effects` |
| Groups and layout | `VGroup.new()`, `.push`, `.arrange(dx, dy, buff)`, `.arrange_in_grid(cols)`, `.create(p, lag)`, `.draw` | `group` |
| Order of animations | `lagged(p, i, n, lag)`, `Play.at(t).play(dur)`, `.also`, `.wait` | `compose` |
| Changing values | `Tracker.new(v).to(v2, start, dur)`, `Mobject.traced(f, from, to)`, `integrate(rate, from, to)` | `compose` |
| Manim coordinates | `mp(x, y)`, `UNIT`, `Camera` | `stage` |
| 3D without an engine | `Scene3`, `Orbit`, `p3` | `three` |
| Solids | `Scene3.sphere`, `.cube`, `.cylinder`, `.cone`, `.torus`, styled by a `Skin` | `solids` |
| Polyhedra | `Polyhedron.cube()`, ..., `.hull(points)`, then `Scene3.polyhedron` | `polyhedron` |
| 3D axes with numbers | `Space`, `.at`, `Scene3.space`, then `.numbers` after `Scene3.draw` | `space` |
| Graphs of vertices and edges | `Graph.new(n, edges, directed)`, `.circular`, `.spring`, `.tree`, `.partite`, `.between`, `.draw` | `network` |
| Magnifying part of the picture | `Zoom { at, w, h, to, zoom }`, then `.draw(mut v, key, group, p)` | `zoom` |
| Vectors and matrices on a plane | `Plane`, `Linear`, `LinearScene` | `vectors` |
| Probability as areas | `SampleSpace.new`, `.divide_vertically`, `.area`, `.braced` | `probability` |
| SVG drawings | `svg_file(path, centre, height)` gives a `VGroup` | `svg` |
| Pictures | `Picture.load`, `.from_pixels`, `.draw(mut stage, centre, height, alpha)` | `image` |
| Sound and sections | `add_sound`, `Section`, then `film_with(..., Media { ... })` | `sound`, `film` |
| A lesson's own files | `asset("<lesson>", "file")`, kept in `lessons/<lesson>/` | `image` |
| Path-traced 3D | `film_3d`, or `film_3d_with` for sound and sections (see `lessons/qubit`) | `film` |
| Colours | `BG INK AXIS GRID BLUE YELLOW GREEN RED PURPLE ORANGE PINK TEAL MAROON GOLD`, shades `BLUE_A`..`BLUE_E` etc. | `palette`, `theme` |

Working examples to copy from: `lessons/sine_wave`, `shapes`, `integral`, `fields`, `text_*`, `compose_groups`, `compose_tracker`, `scenes_*`, `space_*`, `assets_*` and `manim_*`.

## Themes

`dark` (default), `light`, `chalkboard`, `neon` and `blue_glow`; `./anim themes` lists them. `THEME=light ./anim still NAME 240`
tries one; a `lessons/<name>/theme` file holding the name sets it for good. Use the named colours
(`INK`, `BG`, `BLUE`, ...) so a lesson follows its theme. `WHITE`, `BLACK`, the greys, the shades and
your own `ui.Color` values stay the same in every theme. A new theme is a copy of `lib/palette.blood`
in `themes/`. Call `framewise.glow(mut stage)` once in `draw` so that themes with `GLOW` can glow.
Check a lesson again after changing its theme.

## Rules and limits

- No wall clock, randomness or state carried between frames.
- The stage is 960×540 points, y down (`Axes` flips it so maths y is up). Output is 1080p60.
- Call `fade_begin` only while something is fading if other text is drawn outside the layer: a
  layer held at opacity 1 can dim that text. `./anim check` does not report it.
- Every `key` passed to a drawing call must be unique within a frame.
- One `Sketch` holds 384 strokes and drops the rest; a plotted curve uses 120. Use a second sketch
  with its own `strokes` key when you need more.
- No real LaTeX. `tex` lays out a subset (listed at the top of `lib/tex.blood`); plain text takes
  Unicode (`x²`, `θ`, `vₓ`).
- Lessons are silent unless given sounds. `./anim render <name> --beat <section>` renders one section.
- A lesson that reads or writes files can't use `run_parametric_cli`, whose builder may not. Build the
  film in `main` and pass it to `show`, as `lessons/assets_svg` does.
- Don't edit `vendor/bloodshot`. For engine APIs see `vendor/bloodshot/skills/bloodshot`.
- The engine pins its own Blood version. Trust the compiler over newer language docs.
