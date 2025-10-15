# Penguin vs Crab Battle Game

A turn-based battle game built with Pygame where a penguin fights an AI-controlled crab. Both characters sit atop their fortresses and fire arrows at each other using physics-based ballistic trajectories.

## Features

- **Turn-based combat**: Players alternate turns firing arrows
- **Physics-based arrows**: Realistic ballistic trajectory with gravity
- **Mouse controls**: 
  - Move mouse up/down to adjust firing angle
  - Hold right mouse button to charge power
  - Click left mouse button to fire (only when right button is held)
- **Health system**: Both characters have 3 HP, fortresses have 100 HP
- **AI opponent**: Smart crab that calculates optimal shots
- **Visual feedback**: Power meter, trajectory preview, health bars

## Installation

This project uses Poetry for dependency management. Install dependencies with:

```bash
poetry install
```

## Running the Game

```bash
poetry run python main.py
```

## How to Play

1. **Aiming**: Move your mouse up and down to adjust the firing angle
2. **Charging**: Hold the right mouse button to charge power (yellow bar fills up)
3. **Firing**: Click the left mouse button while holding right button to fire
4. **Strategy**: Try to hit the crab directly (3 hits to win) or destroy its fortress
5. **Defense**: The AI crab will fire back at you - avoid getting hit!

## Game Rules

- **Win conditions**: 
  - Hit the crab 3 times directly
  - Destroy the crab's fortress
- **Lose conditions**:
  - Get hit by the crab 3 times
  - Your fortress gets destroyed
- **Turn system**: Player shoots first, then AI shoots

## Controls

- **Mouse movement**: Adjust firing angle
- **Right mouse button (hold)**: Charge power
- **Left mouse button**: Fire arrow (only when right button is held)
- **R key**: Restart game (when game over)

## Technical Details

- Built with Pygame and Python
- Physics simulation using kinematic equations
- AI uses trajectory calculation with accuracy modifiers
- Turn-based gameplay with visual feedback
