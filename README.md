# Education animation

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

## Coming from Manim

| Manim | Here |
|---|---|
| `class X(Scene)` / `construct` | `impl bloodshot.Painter` / `draw`, called once per frame |
| `self.play(..., run_time=1)` at time 2 | `let p = bloodshot.edu.anim(t, 2.0, 1.0)`, then pass `p` to a mark |
| `Axes`, `axes.plot` | `bloodshot.edu.Axes`, `.grid`, `.plot` |
| `Arrow`, `Dot` | `axes.vector`, `bloodshot.edu.dot` |
| `Text`, `Write` | `bloodshot.edu.label` |

There is no timeline of `play` calls: you describe the picture at time `t`, so any frame can be
rendered alone.

## Limits

- No LaTeX. Equations are Unicode text (`y = sin θ`, `x²`, `vₓ`), so no stacked fractions or integrals.
- One sketch holds 384 strokes and drops the rest. A plotted curve uses 120. Use a second sketch
  and a second `strokes` key when a scene needs more.
- Lessons are silent. See the `bloodshot` skill's sound reference to add narration or effects.

## 3D lessons

`lessons/qubit` is a path-traced Bloch sphere with a state vector, gate matrices and measurement odds.
Use `bloodshot.edu.film_3d` (1080p30) with a `bloodshot.Geometry3D`, draw into `stage.scene3d`, and place
2D labels on 3D points with `camera.finder(aspect).project(point, aspect)`. `lib/matrix.blood` has
`brackets`, `fixed2` and `complex` for vectors and matrices. A frame takes about a second to render on an M4.
