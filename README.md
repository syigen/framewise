# Framewise

Manim-style maths and science animations, written in [Blood](https://github.com/anomalyco/blood)
and rendered with [Bloodshot](https://github.com/anomalyco/bloodshot).

Needs macOS 15+ on Apple Silicon with Xcode Command Line Tools, and `ffmpeg` for video checks.

```sh
./anim setup                  # once per clone
./anim list                   # lessons
./anim new pendulum           # start a lesson from the sine wave one
./anim check pendulum         # verify every frame on the CPU
./anim still pendulum 240     # one frame -> out/
./anim render pendulum        # 1080p60 MP4 -> out/
```

The first build takes a few minutes.

## Use it with AI tools

[skills/framewise/SKILL.md](skills/framewise/SKILL.md) teaches a coding agent to make lessons. Claude Code
loads it from `.claude/skills/`; tools that read `AGENTS.md` are pointed to it. With any other assistant,
give it that file. Then ask for a lesson, such as "make a lesson on why the sky is blue".

## Studio

`./anim ui` opens Lesson Studio, a native window written in Blood (`studio/`). Make a lesson, add steps
(text, axes, curve, moving dot, dot, arrow, line, circle), drag them on the preview, set when each
appears, then check and render. An exact frame or finished video opens in the default macOS app.

A studio lesson is `lessons/<name>/lesson.json`; its `main.blood` is generated from it, so edit it in the
studio. Hand-written lessons can be checked and rendered there but not edited. The preview draws shapes
with the same code as the film (`lib/design.blood`); only the text animation is approximated.

## Coming from Manim

| Manim | Here |
|---|---|
| `class X(Scene)` / `construct` | `impl bloodshot.Painter` / `draw`, called once per frame |
| `self.play(..., run_time=1)` at time 2 | `let p = bloodshot.edu.anim(t, 2.0, 1.0)`, then pass `p` to a mark |
| `Axes`, `axes.plot` | `bloodshot.edu.Axes`, `.grid`, `.plot` |
| `Arrow`, `Dot` | `axes.vector`, `bloodshot.edu.dot` |
| `Text`, `Write` | `bloodshot.edu.label` |
| `Circle`, `Square`, `Star`, ... | `bloodshot.edu.Mobject.circle(...)`, then `.draw(mut v, key)` |
| `Create`, `Transform`, `FadeIn` | `.create(p)`, `.morph(to, p)`, `.fade_in(p)` |
| `rate_func` | `bloodshot.edu.run(t, start, dur, bloodshot.edu.Rate.Smooth)` |

Every example in Manim's gallery is ported as `lessons/manim_*`, with videos in `examples/`.
`lessons/shapes`, `integral` and `fields` show these. [PORTING.md](PORTING.md) lists what is ported and what
is still to do.

There is no timeline of `play` calls: you describe the picture at time `t`, so any frame can be
rendered alone.

## Limits

- No LaTeX. Equations are Unicode text (`y = sin θ`, `x²`, `vₓ`). `lib/math.blood` stacks
  fractions and sums, but there is no general equation layout.
- One sketch holds 384 strokes and drops the rest. A plotted curve uses 120. Use a second sketch
  and a second `strokes` key when a scene needs more.
- Lessons are silent. See the `bloodshot` skill's sound reference to add narration or effects.

## 3D lessons

`lessons/qubit` is a path-traced Bloch sphere with a state vector, gate matrices and measurement odds.
Use `bloodshot.edu.film_3d` (1080p30) with a `bloodshot.Geometry3D`, draw into `stage.scene3d`, and place
2D labels on 3D points with `camera.finder(aspect).project(point, aspect)`. `lib/matrix.blood` has
`brackets`, `fixed2` and `complex` for vectors and matrices. A frame takes about a second to render on an M4.

## License

Framewise is under the [Apache License 2.0](LICENSE). Bloodshot, in `vendor/bloodshot`, keeps its own
MIT license.

## Credits

The Manim ports are based on [Manim Community](https://github.com/ManimCommunity/manim) (MIT); see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
