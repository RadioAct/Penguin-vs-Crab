import gymnasium as gym
import numpy as np
import pygame
import math
from typing import Tuple, Optional
from gymnasium import spaces


class BattleEnv(gym.Env):
    """Gymnasium environment for training RL AI on ballistic trajectory shooting."""
    
    def __init__(self, visualize: bool = False):
        super().__init__()
        
        # Environment parameters
        self.width = 1200
        self.height = 600
        self.ground_y = 500
        self.gravity = 0.5
        
        # Visualization
        self.visualize = visualize
        self.training_trajectories = []
        self.max_ghost_trajectories = 20
        self.episode_count = 0
        self.best_reward = float('-inf')
        
        # Set render mode for gymnasium compatibility
        if self.visualize:
            self.render_mode = "human"
            pygame.init()
            self.screen = pygame.display.set_mode((self.width, self.height))
            pygame.display.set_caption("RL AI Training - Battle Environment")
            self.clock = pygame.time.Clock()
            self.font = pygame.font.Font(None, 24)
        else:
            self.render_mode = None
        
        # Action space: [angle (0 to 89 degrees), velocity (1-2000)]
        # All angles are upward shots (0 = straight, 89 = very steep)
        self.action_space = spaces.Box(
            low=np.array([0, 1], dtype=np.float32),
            high=np.array([89, 2000], dtype=np.float32),
            dtype=np.float32
        )
        
        # Observation space: [shooter_x, shooter_y, target_x, target_y] (normalized)
        self.observation_space = spaces.Box(
            low=np.array([0, 0, 0, 0], dtype=np.float32),
            high=np.array([1, 1, 1, 1], dtype=np.float32),
            dtype=np.float32
        )
        
        # Initialize positions
        self.reset()
    
    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None):
        """Reset environment with fixed shooter and target positions."""
        super().reset(seed=seed)
        
        # Fixed positions (matching the main game layout)
        self.shooter_x = 1110  # Crab position (right side)
        self.shooter_y = 350   # Crab height
        self.target_x = 90     # Penguin position (left side)
        self.target_y = 350    # Penguin height
        
        # Normalize observation
        obs = np.array([
            self.shooter_x / self.width,
            self.shooter_y / self.height,
            self.target_x / self.width,
            self.target_y / self.height
        ], dtype=np.float32)
        
        self.episode_count += 1
        return obs, {}
    
    def step(self, action):
        """Execute one step in the environment."""
        angle_deg, velocity = action
        
        # Convert angle to radians
        angle_rad = math.radians(angle_deg)
        
        # For leftward shots (crab shooting at penguin), we need to adjust the angle
        # The crab is on the right (x=1110) shooting at penguin on the left (x=90)
        # All angles are now 0-89 degrees (upward shots)
        # For leftward shooting, we use the angle as-is since it's already positive
        if self.shooter_x > self.target_x:  # Shooter is to the right of target
            # Angle is already positive (0-89 degrees), use as-is for leftward upward shots
            pass
        
        # Simulate trajectory using same physics as game
        trajectory = self._simulate_trajectory(angle_rad, velocity)
        
        # Find where arrow lands (final position)
        if len(trajectory) > 1:
            landing_x, landing_y = trajectory[-1]
        else:
            landing_x, landing_y = self.shooter_x, self.shooter_y
        
        # Calculate horizontal distance from landing position to target (X-axis only)
        distance = abs(landing_x - self.target_x)
        
        # Check if the shot hit the target (within hit radius)
        hit_radius = 30  # Radius around target to consider a hit
        hit_target = distance <= hit_radius
        
        # Calculate maximum height reached during trajectory
        max_height = 0
        for point in trajectory:
            height = self.shooter_y - point[1]  # Height above shooter position (Y increases downward, so smaller Y = higher)
            max_height = max(max_height, height)
        
        # Reward combines distance (closer = better), height (higher = better), and hit bonus
        # Distance component: -distance (closer shots get higher reward)
        # Height component: +max_height * 200 (higher shots get large bonus)
        # Hit component: +10000 (massive bonus for hitting target)
        reward = -distance + (max_height * 200.0)
        if hit_target:
            reward += 1000000  # Very large reward for hitting the target
        
        # Update best reward
        if reward > self.best_reward:
            self.best_reward = reward
        
        # Store trajectory for visualization
        if self.visualize:
            self.training_trajectories.append({
                'trajectory': trajectory,
                'reward': reward,
                'episode': self.episode_count,
                'angle': angle_deg,
                'velocity': velocity,
                'max_height': max_height,
                'hit_target': hit_target,
                'distance': distance
            })
            # Keep only last N trajectories
            if len(self.training_trajectories) > self.max_ghost_trajectories:
                self.training_trajectories.pop(0)
            
            # Render every few steps during training
            if self.episode_count % 50 == 0:
                self.render()
        
        # Episode always terminates after one shot
        terminated = True
        truncated = False
        
        # Return same observation (not used since episode ends)
        obs = np.array([
            self.shooter_x / self.width,
            self.shooter_y / self.height,
            self.target_x / self.width,
            self.target_y / self.height
        ], dtype=np.float32)
        
        return obs, reward, terminated, truncated, {}
    
    def _simulate_trajectory(self, angle_rad: float, velocity: float) -> list:
        """Simulate trajectory using same physics as game's calculate_trajectory_line."""
        trajectory = []
        
        # Initial velocity components
        vx = velocity * math.cos(angle_rad)
        vy = velocity * math.sin(angle_rad)
        
        # Ensure leftward shooting for crab (shooter on right, target on left)
        if self.shooter_x > self.target_x:
            vx = -abs(vx)  # Force negative horizontal velocity for leftward movement
        
        # Initial position
        x = self.shooter_x
        y = self.shooter_y
        dt = 0.01
        
        # Store initial position
        trajectory.append((x, y))
        
        # Simulate until ground hit or off-screen
        while True:
            # Update position using current velocities
            x += vx * dt
            y -= vy * dt  # Negative because screen y increases downward
            
            # Apply gravity to vertical velocity
            vy -= self.gravity * dt
            
            # Store current position
            trajectory.append((x, y))
            
            # Stop if projectile hits ground or goes off screen
            if y >= self.ground_y or x < 0 or x > self.width:
                break
        
        return trajectory
    
    def render(self):
        """Render the environment with ghost trajectories."""
        if not self.visualize:
            return
        
        try:
            # Handle pygame events (non-blocking)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return
        except pygame.error:
            # If pygame is not properly initialized, skip rendering
            return
        
        try:
            # Clear screen
            self.screen.fill((135, 206, 235))  # Sky blue background
            
            # Draw ground
            pygame.draw.rect(self.screen, (34, 139, 34), (0, self.ground_y, self.width, self.height - self.ground_y))
            
            # Draw shooter (crab)
            pygame.draw.circle(self.screen, (255, 100, 100), (int(self.shooter_x), int(self.shooter_y)), 15)
            
            # Draw target (penguin)
            pygame.draw.circle(self.screen, (0, 100, 255), (int(self.target_x), int(self.target_y)), 15)
            
            # Draw angle range indicator (arc showing AI's exploration range)
            if self.training_trajectories:
                # Draw a semi-transparent arc showing the upward angle range (0° to 89°)
                arc_rect = pygame.Rect(self.shooter_x - 50, self.shooter_y - 50, 100, 100)
                pygame.draw.arc(self.screen, (100, 100, 100, 128), arc_rect, 
                               math.radians(0), math.radians(89), 3)
                
                # Draw angle markers for upward range only
                for angle in [0, 15, 30, 45, 60, 75, 89]:
                    angle_rad = math.radians(angle)
                    start_x = self.shooter_x + 60 * math.cos(angle_rad)
                    start_y = self.shooter_y - 60 * math.sin(angle_rad)
                    end_x = self.shooter_x + 70 * math.cos(angle_rad)
                    end_y = self.shooter_y - 70 * math.sin(angle_rad)
                    pygame.draw.line(self.screen, (150, 150, 150), 
                                   (int(start_x), int(start_y)), 
                                   (int(end_x), int(end_y)), 2)
                    
                    # Draw angle labels
                    label_x = self.shooter_x + 80 * math.cos(angle_rad)
                    label_y = self.shooter_y - 80 * math.sin(angle_rad)
                    label_surface = self.font.render(f"{angle}°", True, (150, 150, 150))
                    self.screen.blit(label_surface, (int(label_x) - 10, int(label_y) - 10))
                
                # Draw current shot angle indicator (red line)
                if self.training_trajectories:
                    latest_shot = self.training_trajectories[-1]
                    current_angle_rad = math.radians(latest_shot['angle'])
                    current_start_x = self.shooter_x + 30 * math.cos(current_angle_rad)
                    current_start_y = self.shooter_y - 30 * math.sin(current_angle_rad)
                    current_end_x = self.shooter_x + 50 * math.cos(current_angle_rad)
                    current_end_y = self.shooter_y - 50 * math.sin(current_angle_rad)
                    pygame.draw.line(self.screen, (255, 0, 0), 
                                   (int(current_start_x), int(current_start_y)), 
                                   (int(current_end_x), int(current_end_y)), 4)
            
            # Draw ghost trajectories
            for i, traj_data in enumerate(self.training_trajectories):
                trajectory = traj_data['trajectory']
                reward = traj_data['reward']
                
                # Calculate transparency (older trajectories more transparent)
                alpha = int(255 * (i + 1) / len(self.training_trajectories))
                
                # Color based on hit status and reward
                if traj_data['hit_target']:  # Hits get special bright green
                    color = (0, 255, 0, alpha)  # Bright green for hits
                elif reward > -100:  # Close shots
                    color = (0, 200, 0, alpha)  # Dark green
                elif reward > -300:  # Medium shots
                    color = (255, 255, 0, alpha)  # Yellow
                else:  # Far shots
                    color = (255, 0, 0, alpha)  # Red
                
                # Draw trajectory line
                if len(trajectory) > 1:
                    for j in range(len(trajectory) - 1):
                        start = (int(trajectory[j][0]), int(trajectory[j][1]))
                        end = (int(trajectory[j+1][0]), int(trajectory[j+1][1]))
                        pygame.draw.line(self.screen, color[:3], start, end, 2)
            
            # Draw UI info
            info_text = [
                f"Episode: {self.episode_count}",
                f"Best Reward: {self.best_reward:.1f}",
                f"Ghost Trajectories: {len(self.training_trajectories)}",
                f"AI Angle Range: 0° to 89° (Upward Only)"
            ]
            
            for i, text in enumerate(info_text):
                surface = self.font.render(text, True, (255, 255, 255))
                self.screen.blit(surface, (10, 10 + i * 25))
            
            # Draw latest shot info
            if self.training_trajectories:
                latest_shot = self.training_trajectories[-1]
                
                # Calculate recent averages (last 10 shots)
                recent_shots = self.training_trajectories[-10:] if len(self.training_trajectories) >= 10 else self.training_trajectories
                avg_angle = sum(shot['angle'] for shot in recent_shots) / len(recent_shots)
                avg_velocity = sum(shot['velocity'] for shot in recent_shots) / len(recent_shots)
                avg_reward = sum(shot['reward'] for shot in recent_shots) / len(recent_shots)
                
                hit_status = "HIT!" if latest_shot['hit_target'] else f"Miss ({latest_shot['distance']:.0f}px)"
                shot_info = [
                    f"Latest Shot:",
                    f"  Angle: {latest_shot['angle']:.1f}°",
                    f"  Velocity: {latest_shot['velocity']:.0f}",
                    f"  Max Height: {latest_shot['max_height']:.0f}px",
                    f"  Result: {hit_status}",
                    f"  Reward: {latest_shot['reward']:.1f}",
                    f"Recent Avg (last {len(recent_shots)}):",
                    f"  Angle: {avg_angle:.1f}°",
                    f"  Velocity: {avg_velocity:.0f}",
                    f"  Max Height: {sum(shot['max_height'] for shot in recent_shots) / len(recent_shots):.0f}px",
                    f"  Hits: {sum(1 for shot in recent_shots if shot['hit_target'])}/{len(recent_shots)}",
                    f"  Reward: {avg_reward:.1f}"
                ]
                
                for i, text in enumerate(shot_info):
                    color = (0, 0, 0)  # Black text for all shot information
                    surface = self.font.render(text, True, color)
                    self.screen.blit(surface, (10, 10 + (len(info_text) + i) * 25))
            
            pygame.display.flip()
            self.clock.tick(60)
        except pygame.error:
            # If pygame rendering fails, just skip it
            pass
    
    def close(self):
        """Clean up resources."""
        if self.visualize:
            pygame.quit()
    
    def render_callback(self, locals_, globals_):
        """Callback for Stable-Baselines3 to render during training."""
        if self.visualize and locals_['self'].num_timesteps % 100 == 0:
            self.render()
