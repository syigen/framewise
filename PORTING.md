# Porting Manim Community to Blood

Source: https://github.com/ManimCommunity/manim (MIT). We reimplement its features in `lib/`; no Python
runs here. "Done" means written and drawn by at least one lesson; "written" means it compiles but no
lesson has exercised it yet.

## Done

| Manim | Here | Lesson |
|---|---|---|
| `VMobject` stroke and fill, holes, concave fill | `Mobject` (`lib/mobject.blood`) | shapes |
| `Circle`, `Annulus`, `Sector`, `Square`, `Rectangle`, `RoundedRectangle`, `RegularPolygon`, `Triangle`, `Star`, `Arrow`, `Brace` | `Mobject.*` | shapes |
| `Create`, `DrawBorderThenFill`, `FadeIn`, `GrowFromCenter`, `GrowArrow`, `SpinInFromNothing`, `Transform`, `ApplyWave`, `Indicate` | `create`, `draw_then_fill`, `fade_in`, `grow`, `grow_from`, `spin_in`, `morph`, `wave`, `indicate` | shapes |
| `NumberPlane`, `Axes`, `ParametricFunction`, `NumberLine` (ticks only), `BarChart`, `ArrowVectorField`, area, Riemann rectangles | `lib/graphing.blood` | integral, fields |
| `Union`, `Intersection`, `Difference`, `Exclusion` | `Mobject.merge` | manim_booleans |
| `Matrix` brackets | `lib/matrix.blood` | qubit |
| `Write`, `Unwrite`, per-letter transforms (`TransformMatchingTex` by letter) | `write`, `letters`, `retype` (`lib/text.blood`) | text_writing |
| `DecimalNumber`, `Integer`, automatic axis and number line numbers | `decimal`, `Axes.numbers`, `line_numbers` | text_writing, text_math |
| `Title`, `BulletedList`, `FadeOut` of a whole section | `title`, `bullets`, `fade_begin`, `presence` | text_writing |
| `Code` with line numbers, colouring, typing and a highlighted line | `code` | text_tables |
| `Table`, `Matrix` objects with cell, row and column boxes | `Table` (`lib/table.blood`), `Matrix` (`lib/matrix.blood`) | text_tables |
| `VGroup`, `arrange`, `arrange_in_grid`, `set_color_by_gradient` | `VGroup` (`lib/group.blood`) | compose_groups |
| `AnimationGroup`, `LaggedStart`, `Succession`, `play` and `wait` | `lagged`, `Play` (`lib/compose.blood`), `VGroup.create`, `.grow`, `.morph` | compose_groups |
| `ValueTracker`, `TracedPath` with `dissipating_time`, updaters | `Tracker`, `Mobject.traced`, `integrate` | compose_tracker |
| `MathTex`: scripts, fractions, roots, integrals, sums, limits, brackets, colour, nesting | `tex` (`lib/tex.blood`), a LaTeX subset | text_math, text_tables |
| Manim's coordinates and frame, `Dot`, filled arrow tip, centred `Text`, `MovingCameraScene` zoom and pan | `lib/stage.blood` | gallery |
| `MathTex` fractions and sums, as Unicode (no LaTeX) | `lib/math.blood` | manim_frame_box, manim_opening |
| `ThreeDScene` camera, `ThreeDAxes`, `Surface` with checkerboard and a light | `lib/three.blood` (painted far to near, no 3D engine) | manim_light_source, manim_surface_plot |
| `Angle`, `RightAngle`, the seven arrow tips and `add_tip` | `angle`, `right_angle`, `angle_abc`, `tip`, `tipped` (`lib/geometry.blood`) | geometry_marks |
| `Label`, `LabeledLine`, `LabeledArrow`, `LabeledPolygram` | `boxed_label`, `labeled_line`, `labeled_arrow`, `labeled_shape` (`lib/geometry.blood`) | geometry_marks |
| `Flash`, `Circumscribe`, `FocusOn`, `ShowPassingFlash` | `VGroup.flash`, `circumscribe`, `focus_on`, `passing_flash` (`lib/effects.blood`) | geometry_effects |
| `TransformMatchingShapes` with `path_arc` | `VGroup.morph_matching` | geometry_effects |
| `Homotopy`, `ComplexHomotopy`, `PhaseFlow` | `homotopy`, `complex_homotopy`, `phase_flow` | geometry_effects |
| Colour shades `BLUE_A` to `PURPLE_E`, greys and pure colours | `lib/theme.blood` | geometry_effects |
| `Graph`, `DiGraph`; circular, spring, tree, partite and manual layouts; `change_layout` | `Graph` (`lib/network.blood`) | scenes_graphs |
| `Polyhedron`, the Platonic solids, `ConvexHull3D` | `Polyhedron`, `Scene3.polyhedron` (`lib/polyhedron.blood`) | scenes_graphs |
| `ZoomedScene` with its pop-out display | `Zoom` (`lib/zoom.blood`) | scenes_zoom |
| `VectorScene`, `LinearTransformationScene`, `apply_matrix` | `Plane`, `Linear`, `LinearScene` (`lib/vectors.blood`) | scenes_vectors |
| `SampleSpace` with braces and labels (bar charts are above) | `SampleSpace` (`lib/probability.blood`) | scenes_zoom |
| `Sphere`, `Cube`, `Cylinder`, `Cone`, `Torus` | `Scene3.sphere`, `.cube`, `.cylinder`, `.cone`, `.torus` (`lib/solids.blood`) | space_solids |
| `ThreeDAxes` with any ranges, and `add_coordinates` | `Space`, `Scene3.space`, `Space.numbers` (`lib/space.blood`) | space_surfaces |
| `SVGMobject` | `svg_file`, `svg_shapes` (`lib/svg.blood`): a `VGroup`, one item per shape | assets_svg |
| `ImageMobject`, from a file or an array | `Picture.load`, `Picture.from_pixels` (`lib/image.blood`) | assets_images, manim_gradient_image |
| `add_sound` | `add_sound`, then `film_with` (`lib/sound.blood`, `lib/film.blood`) | assets_sound |
| `next_section` and saving sections | `Section`, then `./anim render NAME --beat SECTION` | assets_sound |
| Surfaces and solids that pass through each other | `Scene3.draw` cuts them (`lib/three.blood`, `lib/depth.blood`) | space_surfaces, space_solids |

