# Space Survival

A 3D on-rails space combat game built in Python with raw OpenGL/GLUT. Pilot a spaceship through an endless starfield, dodge incoming asteroids, and shoot down waves of increasingly aggressive alien ships — including armored boss enemies — as the difficulty scales with your score.

## Description

You control a spaceship confined to a 2D movement plane while enemies, bullets, and drifting planets/asteroids populate the 3D space around and in front of you. Survive by dodging alien fire, shooting enemies before they reach you, and managing an energy-based shield for emergency protection. The game also includes an autopilot **cheat mode** that dodges and fires automatically.

## Features

- Procedurally generated starfield (2,000 stars) and drifting asteroid/planet field for a sense of depth and motion
- Custom-built low-poly alien ship and player spaceship models, assembled entirely from OpenGL primitives
- Two enemy types — regular aliens and rotating **boss** ships — with distinct rendering and behavior
- Difficulty scaling: enemy count, movement speed, and player move speed all increase with score
- Energy-based **shield system** (costs energy, grants temporary invulnerability)
- **Barrel roll** maneuver and pulsing engine afterburner effect
- First-person / third-person camera toggle
- Cheat / autopilot mode with automatic dodging and firing
- Live HUD: score, difficulty level, energy, and shield status
- Game-over and instant restart flow (`R`)

## Technologies Used

- **Python 3**
- **PyOpenGL** — OpenGL bindings for Python
- **GLUT** (via PyOpenGL) — windowing, input handling, and the render loop

## Project Structure

```
Space-Survival/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── src/
│   └── space_survival.py   # Game entry point and all game logic
├── assets/                  # No external assets — all visuals are procedural OpenGL primitives
├── screenshots/             # Add gameplay screenshots here
└── docs/
    └── ARCHITECTURE.md      # Notes on code structure
```

## Installation

**Requirements**
- Python 3.8+
- A system with OpenGL/GLUT support (freeglut on Linux, bundled on Windows/macOS)

```bash
git clone https://github.com/skmuntasir/Space-Survival.git
cd Space-Survival
pip install -r requirements.txt
```

On Linux, you may also need the freeglut system library:

```bash
sudo apt install freeglut3-dev
```

On macOS:

```bash
brew install freeglut
```

## How to Run

```bash
python src/space_survival.py
```

A window titled **"Space Survival"** will open.

## Controls

| Key / Input      | Action                                    |
| ----------------- | ------------------------------------------ |
| Arrow Keys         | Move the ship (left/right/up/down)        |
| `Space`            | Fire (disabled while cheat mode is active) |
| `Z`                | Barrel roll                                |
| `S`                | Activate shield (costs energy)             |
| `V`                | Toggle first-person / third-person camera  |
| `C`                | Toggle cheat mode (autopilot dodge + fire) |
| `R`                | Restart after Game Over                    |

## Screenshots

_Add gameplay screenshots to the `screenshots/` folder and reference them here, e.g.:_

```markdown
![Gameplay](screenshots/gameplay.png)
```

## Future Improvements

- Sound effects and background music
- Multiple weapon types / power-up variety
- Persistent high-score leaderboard
- Textured ship and asteroid models

## License

This project is licensed under the [MIT License](LICENSE).

## Author

**Sk Tasrian Muntasir**
[GitHub](https://github.com/skmuntasir) · [LinkedIn](https://linkedin.com/in/skmuntasir)
