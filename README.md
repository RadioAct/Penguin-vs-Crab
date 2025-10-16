# Penguin vs Crab Battle Game

A turn-based battle game built with Pygame where a penguin fights an AI-controlled crab. Both characters sit atop their fortresses and fire arrows at each other using physics-based ballistic trajectories.

## Features

- **Turn-based combat**: Players alternate turns firing arrows
- **Physics-based arrows**: Realistic ballistic trajectory with gravity
- **Dual AI systems**: Choose between rule-based AI or reinforcement learning AI
- **Mouse controls**: Intuitive aiming and firing system
- **Health system**: Both characters have 3 HP, fortresses have 100 HP
- **Visual feedback**: Trajectory preview, velocity control, health bars
- **Sprite graphics**: Custom penguin and crab sprites
- **Randomized fortress heights**: Each game starts with randomly sized fortresses (20-50% of screen height)

## Installation

This project uses Poetry for dependency management. Make sure you have Poetry installed on your system.

### Prerequisites

- Python 3.8 or higher
- Poetry (for dependency management)

### Install Dependencies

```bash
poetry install
```

This will install all required dependencies including:
- pygame (game engine)
- numpy (mathematical operations)
- matplotlib (plotting)
- stable-baselines3 (reinforcement learning)
- gymnasium (RL environment)
- torch (machine learning)

## Running the Game

```bash
poetry run python main.py
```

## How to Play

### Objective
Defeat the AI-controlled crab by either:
- Hitting the crab directly 3 times, OR
- Destroying the crab's fortress (100 HP)

### Controls

- **Mouse Movement**: Move your mouse up and down to adjust the firing angle
- **Mouse Wheel**: Scroll up/down to adjust the maximum velocity (power) of your shot
- **Left Mouse Click**: Fire an arrow at the current angle and velocity
- **T Key**: Toggle between rule-based AI and reinforcement learning AI
- **R Key**: Restart the game (when game over)

### Gameplay

1. **Your Turn**: 
   - Move your mouse to aim (you'll see a white trajectory line)
   - Use mouse wheel to adjust shot power (velocity bar at top-left)
   - Click to fire when you're ready

2. **AI Turn**: 
   - The crab will automatically calculate and fire its shot
   - Watch out for incoming arrows!

3. **Strategy Tips**:
   - Aim for the crab directly for a quick win (3 hits)
   - Target the fortress for a more strategic approach
   - Use higher velocities for longer shots
   - Lower velocities work better for close targets
   - Each game has randomly sized fortresses - adapt your strategy accordingly!

### Visual Indicators

- **White trajectory line**: Shows where your arrow will go
- **Red crosshair**: Marks the end of your trajectory
- **Velocity bar** (top-left): Shows current shot power
- **Health bars**: Display above each character and fortress
- **Turn indicator**: Shows whose turn it is
- **AI type indicator**: Shows which AI you're fighting

## Game Rules

### Win Conditions
- Hit the crab 3 times directly (crab has 3 HP)
- Destroy the crab's fortress (fortress has 100 HP)

### Lose Conditions
- Get hit by the crab 3 times (penguin has 3 HP)
- Your fortress gets destroyed (fortress has 100 HP)

### Turn System
- Player (penguin) shoots first
- AI (crab) shoots second
- Turns alternate until someone wins

## AI Types

The game features two different AI opponents:

1. **Rule-based AI** (default): Uses mathematical calculations to determine optimal shots
2. **Reinforcement Learning AI**: Uses a trained neural network (press T to toggle)

## Technical Details

- **Engine**: Pygame
- **Physics**: Realistic ballistic trajectory simulation with gravity
- **AI**: Dual AI system with rule-based and machine learning approaches
- **Graphics**: Custom sprites with fallback to geometric shapes
- **Performance**: 60 FPS gameplay with smooth physics simulation

## File Structure

- `main.py` - Game entry point
- `game.py` - Main game logic and state management
- `entities.py` - Game entities (characters, fortresses, arrows)
- `physics.py` - Physics simulation
- `ai.py` - Rule-based AI implementation
- `rl_ai.py` - Reinforcement learning AI
- `rl_env.py` - RL training environment
- `train_rl_ai.py` - AI training script
- `penguin.png` / `crab.png` - Character sprites
