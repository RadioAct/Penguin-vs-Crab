import math
import random
from typing import Tuple, Optional
from pathlib import Path
from stable_baselines3 import PPO


class RLAI:
    """Reinforcement Learning AI controller for the crab opponent."""
    
    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.model_path = model_path
        
        # Load trained model if available
        if model_path and Path(model_path).exists():
            try:
                self.model = PPO.load(model_path)
                print(f"Loaded RL model from {model_path}")
            except Exception as e:
                print(f"Failed to load RL model: {e}")
                self.model = None
        else:
            print("No trained RL model found, using random fallback")
    
    def calculate_shot(self, shooter_pos: Tuple[float, float], 
                      target_pos: Tuple[float, float], 
                      target_rect, physics) -> Tuple[float, float]:
        """
        Calculate shot using trained RL model or fallback to random.
        
        Args:
            shooter_pos: (x, y) position of the shooter
            target_pos: (x, y) position of the target
            target_rect: pygame.Rect of the target (not used in RL)
            physics: Physics instance (not used in RL)
            
        Returns:
            (angle, velocity) for the shot
        """
        if self.model is None:
            # Fallback to random if no trained model
            # Use positive angles for upward shots (0-89 degrees)
            angle = random.uniform(5, 85)  # 5 to 85 degrees for upward shots
            velocity = random.uniform(100, 800)  # Reasonable velocity range
            return math.radians(angle), velocity
        
        # Normalize observation (same as in environment)
        shooter_x, shooter_y = shooter_pos
        target_x, target_y = target_pos
        
        obs = [
            shooter_x / 1200,  # Normalize by screen width
            shooter_y / 600,   # Normalize by screen height
            target_x / 1200,
            target_y / 600
        ]
        
        # Get action from model
        action, _ = self.model.predict(obs, deterministic=True)
        angle_deg, velocity = action
        
        # Convert angle to radians for consistency with game
        angle_rad = math.radians(angle_deg)
        
        return angle_rad, velocity
    
    def is_trained(self) -> bool:
        """Check if the AI has a trained model loaded."""
        return self.model is not None
