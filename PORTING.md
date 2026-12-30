# Porting Manim Community to Blood

Source: https://github.com/ManimCommunity/manim (MIT). We reimplement its features in `lib/`; no Python
runs here. "Done" means written and drawn by at least one lesson; "written" means it compiles but no
lesson has exercised it yet.

## Done (stages 1 and 2)

| Manim | Here | Lesson |
|---|---|---|
| `VMobject` stroke and fill, holes, concave fill | `Mobject` (`lib/mobject.blood`) | shapes |
| `Circle`, `Annulus`, `Sector`, `Square`, `Rectangle`, `RoundedRectangle`, `RegularPolygon`, `Triangle`, `Star`, `Arrow`, `Brace` | `Mobject.*` | shapes |
| `Create`, `DrawBorderThenFill`, `FadeIn`, `GrowFromCenter`, `GrowArrow`, `SpinInFromNothing`, `Transform`, `ApplyWave`, `Indicate` | `create`, `draw_then_fill`, `fade_in`, `grow`, `grow_from`, `spin_in`, `morph`, `wave`, `indicate` | shapes |
| `NumberPlane`, `Axes`, `ParametricFunction`, `NumberLine` (ticks only), `BarChart`, `ArrowVectorField`, area, Riemann rectangles | `lib/graphing.blood` | integral, fields |
| `Union`, `Intersection`, `Difference`, `Exclusion` | `Mobject.merge` | manim_booleans |
| `Matrix` brackets | `lib/matrix.blood` | qubit |

Written, not yet exercised: the other rate functions (`lib/rate.blood`), `Ellipse`, `Line`, `Dot`,
`Polygon`, `Arc`, `DoubleArrow`, `DashedLine`, `Wiggle`, and `shift`, `move_to`, `next_to`, `stretch`,
`rotate`, `map`.

Examples ported from Manim's gallery, for side-by-side comparison: `lessons/manim_moving_point`,
`manim_brace`, `manim_argmin`, `manim_polygon`, `manim_booleans`.

## To do

| Stage | Contents |
|---|---|
| 3. Text and math | `Text` transforms (Write, per letter), `DecimalNumber`, axis labels, `Code`, `Table`, `Matrix` objects, `Title`, `BulletedList`; LaTeX-like layout for `MathTex` (fractions, roots, integrals, sums) |
| 4. Composition | `VGroup` and `arrange`, `AnimationGroup`, `LaggedStart`, `Succession`, `ValueTracker` helpers, `TracedPath`, updaters as functions of `t` |
| 5. Remaining geometry and effects | `Angle`, `RightAngle`, tips, labelled shapes, `Flash`, `Circumscribe`, `FocusOn`, `ShowPassingFlash`, `TransformMatchingShapes`, homotopies, full colour shades |
| 6. Graphs and scenes | `Graph` and `DiGraph` layouts, `Polyhedron`, `MovingCameraScene`, `ZoomedScene`, `VectorScene`, `LinearTransformationScene`, sampling space and probability |
| 7. 3D | `Surface`, `Sphere`, `Cube`, `Cylinder`, `Cone`, `Torus`, 3D axes, `ThreeDScene` camera moves (on `Geometry3D`) |
| 8. Assets and sound | `SVGMobject`, `ImageMobject`, `add_sound`, sections |

Manim's CLI, config, plugins, OpenGL/Cairo renderers and caching are replaced by `./anim` and Bloodshot.

## Differences and limits

- There is no scene timeline. An animation is a method taking progress: `shape.create(run(t, 2.0, 1.0))`.
- Coordinates are stage points (960x540, y down); `Axes.at` converts from maths units.
- A frame holds 4096 triangles, shared by every fill. `./anim check` did not report fills dropped from a
  full canvas during development, so look at stills of busy scenes.
- `morph` pairs contours in order and draws the in-between outline as 96 straight segments each.
- Curve joints in thick outlines can show faint ticks.
