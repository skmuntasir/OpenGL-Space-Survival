# Architecture Notes

`src/space_survival.py` is a single-module game built around one global
`GameState` object and a set of GLUT callbacks.

## Core pieces

- **`GameState`** — holds all mutable game data: player position, camera
  mode, active bullets/alien bullets/enemies/powerups, score, energy,
  shield state, and difficulty tracking. `reset()` restores it to a fresh
  game without re-generating the starfield.
- **World generation** — `generate_space_objects()` builds the starfield and
  the drifting planet/asteroid field once at startup.
- **Drawing functions** (`draw_space_background`, `draw_player`,
  `draw_alien_ship`, `draw_entities`, `draw_3d_hud`, `draw_text`) — each
  renders one category of object for the current frame.
- **Logic functions** (`fire_bullet`, `spawn_enemy`, `update_logic`) —
  handle cooldown-gated firing, difficulty-scaled enemy spawning, and all
  per-frame physics/collision updates.
- **Input callbacks** (`keyboard_listener`, `keyboard_special`) — registered
  with GLUT, mutate `GameState` in response to player input.
- **`idle()`** — the per-frame update loop; spawns enemies and calls
  `update_logic()`.
- **`show_screen()`** — the GLUT display callback; clears the frame, sets up
  the camera, and calls the draw functions in order.
- **`main()`** — GLUT/window bootstrap; registers all callbacks and starts
  `glutMainLoop()`.

## Why there's no asset pipeline

Every visible object (ships, stars, asteroids, bullets, powerups) is built
from GLUT primitive solids (`glutSolidCube`, `gluSphere`, `gluCylinder`)
combined with matrix transforms — there are no textures, models, or audio
files to manage.
