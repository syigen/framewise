# Education animation

Maths and science lessons as code, in Blood, rendered by Bloodshot (`vendor/bloodshot`, a submodule).

- `lib/` is the shared library (`namespace bloodshot.edu`). `lessons/<name>/main.blood` is one film.
- Run `./anim check <name>` until it prints `CLEAN`, then `./anim still <name> <frame>` and look at it.
- Load the `bloodshot` skill for engine APIs and the `blood` skill for the language.
- Bloodshot pins Blood 0.0.23 in `vendor/bloodshot/.toolchain`; the global `blood` may be newer.
  The `blood` skill describes a newer release, so trust the compiler where they differ.
- Don't edit `vendor/bloodshot`. `src/examples/studies/` there is generated from `lib/` and `lessons/`.
- A frame is a pure function of time: no wall clock, randomness or state carried between frames.