Written, not yet exercised: the other rate functions (`lib/rate.blood`), `Ellipse`, `Line`, `Dot`,
`Polygon`, `Arc`, `DoubleArrow`, `DashedLine`, `Wiggle`, and `shift`, `move_to`, `next_to`, `stretch`,
`rotate`, `map`, and `VGroup`'s `scale`, `colored`, `move_to`, `fade_in` and `draw_then_fill`.

All 27 examples in [Manim's gallery](https://docs.manim.community/en/stable/examples.html) are ported,
one `lessons/manim_*` each, and rendered into `examples/`. Some are approximations: the zoomed view and
its image are drawn as grids of rectangles, and formulas are Unicode text.

## To do

Every planned stage is ported.

Manim's CLI, config, plugins, OpenGL/Cairo renderers and caching are replaced by `./anim` and Bloodshot.

## Differences and limits

- There is no scene timeline. An animation is a method taking progress: `shape.create(run(t, 2.0, 1.0))`.
- There are no updaters that change an object each frame: compute it from `t`, from a `Tracker`, or with
  `integrate` where Manim would add up `dt`. A `VGroup` is flat: it holds mobjects, not text or other groups.
- Coordinates are stage points (960x540, y down); `Axes.at` converts from maths units.
- There are no glyph outlines, so `write` fades and lifts each letter instead of tracing it.
- `tex` covers the subset listed at the top of `lib/tex.blood`. Variables are upright, not italic: the
  renderer draws the italic face upright.
- A frame holds 4096 triangles, shared by every fill. A canvas holds 128 triangles and 256 strokes, and
  `./anim check` does not report what a full one drops, so look at stills of busy scenes.
- `morph` pairs contours in order and draws the in-between outline as 96 straight segments each.
- Text has no outlines, so `morph_matching` matches shapes only; use `retype` for letters.
- `tipped` is for one open curve. `circumscribe` takes `bounds()`, so text needs its box worked out.
- `pole` searches a grid rather than running Manim's polylabel, so on a shape with two nearly equal
  widest parts it may pick the other one.
- `Graph` has no Kamada-Kawai, spectral, shell, planar or random layout, and does not draw an edge
  from a vertex to itself. `spring` starts from a circle, so it will not match Manim's positions.
- `Zoom` magnifies mobjects, not text or images.
- The SVG parser reads shapes, groups and transforms with flat fills and strokes. Text, gradients, CSS
  classes and `defs` are refused. Fills are even-odd, so overlapping loops in one path leave a hole.
- Images cannot rotate, and cover the fills of shapes; outlines and text stay on top.
- Sounds are WAV files. Sections are render ranges: each is rendered when asked for, by name.
- A lesson that reads or writes files builds its film in `main` and runs it with `show`.
- `Scene3.draw` compares every pair of faces that overlap on screen, so its cost grows with the square
  of the face count. Keep meshes coarse: cut faces and outlines also count towards the 4096 triangles.
- Faces of one surface or solid are not cut against each other, so a surface that passes through
  itself paints wrongly.
- Faces that overlap in a ring (each in front of the next) have no right order and are not cut.
- 3D axis numbers are flat text on top of the picture; surfaces do not hide them.
- Curve joints in thick outlines can show faint ticks.
