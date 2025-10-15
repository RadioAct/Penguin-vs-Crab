#!/usr/bin/env python3
"""
Penguin vs Crab Battle Game
A turn-based battle game where a penguin fights an AI-controlled crab.
"""

import pygame
import sys
from game import Game

def main():
    """Main entry point for the game."""
    # Initialize pygame
    pygame.init()
    
    try:
        # Create and run the game
        game = Game()
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        sys.exit(1)
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()
