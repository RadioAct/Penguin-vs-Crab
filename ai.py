import math
import random
from typing import Tuple, Optional

class AI:
    """AI controller for the crab opponent."""
    
    def __init__(self, accuracy: float = 0.7):
        self.accuracy = accuracy  # 0.0 = very inaccurate, 1.0 = perfect aim
        self.difficulty = 0.5  # 0.0 = easy, 1.0 = hard
    
    def calculate_shot(self, crab_pos: Tuple[float, float], 
                      target_pos: Tuple[float, float], 
                      target_rect, physics) -> Tuple[float, float]:
        """
        Calculate the optimal angle and velocity to hit the target using the same
        ballistic integration as the player's preview (vx/vy with gravity).
        """
        # Unpack positions
        crab_x, crab_y = crab_pos
        target_x, target_y = target_pos
        
        # Determine horizontal direction (AI on right usually shoots left)
        dx = target_x - crab_x
        direction = -1 if dx < 0 else 1
        
        gravity = physics.gravity
        dt = 0.01
        max_time = 10.0
        screen_min_x = -200
        screen_max_x = 1300
        ground_y = 500  # Match game ground
        
        # Search space tuned to game controls (velocity 0..100 by wheel)
        best_angle = 0.0
        best_velocity = 0.0
        best_error = float('inf')
        
        # Angle sweep (in radians): match player control range ~1°..89°
        angle_candidates = [math.radians(a) for a in range(1, 90, 1)]
        # Velocity sweep: player's max velocity ~2000; keep step moderate for perf
        velocity_candidates = range(1, 2001, 20)
        
        def simulate_and_error(angle_rad: float, velocity: float) -> float:
            # Initialize components (mirror player's preview):
            vx = direction * velocity * math.cos(angle_rad)
            vy = velocity * math.sin(angle_rad)
            x = crab_x
            y = crab_y
            t = 0.0
            min_dist = float('inf')
            
            while t <= max_time:
                # Integrate
                x += vx * dt
                y -= vy * dt  # screen y grows downward
                vy -= gravity * dt
                t += dt
                
                # Distance to target center
                dx_ = x - target_x
                dy_ = y - target_y
                d = math.hypot(dx_, dy_)
                if d < min_dist:
                    min_dist = d
                
                # Stop when off-screen or on ground
                if x < screen_min_x or x > screen_max_x or y >= ground_y:
                    break
            return min_dist
        
        for v in velocity_candidates:
            for angle_rad in angle_candidates:
                err = simulate_and_error(angle_rad, v)
                if err < best_error:
                    best_error = err
                    best_angle = angle_rad
                    best_velocity = v
        
        # Apply inaccuracy based on accuracy setting
        if self.accuracy < 1.0:
            angle_error = (1.0 - self.accuracy) * 0.3  # up to ~17°
            velocity_error = (1.0 - self.accuracy) * 0.2  # up to 20%
            best_angle += random.uniform(-angle_error, angle_error)
            best_velocity *= random.uniform(1.0 - velocity_error, 1.0 + velocity_error)
        
        # Clamp
        best_angle = max(-math.pi/2, min(math.pi/2, best_angle))
        best_velocity = max(1.0, min(2000.0, best_velocity))
        print(best_angle, best_velocity)
        
        # Return angle relative to +x axis (Arrow will handle leftward vx for AI)
        return best_angle, best_velocity
    
    def choose_target(self, penguin, penguin_fortress) -> Tuple[Tuple[float, float], any]:
        """
        Choose whether to target the penguin or its fortress.
        
        Returns:
            (target_position, target_rect)
        """
        # Strategic targeting based on game state
        penguin_hp = penguin.hp
        fortress_hp = penguin_fortress.health
        
        # If penguin is low on health, prioritize direct hits
        if penguin_hp <= 1:
            return (penguin.x, penguin.y), penguin.rect
        
        # If fortress is low on health, target it to win
        if fortress_hp <= 40:
            return (penguin_fortress.rect.centerx, penguin_fortress.rect.centery), penguin_fortress.rect
        
        # If penguin has full health, prefer fortress damage
        if penguin_hp >= 3:
            return (penguin_fortress.rect.centerx, penguin_fortress.rect.centery), penguin_fortress.rect
        
        # Otherwise, mix of both with slight preference for penguin
        if random.random() < 0.7:  # 70% chance to target penguin
            return (penguin.x, penguin.y), penguin.rect
        else:
            return (penguin_fortress.rect.centerx, penguin_fortress.rect.centery), penguin_fortress.rect
