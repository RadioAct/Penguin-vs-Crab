import math
import pygame
from typing import List, Tuple, Optional

class Physics:
    """Handles ballistic trajectory calculations and collision detection."""
    
    def __init__(self, gravity: float = 2000):
        self.gravity = gravity
    
    def calculate_trajectory(self, start_x: float, start_y: float, 
                           angle: float, velocity: float, 
                           max_time: float = 10.0, dt: float = 0.01) -> List[Tuple[float, float]]:
        """
        Calculate the trajectory path for an arrow.
        
        Args:
            start_x, start_y: Starting position
            angle: Launch angle in radians
            velocity: Initial velocity
            max_time: Maximum time to simulate
            dt: Time step for simulation
            
        Returns:
            List of (x, y) positions along the trajectory
        """
        trajectory = []
        t = 0
        
        while t <= max_time:
            x = start_x + velocity * math.cos(angle) * t
            y = start_y - velocity * math.sin(angle) * t + 0.5 * self.gravity * t * t
            
            trajectory.append((x, y))
            t += dt
            
            # Stop if arrow goes too far off screen or hits ground
            if x > 1300 or x < -200 or y > 900 or y > start_y + 100:
                break
                
        return trajectory
    
    def check_collision(self, arrow_pos: Tuple[float, float], 
                       target_rect: pygame.Rect) -> bool:
        """
        Check if an arrow position collides with a target rectangle.
        
        Args:
            arrow_pos: (x, y) position of the arrow
            target_rect: pygame.Rect of the target
            
        Returns:
            True if collision detected
        """
        return target_rect.collidepoint(arrow_pos)
    
    def check_ground_collision(self, arrow_pos: Tuple[float, float], 
                              ground_y: float) -> bool:
        """
        Check if arrow has hit the ground.
        
        Args:
            arrow_pos: (x, y) position of the arrow
            ground_y: Y coordinate of the ground
            
        Returns:
            True if arrow hit the ground
        """
        return arrow_pos[1] >= ground_y
