import pygame
import math
import numpy as np
from typing import List, Tuple

class TrajectoryTest:
    """Interactive ballistic trajectory testing utility."""
    
    def __init__(self):
        pygame.init()
        self.width = 1200
        self.height = 800
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Ballistic Trajectory Test")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Trajectory parameters
        self.initial_angle = 45.0  # degrees
        self.initial_velocity = 100.0  # pixels/second
        self.gravity = 0.5  # pixels/second²
        self.wind_resistance = 0.0  # drag coefficient
        self.start_x = 100
        self.start_y = 600
        self.max_time = 100.0
        self.dt = 0.01
        
        # UI parameters
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.selected_param = 0  # 0=angle, 1=velocity, 2=gravity, 3=wind
        self.param_names = ["Angle", "Velocity", "Gravity", "Wind Resistance"]
        self.param_values = [self.initial_angle, self.initial_velocity, self.gravity, self.wind_resistance]
        self.param_ranges = [(0, 90), (10, 500), (0.1, 2.0), (0.0, 0.1)]
        self.param_steps = [1.0, 5.0, 0.05, 0.005]
        
        # Colors
        self.colors = {
            'background': (240, 248, 255),
            'ground': (34, 139, 34),
            'trajectory': (255, 0, 0),
            'start_point': (0, 0, 255),
            'end_point': (255, 0, 0),
            'text': (0, 0, 0),
            'selected': (255, 165, 0),
            'ui_bg': (200, 200, 200),
            'ui_border': (100, 100, 100)
        }
        
        # Trajectory data
        self.trajectory_points = []
        self.calculate_trajectory()
    
    def calculate_trajectory(self):
        """Calculate ballistic trajectory with proper physics simulation."""
        self.trajectory_points = []
        
        # Convert angle to radians
        angle_rad = math.radians(self.initial_angle)
        
        # Initial velocity components
        # vx: horizontal velocity (constant except for wind resistance)
        # vy: vertical velocity (affected by gravity)
        vx = self.initial_velocity * math.cos(angle_rad)
        vy = self.initial_velocity * math.sin(angle_rad)
        
        # Initial position
        t = 0
        x = self.start_x
        y = self.start_y
        
        # Store initial position
        self.trajectory_points.append((x, y))
        
        while 1:
            # Apply wind resistance to horizontal velocity only
            if self.wind_resistance > 0:
                # Wind resistance affects horizontal velocity
                vx *= (1 - self.wind_resistance * self.dt)
                # Ensure horizontal velocity doesn't become negative
                vx = max(0, vx)
            
            # Update position using current velocities
            x += vx * self.dt
            y -= vy * self.dt  # Negative because screen y increases downward
            
            # Apply gravity to vertical velocity
            vy -= self.gravity * self.dt
            
            # Store current position
            self.trajectory_points.append((x, y))
            
            t += self.dt
            
            # Stop if projectile hits ground (y >= start_y)
            # Continue even if it goes off screen horizontally - let it fall to ground
            if y >= self.start_y:
                break
            
    
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_TAB:
                    # Cycle through parameters
                    self.selected_param = (self.selected_param + 1) % len(self.param_names)
                elif event.key == pygame.K_UP:
                    # Increase selected parameter
                    self.adjust_parameter(1)
                elif event.key == pygame.K_DOWN:
                    # Decrease selected parameter
                    self.adjust_parameter(-1)
                elif event.key == pygame.K_r:
                    # Reset to default values
                    self.reset_parameters()
                elif event.key == pygame.K_SPACE:
                    # Recalculate trajectory
                    self.calculate_trajectory()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    # Set start position to mouse position
                    self.start_x = event.pos[0]
                    self.start_y = event.pos[1]
                    self.calculate_trajectory()
    
    def adjust_parameter(self, direction):
        """Adjust the currently selected parameter."""
        step = self.param_steps[self.selected_param]
        new_value = self.param_values[self.selected_param] + (direction * step)
        
        # Clamp to range
        min_val, max_val = self.param_ranges[self.selected_param]
        new_value = max(min_val, min(max_val, new_value))
        
        self.param_values[self.selected_param] = new_value
        
        # Update the actual parameters
        self.initial_angle = self.param_values[0]
        self.initial_velocity = self.param_values[1]
        self.gravity = self.param_values[2]
        self.wind_resistance = self.param_values[3]
        
        # Recalculate trajectory
        self.calculate_trajectory()
    
    def reset_parameters(self):
        """Reset all parameters to default values."""
        self.param_values = [45.0, 100.0, 0.5, 0.0]
        self.initial_angle = self.param_values[0]
        self.initial_velocity = self.param_values[1]
        self.gravity = self.param_values[2]
        self.wind_resistance = self.param_values[3]
        self.calculate_trajectory()
    
    def draw_trajectory(self):
        """Draw the calculated trajectory with velocity vectors."""
        if len(self.trajectory_points) < 2:
            return
        
        
        # Draw trajectory line
        for i in range(len(self.trajectory_points) - 1):
            start = (int(self.trajectory_points[i][0]), int(self.trajectory_points[i][1]))
            end = (int(self.trajectory_points[i+1][0]), int(self.trajectory_points[i+1][1]))
            pygame.draw.line(self.screen, self.colors['trajectory'], start, end, 2)
        
        # Draw velocity vectors at key points
        self.draw_velocity_vectors()
        
        # Draw start point
        start_pos = (int(self.start_x), int(self.start_y))
        pygame.draw.circle(self.screen, self.colors['start_point'], start_pos, 8)
        
        # Draw end point
        if self.trajectory_points:
            end_pos = (int(self.trajectory_points[-1][0]), int(self.trajectory_points[-1][1]))
            pygame.draw.circle(self.screen, self.colors['end_point'], end_pos, 6)
    
    def draw_velocity_vectors(self):
        """Draw velocity vectors at key points along the trajectory."""
        if len(self.trajectory_points) < 2:
            return
        
        # Calculate velocity at start
        angle_rad = math.radians(self.initial_angle)
        vx = self.initial_velocity * math.cos(angle_rad)
        vy = self.initial_velocity * math.sin(angle_rad)
        
        # Draw initial velocity vector
        start_pos = (int(self.start_x), int(self.start_y))
        end_pos = (int(self.start_x + vx * 0.5), int(self.start_y - vy * 0.5))
        pygame.draw.line(self.screen, (0, 255, 0), start_pos, end_pos, 3)
        pygame.draw.circle(self.screen, (0, 255, 0), end_pos, 4)
        
        # Draw velocity vectors at every 10th point
        for i in range(0, len(self.trajectory_points) - 1, 10):
            if i + 1 < len(self.trajectory_points):
                # Calculate velocity at this point
                t = i * self.dt
                current_vy = self.initial_velocity * math.sin(angle_rad) - self.gravity * t
                current_vx = vx * (1 - self.wind_resistance * t) if self.wind_resistance > 0 else vx
                
                # Draw velocity vector
                point_pos = (int(self.trajectory_points[i][0]), int(self.trajectory_points[i][1]))
                vel_end = (int(point_pos[0] + current_vx * 0.3), int(point_pos[1] - current_vy * 0.3))
                pygame.draw.line(self.screen, (255, 255, 0), point_pos, vel_end, 2)
                pygame.draw.circle(self.screen, (255, 255, 0), vel_end, 2)
    
    def draw_ui(self):
        """Draw the user interface."""
        # Draw parameter controls
        ui_x = 10
        ui_y = 10
        ui_width = 300
        ui_height = 200
        
        # Background
        pygame.draw.rect(self.screen, self.colors['ui_bg'], 
                        (ui_x, ui_y, ui_width, ui_height))
        pygame.draw.rect(self.screen, self.colors['ui_border'], 
                        (ui_x, ui_y, ui_width, ui_height), 2)
        
        # Title
        title_text = self.font.render("Trajectory Parameters", True, self.colors['text'])
        self.screen.blit(title_text, (ui_x + 10, ui_y + 10))
        
        # Parameters
        for i, (name, value, (min_val, max_val)) in enumerate(zip(self.param_names, self.param_values, self.param_ranges)):
            y_pos = ui_y + 40 + i * 30
            
            # Highlight selected parameter
            color = self.colors['selected'] if i == self.selected_param else self.colors['text']
            
            # Parameter name and value
            param_text = f"{name}: {value:.3f}"
            text_surface = self.font.render(param_text, True, color)
            self.screen.blit(text_surface, (ui_x + 10, y_pos))
            
            # Progress bar
            bar_x = ui_x + 10
            bar_y = y_pos + 20
            bar_width = ui_width - 20
            bar_height = 8
            
            # Background bar
            pygame.draw.rect(self.screen, (100, 100, 100), 
                           (bar_x, bar_y, bar_width, bar_height))
            
            # Progress bar
            progress = (value - min_val) / (max_val - min_val)
            fill_width = int(bar_width * progress)
            pygame.draw.rect(self.screen, color, 
                           (bar_x, bar_y, fill_width, bar_height))
        
        # Instructions
        instructions = [
            "Controls:",
            "TAB - Select parameter",
            "UP/DOWN - Adjust value",
            "R - Reset to defaults",
            "SPACE - Recalculate",
            "Click - Set start position",
            "ESC - Exit"
        ]
        
        inst_y = ui_y + ui_height + 10
        for i, instruction in enumerate(instructions):
            text = self.small_font.render(instruction, True, self.colors['text'])
            self.screen.blit(text, (ui_x, inst_y + i * 18))
    
    def draw_physics_info(self):
        """Draw physics information."""
        if not self.trajectory_points:
            return
        
        # Calculate trajectory statistics
        end_x, end_y = self.trajectory_points[-1]
        distance = end_x - self.start_x
        max_height = min(point[1] for point in self.trajectory_points)
        height_achieved = self.start_y - max_height
        
        # Flight time
        flight_time = len(self.trajectory_points) * self.dt
        
        # Calculate velocities at key points
        angle_rad = math.radians(self.initial_angle)
        initial_vx = self.initial_velocity * math.cos(angle_rad)
        initial_vy = self.initial_velocity * math.sin(angle_rad)
        
        # Velocity at peak (vy = 0)
        time_to_peak = initial_vy / self.gravity
        peak_vx = initial_vx * (1 - self.wind_resistance * time_to_peak) if self.wind_resistance > 0 else initial_vx
        
        # Final velocity
        if len(self.trajectory_points) >= 2:
            final_x, final_y = self.trajectory_points[-1]
            prev_x, prev_y = self.trajectory_points[-2]
            final_vx = (final_x - prev_x) / self.dt
            final_vy = (final_y - prev_y) / self.dt
            final_speed = math.sqrt(final_vx**2 + final_vy**2)
        else:
            final_speed = 0
        
        # Draw info panel
        info_x = self.width - 280
        info_y = 10
        info_width = 270
        info_height = 200
        
        pygame.draw.rect(self.screen, self.colors['ui_bg'], 
                        (info_x, info_y, info_width, info_height))
        pygame.draw.rect(self.screen, self.colors['ui_border'], 
                        (info_x, info_y, info_width, info_height), 2)
        
        # Info text
        info_lines = [
            f"Distance: {distance:.1f} px",
            f"Max Height: {height_achieved:.1f} px",
            f"Flight Time: {flight_time:.2f} s",
            f"Time to Peak: {time_to_peak:.2f} s",
            f"Initial Vx: {initial_vx:.1f} px/s",
            f"Initial Vy: {initial_vy:.1f} px/s",
            f"Peak Vx: {peak_vx:.1f} px/s",
            f"Final Speed: {final_speed:.1f} px/s",
            f"Angle: {self.initial_angle:.1f}°",
            f"Gravity: {self.gravity:.2f} px/s²"
        ]
        
        for i, line in enumerate(info_lines):
            text = self.small_font.render(line, True, self.colors['text'])
            self.screen.blit(text, (info_x + 10, info_y + 10 + i * 16))
    
    def draw(self):
        """Draw everything."""
        # Clear screen
        self.screen.fill(self.colors['background'])
        
        # Draw ground
        pygame.draw.rect(self.screen, self.colors['ground'], 
                        (0, self.start_y, self.width, self.height - self.start_y))
        
        # Draw trajectory
        self.draw_trajectory()
        
        # Draw UI
        self.draw_ui()
        self.draw_physics_info()
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Main loop."""
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    test = TrajectoryTest()
    test.run()
