# Framewise

**Maths and science lessons, written as code and rendered as video.**

Built with the [Blood](https://github.com/anomalyco/blood) programming language and the
[Bloodshot](https://github.com/anomalyco/bloodshot) film engine.

Framewise is for teachers, students and creators who want clear animated explanations, in the style
of [Manim](https://github.com/ManimCommunity/manim). You write a small program that says what the screen
shows, and Framewise turns it into an MP4. You can also ask an AI tool to write it for you.

Watch some results:
[damped pendulum](examples/damped_pendulum.mp4) ·
[sine and the unit circle](examples/manim_sine_unit_circle.mp4) ·
[area under a graph](examples/manim_graph_area.mp4) ·
[3D surface](examples/manim_surface_plot.mp4) ·
[all examples](examples/)

## The idea

A video is a row of pictures, called frames. Framewise asks you one question:

> **What should the screen look like at time `t`?**

Your answer is a function. Give it a time and it draws that moment.

```blood
let t = bloodshot.secs(sample.t_ns)                        // seconds since the film began

ax.grid(mut sk, 1.0, 1.0, framewise.anim(t, 0.3, 1.0))  // grid appears, 0.3 s to 1.3 s
ax.plot(mut sk, { x => x * x }, framewise.linear(t, 1.5, 3.0), framewise.YELLOW)
                                                           // curve draws itself, 1.5 s to 4.5 s
```

`anim` and `linear` turn the time into **progress**, a number from 0 (not started) to 1 (finished).
`anim` starts and ends gently; `linear` moves at a constant speed.

There is no list of "play this, then play that". This has practical benefits:

- **Any frame can be drawn on its own.** To see what happens at 4 seconds, render only that frame.
- **The same code always gives the same picture.** No clock, randomness or leftover state is involved.
- **Changing the timing is easy.** Change a start time or a duration; nothing else has to move.
- **Lessons are plain text.** You can review them, compare versions and reuse parts.

## How it works

```mermaid
flowchart LR
    A["Your lesson<br/>lessons/name/main.blood"] --> C["Bloodshot<br/>rendering engine"]
    B["Framewise library<br/>axes, shapes, text"] --> C
    C --> D["Check every frame"]
    C --> E["One picture (PNG)"]
    C --> F["Video (MP4)"]
```

- **[Blood](https://github.com/anomalyco/blood)** is the programming language lessons are written in.
- **[Bloodshot](https://github.com/anomalyco/bloodshot)** is the engine that draws the frames.
- **Framewise** adds what lessons need: graphs, shapes, formulas, timing and a shared colour theme.

## Quick start

Install what your system needs:

**macOS** (Apple Silicon, macOS 15 or later)

- Xcode Command Line Tools (`xcode-select --install`)
- `ffmpeg` for video checks (`brew install ffmpeg`)

**Linux** (x86_64 or arm64)

- A Vulkan driver, Clang, FFmpeg 8 or later with development headers, and the libraries listed in
  [Bloodshot's Linux setup](vendor/bloodshot/docs/setup.md#linux-headless). Some distributions still ship
  an older FFmpeg.
- [wgpu-native v29.0.1.1](https://github.com/gfx-rs/wgpu-native/releases/tag/v29.0.1.1), extracted to
  `~/.local/opt/wgpu-29`
- `./anim setup` lists anything still missing.

**Windows** (x64, experimental)

- [Git for Windows](https://git-scm.com/download/win)
- LLVM 19 or later
- Visual Studio C++ Build Tools (x64) and the Windows 10 or 11 SDK
- Clone with `git clone -c core.autocrlf=input <repository>`
- Type `.\anim.cmd` wherever this page says `./anim`. `setup` downloads FFmpeg and the other libraries.

Then, inside the project folder:

```sh
./anim setup                  # once: fetches and prepares the engine
./anim list                   # see the available lessons
./anim render sine_wave       # make out/sine_wave.mp4
./anim render sine_wave --gif # also make out/sine_wave.gif
```

The first build takes a few minutes.

## Make your own lesson

```sh
./anim new pendulum           # 1. create a lesson (a copy of the sine wave one)
                              # 2. edit lessons/pendulum/main.blood
./anim check pendulum         # 3. look for problems in every frame, until it says CLEAN
./anim still pendulum 240     # 4. look at one frame (240 = 4 seconds) -> out/
./anim preview pendulum       # 5. scrub through the film in a window (macOS only)
./anim render pendulum        # 6. make the video (1080p, 60 fps) -> out/
```

A good lesson answers **one question** in a few steps. For example, *Where does a sine wave come
from?* shows a circle, moves a point round it, and traces the point's height into a wave.

## Themes

A theme is the set of colours a lesson is drawn in: `dark` (the default), `light`, `chalkboard`, `neon` or `blue_glow`.
`neon` and `blue_glow` also glow, in lessons that call `framewise.glow(mut stage)` once in `draw`.

```sh
THEME=light ./anim still pendulum 240        # try a theme -> out/pendulum-light-f240.png
echo chalkboard > lessons/pendulum/theme     # keep it for this lesson
./anim themes                                # list them
```

The same lesson in each theme:
[dark](examples/themes_dark.mp4) ·
[light](examples/themes_light.mp4) ·
[chalkboard](examples/themes_chalkboard.mp4) ·
[neon](examples/themes_neon.mp4) ·
[blue glow](examples/themes_blue_glow.mp4)
([its code](lessons/themes/main.blood)).

To make your own, copy `lib/palette.blood` to `themes/<name>.blood` and change the colours.

## Look before you render

A full render takes the longest, so look at the lesson first:

| Command | What you get |
|---|---|
| `./anim preview <name>` | A window where you scrub through the film (macOS only) |
| `./anim still <name> <frame>` | One frame as a picture in `out/` |
| `./anim strip <name>` | A sheet of frames from across the whole film, in `out/` |

The preview does not reload when you edit a lesson. Close the window and run the command again.

## Use it with AI tools

You don't have to write the code yourself.
[skills/framewise/SKILL.md](skills/framewise/SKILL.md) teaches an AI coding tool how to make lessons.

- **Claude Code** loads it automatically in this folder.
- **Tools that read `AGENTS.md`** are pointed to it.
- **Any other assistant:** give it that file.

You don't need to clone this repository yourself. Install the skill, and the AI downloads and sets
up Framewise in `~/framewise` the first time you ask for a lesson.

```sh
# Claude Code
mkdir -p ~/.claude/skills/framewise
curl -fsSL https://raw.githubusercontent.com/syigen/framewise/main/skills/framewise/SKILL.md \
  -o ~/.claude/skills/framewise/SKILL.md

# Codex
mkdir -p ~/.agents/skills/framewise
curl -fsSL https://raw.githubusercontent.com/syigen/framewise/main/skills/framewise/SKILL.md \
  -o ~/.agents/skills/framewise/SKILL.md
```

Then ask in plain words:

> Make a 20 second lesson that shows why the area of a circle is πr².

Check the result yourself, both the picture and the maths, before you teach with it.

## Lesson Studio

Prefer not to write code? `./anim ui` opens Lesson Studio, a window (macOS only) where you can:

1. Make a lesson.
2. Add steps: text, axes, curve, moving dot, dot, arrow, line or circle.
3. Drag them on the preview and set when each one appears.
4. Check and render.

Studio lessons are saved in `lessons/<name>/lesson.json`. Their `main.blood` is generated from that file,
so change them in the studio. Hand-written lessons can be checked and rendered there, but not edited.
Text animation in the preview is approximate; the rendered video is exact.

## What's in the project

| Folder or file | What it holds |
|---|---|
| `lessons/` | One folder per film |
| `lib/` | The shared building blocks (`framewise`) |
| `examples/` | Rendered videos |
| `studio/` | Lesson Studio |
| `skills/` | Instructions for AI tools |
| `vendor/bloodshot/` | The engine (a Git submodule; don't edit it) |
| `anim` | The command you run |

Good lessons to read first: `sine_wave` (the basics), `shapes`, `integral`, `fields`, and `qubit` (3D).

## Coming from Manim

| Manim | Framewise |
|---|---|
| `class X(Scene)` / `construct` | `impl bloodshot.Painter` / `draw`, called once per frame |
| `self.play(..., run_time=1)` at time 2 | `let p = framewise.anim(t, 2.0, 1.0)`, then pass `p` to what you draw |
| `Axes`, `axes.plot` | `framewise.Axes`, `.grid`, `.plot` |
| `Arrow`, `Dot` | `axes.vector`, `framewise.dot` |
| `Text`, `Write` | `framewise.label`, `.write` |
| `VGroup`, `LaggedStart`, `ValueTracker`, `TracedPath` | `framewise.VGroup`, `.lagged`, `.Tracker`, `.Mobject.traced` |
| `MathTex`, `Table`, `Matrix`, `Code` | `framewise.tex`, `.Table`, `.Matrix`, `.code` |
| `Circle`, `Square`, `Star`, ... | `framewise.Mobject.circle(...)`, then `.draw(mut v, key)` |
| `Create`, `Transform`, `FadeIn` | `.create(p)`, `.morph(to, p)`, `.fade_in(p)` |
| `rate_func` | `framewise.run(t, start, dur, framewise.Rate.Smooth)` |

Every example in Manim's gallery is ported as `lessons/manim_*`. [PORTING.md](PORTING.md) lists what is
ported and what is still to do.

## Drawings, pictures and sound

A lesson can load its own files from its folder: an [SVG drawing](examples/assets_svg.mp4), a
[picture](examples/assets_images.mp4) and [WAV sounds, in named sections](examples/assets_sound.mp4).
`./anim render assets_sound --beat bounces` renders one section.

## GIFs

Add `--gif` to get a looping GIF next to the MP4, without sound. It is 960 pixels wide at 20 frames a
second; change that with `GIF_WIDTH` and `GIF_FPS`, for example
`GIF_WIDTH=640 ./anim render sine_wave --gif`.

## Equations

`framewise.tex` lays out a subset of LaTeX with no LaTeX installed: powers and subscripts, fractions,
roots, integrals, sums, products, limits, brackets, Greek letters and colours. An unknown command shows
in red. See `lessons/text_math`.

For full LaTeX (with `amsmath`), write one `name: LaTeX` per line in `lessons/<name>/equations.txt`:

```
area: A = \Y{\pi} r^2
```

Then run `python3 tools/equations.py lessons/<name>`. It writes `equations.blood` beside the lesson.
Read it with `framewise.load_equations(EQUATIONS)` and draw it with `.label` or `.draw_line`, which moves
the matching symbols from one step to the next. `\Y`, `\B`, `\R`, `\O` and `\G` colour a part yellow, blue,
red, orange or green. The tool needs `latex` and `kpsewhich` on your PATH, only when an equation changes.

## 3D lessons

For graphs and solids, use `framewise.Scene3`: it draws spheres, cubes, cylinders, cones, tori,
surfaces and numbered axes at 60 fps, including ones that pass through each other. See
[solids](examples/space_solids.mp4), [a plane cutting a bowl](examples/space_surfaces.mp4),
[conic sections](examples/space_conics.mp4), [a helix and its shadows](examples/space_helix.mp4) and
[the level curves of a saddle](examples/space_saddle.mp4).

For lit, photographic 3D:

`lessons/qubit` goes from the ket to the density matrix, builds the Bloch ball from it and compares
pure with mixed states, with sound, rendered with path tracing (a method that simulates light). To make your own, use `framewise.film_3d`
(1080p, 30 fps; `film_3d_with` adds sound and sections) with a `bloodshot.Geometry3D`, draw into `stage.scene3d`, and place 2D labels on 3D
points with `camera.finder(aspect).project(point, aspect)`. `lib/matrix.blood` has `brackets`, `fixed2`
and `complex` for vectors and matrices. A frame takes about a second to render on an M4.

## Limits

- **LaTeX is partial when typed into a lesson.** `framewise.tex` covers common maths (see
  [Equations](#equations)). For anything else, convert it first with `tools/equations.py`.
- **Lines per drawing layer.** One sketch holds 384 strokes and drops the rest; a plotted curve uses 120.
  Use a second sketch with its own `strokes` key when a scene needs more.
- **Sinhala and other shaped scripts.** `write` uncovers the line from left to right and `retype` fades one
  line into the next, so letters keep their shapes (see `lessons/sinhala`). Centring is measured for Sinhala
  and is rough for Tamil and Hindi. A right-to-left line fades in.
- **Sound** is WAV files placed by time with `add_sound`; there is no text to speech.

## License

Framewise is under the [Apache License 2.0](LICENSE). Bloodshot, in `vendor/bloodshot`, keeps its own
MIT license.

## Credits

The Manim ports are based on [Manim Community](https://github.com/ManimCommunity/manim) (MIT); see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
