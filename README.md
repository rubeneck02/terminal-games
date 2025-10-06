# retrogamelib

A Python library for creating terminal-based games with the `blessed` library. Includes a game framework and two example games.

## Quick Start

```bash
# Install Poetry if you don't have it
pip install --user poetry

# Install dependencies
poetry install

# Run example games
poetry run python rocketgame.py
poetry run python blockjumper.py
```

## What's Included

### Game Library (`retrogamelib.py`)
- **Game class**: Base class for creating games with game loop, input handling, and entity management
- **Entity system**: Abstract base classes for game objects with collision detection
- **ShapeEntity**: For drawing custom ASCII art shapes
- **RectangleEntity**: For drawing rectangular game objects
- **Built-in properties**: Position, collision detection, terminal size handling

### Example Games

#### 🚀 Rocket Game (`rocketgame.py`)
A space shooter demonstrating:
- Player movement and shooting mechanics
- Enemy spawning
- Collision detection
- Scoring system

**Controls**: 
- `↑`/`↓` - Move up/down
- `Enter` - Shoot/reload
- `q` - Quit

#### 🏃 Block Jumper (`blockjumper.py`)
A dodging game demonstrating:
- Multi-directional movement
- State-based player behavior (normal/jump/recover)
- Progressive difficulty
- Timer-based mechanics

**Controls**:
- `↑`/`↓`/`←`/`→` - Move in all directions
- `Enter` - Jump (temporary invincibility)
- `q` - Quit
