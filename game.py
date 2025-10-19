import pygame
import math
from typing import List, Optional
from entities import Penguin, Crab, Fortress, Arrow, MovingWall
from physics import Physics
from ai import AI
from rl_ai import RLAI

class Game:
    """Main game logic and state management."""
    
    def __init__(self, width: int = 1200, height: int = 600):
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Penguin vs Crab Battle")
        
        # Game state
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_over = False
        self.winner = None
        self.current_turn = "player"  # "player" or "ai"
        
        # Delta time tracking
        self.last_time = pygame.time.get_ticks() / 1000.0  # Convert to seconds
        
        # Physics
        self.physics = Physics()
        
        # AI systems
        self.ai_type = "rule_based"  # "rule_based" or "rl"
        self.rule_ai = AI(accuracy=0.8)  # 80% accuracy
        self.rl_ai = RLAI(model_path="models/rl_ai_model.zip")
        
        # Game entities
        self.setup_entities()
        
        # Player input state
        self.mouse_pos = (0, 0)
        self.left_mouse_clicked = False
        self.power = 50.0  # Fixed power level
        self.max_power = 100.0
        self.velocity = 1000.0  # Start with half the velocity range
        self.min_velocity = 0.0
        self.max_velocity = 2000  # Maximum height = double screen height
        
        # Turn management
        self.waiting_for_arrow = False  # True when waiting for arrow to finish
        
        # Active arrows
        self.active_arrows: List[Arrow] = []
        
        # UI
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def setup_entities(self):
        """Initialize game entities."""
        import random
        
        # Randomize fortress heights between 20% and 50% of screen height
        min_height_percent = 0.20
        max_height_percent = 0.50
        screen_height = self.height
        
        # Calculate random heights for both fortresses
        penguin_height_percent = random.uniform(min_height_percent, max_height_percent)
        crab_height_percent = random.uniform(min_height_percent, max_height_percent)
        
        # Convert to actual pixel heights (minimum 120px, maximum 300px)
        penguin_fortress_height = max(100, int(penguin_height_percent * screen_height))
        crab_fortress_height = max(100, int(crab_height_percent * screen_height))
        
        # Calculate fortress Y positions (bottom of fortress at ground level)
        ground_level = 500  # Ground is at y=500
        penguin_fortress_y = ground_level - penguin_fortress_height
        crab_fortress_y = ground_level - crab_fortress_height
        
        # Fortresses
        self.penguin_fortress = Fortress(50, penguin_fortress_y, 80, penguin_fortress_height, (0, 100, 255))  # Blue
        self.crab_fortress = Fortress(1070, crab_fortress_y, 80, crab_fortress_height, (255, 100, 100))  # Red
        
        # Characters positioned on top of their fortresses
        self.penguin = Penguin(90, penguin_fortress_y - 30)  # On left fortress (30px above fortress top)
        self.crab = Crab(1110, crab_fortress_y - 30)  # On right fortress (30px above fortress top)
        
        # Moving walls that create a gap to shoot through
        wall_width = 20
        wall_x = self.width // 2 - wall_width // 2  # Center of screen
        
        # Top wall (extends from top of screen down to gap)
        self.top_wall = MovingWall(wall_x, wall_width, (139, 69, 19), "top")
        # Bottom wall (extends from gap up to bottom of screen)  
        self.bottom_wall = MovingWall(wall_x, wall_width, (139, 69, 19), "bottom")
        
        # Gap movement parameters
        self.gap_center = self.height // 2  # Start gap in middle of screen
        self.gap_speed = 40.0  # pixels per second
        self.gap_direction = 1  # 1 for down, -1 for up
    
    def handle_events(self):
        """Handle pygame events."""
        self.left_mouse_clicked = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self.left_mouse_clicked = True
            
            elif event.type == pygame.MOUSEWHEEL:
                # Mouse wheel controls max height
                if event.y > 0:  # Scroll up - increase velocity
                    self.velocity = min(self.max_velocity, self.velocity + 20)
                elif event.y < 0:  # Scroll down - decrease velocity
                    self.velocity = max(self.min_velocity, self.velocity - 20)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    # Toggle AI type
                    if self.ai_type == "rule_based":
                        self.ai_type = "rl"
                        print("Switched to RL AI")
                    else:
                        self.ai_type = "rule_based"
                        print("Switched to Rule-based AI")
    
    def update_player_input(self):
        """Update player input."""
        if self.current_turn != "player" or self.game_over or self.waiting_for_arrow:
            return
        
        # Fire arrow when left-clicked
        if self.left_mouse_clicked:
            self.fire_player_arrow()
    
    def calculate_angle_from_mouse(self):
        """Calculate firing angle based on mouse position with new control scheme."""
        mouse_y = self.mouse_pos[1]
        screen_height = self.height
        
        # Define the active mouse area (20% to 80% of screen height)
        min_mouse_y = screen_height * 0.20  # 20% from top
        max_mouse_y = screen_height * 0.80  # 80% from top
        
        # Clamp mouse position to the active area
        clamped_mouse_y = pygame.math.clamp(mouse_y, min_mouse_y, max_mouse_y)
        
        # Calculate normalized position within the active area (0 to 1)
        normalized = (clamped_mouse_y - min_mouse_y) / (max_mouse_y - min_mouse_y)
        
        # Map to full 0-90 degree range (0 to π/2 radians)
        # Higher mouse position = higher angle (more vertical)
        angle = normalized * (math.pi / 2)  # 0 to 90 degrees
        
        return angle

    def fire_player_arrow(self):
        """Fire an arrow from the penguin."""
        final_angle = self.calculate_angle_from_mouse()
        
        # Calculate trajectory line that stops at objects or screen boundaries
        trajectory = self.calculate_trajectory_line(
            self.penguin.x, self.penguin.y, final_angle, self.velocity
        )
        
        # Create and fire arrow with direct velocity vector
        arrow = Arrow(self.penguin.x, self.penguin.y, final_angle, self.velocity, "player")
        self.active_arrows.append(arrow)
        
        # Start waiting for arrow to finish
        self.waiting_for_arrow = True
    
    def update_ai_turn(self):
        """Handle AI turn logic."""
        if self.current_turn != "ai" or self.game_over or self.waiting_for_arrow:
            return
        
        # AI takes a shot after a short delay
        if not hasattr(self, 'ai_turn_timer'):
            self.ai_turn_timer = 0
        
        self.ai_turn_timer += 1
        
        if self.ai_turn_timer > 60:  # 1 second delay at 60 FPS
            self.fire_ai_arrow()
            self.ai_turn_timer = 0
    
    def fire_ai_arrow(self):
        """Fire an arrow from the crab (AI controlled)."""
        # Choose target using rule-based AI logic
        target_pos, target_rect = self.rule_ai.choose_target(self.penguin, self.penguin_fortress)
        
        # Calculate optimal shot using selected AI type
        crab_pos = (self.crab.x, self.crab.y)
        
        if self.ai_type == "rule_based":
            angle, velocity = self.rule_ai.calculate_shot(crab_pos, target_pos, target_rect, self.physics)
            # Add small amount of randomness for difficulty
            import random
            velocity += random.uniform(-20, 20)  # Small velocity variation
            angle += random.uniform(-0.1, 0.1)   # Small angle variation
        else:  # RL AI
            angle, velocity = self.rl_ai.calculate_shot(crab_pos, target_pos, target_rect, self.physics)
            # RL AI doesn't need additional randomness as it's already trained
        
        # Create and fire arrow with direct velocity vector
        arrow = Arrow(self.crab.x, self.crab.y, angle, velocity, "ai")
        self.active_arrows.append(arrow)
        
        # Start waiting for arrow to finish
        self.waiting_for_arrow = True
    
    def update_arrows_with_dt(self, dt):
        """Update all active arrows with provided delta time."""
        
        for arrow in self.active_arrows[:]:  # Copy list to avoid modification during iteration
            arrow.update(dt, self.physics)
            
            if not arrow.active:
                self.active_arrows.remove(arrow)
                continue
            
            # Check collisions
            self.check_arrow_collisions(arrow)
        
        # Check if we're waiting for arrows to finish and all arrows are done
        if self.waiting_for_arrow and len(self.active_arrows) == 0:
            self.waiting_for_arrow = False
            # Switch turns
            if self.current_turn == "player":
                self.current_turn = "ai"
            else:
                self.current_turn = "player"
    
    def update_walls_with_dt(self, dt):
        """Update moving walls and gap position with provided delta time."""
        
        # Update gap center position
        self.gap_center += self.gap_direction * self.gap_speed * dt
        
        # Reverse direction when gap reaches screen boundaries
        gap_height = 100
        min_gap_center = gap_height // 2 + 50  # Minimum gap center (50px from top)
        max_gap_center = self.height - gap_height // 2 - 125  # Maximum gap center (50px from bottom)
        
        if self.gap_center <= min_gap_center:
            self.gap_center = min_gap_center
            self.gap_direction = 1  # Start moving down
        elif self.gap_center >= max_gap_center:
            self.gap_center = max_gap_center
            self.gap_direction = -1  # Start moving up
        
        # Update wall positions (walls move in unison based on gap center)
        self.top_wall.update(self.gap_center, self.height)
        self.bottom_wall.update(self.gap_center, self.height)
    
    def check_arrow_collisions(self, arrow: Arrow):
        """Check if an arrow has hit any targets."""
        arrow_pos = (arrow.current_x, arrow.current_y)
        
        # Check wall collisions first (affects both player and AI arrows)
        top_wall_rect = self.top_wall.get_collision_rect(self.height)
        bottom_wall_rect = self.bottom_wall.get_collision_rect(self.height)
        
        if (self.physics.check_collision(arrow_pos, top_wall_rect) or 
            self.physics.check_collision(arrow_pos, bottom_wall_rect)):
            arrow.active = False
            return  # Stop checking other collisions if hit wall
        
        if arrow.owner == "player":
            # Check if player arrow hit crab or crab fortress
            if self.physics.check_collision(arrow_pos, self.crab.rect):
                self.crab.take_damage()
                arrow.active = False
                if self.crab.is_dead():
                    self.game_over = True
                    self.winner = "player"
            elif self.physics.check_collision(arrow_pos, self.crab_fortress.rect):
                self.crab_fortress.take_damage(20)
                arrow.active = False
                if self.crab_fortress.is_destroyed():
                    self.game_over = True
                    self.winner = "player"
        
        else:  # AI arrow
            # Check if AI arrow hit penguin or penguin fortress
            if self.physics.check_collision(arrow_pos, self.penguin.rect):
                self.penguin.take_damage()
                arrow.active = False
                if self.penguin.is_dead():
                    self.game_over = True
                    self.winner = "ai"
            elif self.physics.check_collision(arrow_pos, self.penguin_fortress.rect):
                self.penguin_fortress.take_damage(20)
                arrow.active = False
                if self.penguin_fortress.is_destroyed():
                    self.game_over = True
                    self.winner = "ai"
        
        # Ground collision is handled in arrow.update()
    
    def calculate_trajectory_line(self, start_x, start_y, angle, velocity):
        """Calculate trajectory line using proper ballistic physics."""
        # Use the same ballistic physics as trajectory_test.py
        trajectory = []
        
        # Initial velocity components
        vx = velocity * math.cos(angle)
        vy = velocity * math.sin(angle)
        
        # Initial position
        t = 0
        x = start_x
        y = start_y
        dt = 0.01
        
        # Store initial position
        trajectory.append((x, y))
        
        while True:
            # Update position using current velocities
            x += vx * dt
            y -= vy * dt  # Negative because screen y increases downward
            
            # Apply gravity to vertical velocity
            vy -= self.physics.gravity * dt
            
            # Store current position
            trajectory.append((x, y))
            
            t += dt
            
            # Check collisions and boundaries
            if x > self.width or x < 0:
                return trajectory
            
            # Check collision with moving walls
            top_wall_rect = self.top_wall.get_collision_rect(self.height)
            bottom_wall_rect = self.bottom_wall.get_collision_rect(self.height)
            
            if (self.physics.check_collision((x, y), top_wall_rect) or 
                self.physics.check_collision((x, y), bottom_wall_rect)):
                return trajectory
            
            # Check collision with crab fortress
            if self.physics.check_collision((x, y), self.crab_fortress.rect):
                return trajectory
            
            # Check collision with crab
            if self.physics.check_collision((x, y), self.crab.rect):
                return trajectory
            
            # Stop if projectile hits ground (y >= start_y)
            if y >= start_y:
                break
        
        return trajectory
    
    def draw_ui(self):
        """Draw user interface elements."""
        if self.current_turn == "player" and not self.game_over:

            final_angle = self.calculate_angle_from_mouse()
            
            # Calculate trajectory line that stops at objects or screen boundaries
            trajectory = self.calculate_trajectory_line(
                self.penguin.x, self.penguin.y, final_angle, self.velocity
            )
            
            # Draw Worms-style trajectory with crosshair
            if len(trajectory) > 1:
                # Draw trajectory line in white
                for i in range(len(trajectory) - 1):
                    start_pos = (int(trajectory[i][0]), int(trajectory[i][1]))
                    end_pos = (int(trajectory[i+1][0]), int(trajectory[i+1][1]))
                    pygame.draw.line(self.screen, (255, 255, 255), start_pos, end_pos, 2)
                
                # Draw crosshair at the end of trajectory
                if len(trajectory) > 0:
                    end_x, end_y = int(trajectory[-1][0]), int(trajectory[-1][1])
                    crosshair_size = 10
                    
                    # Draw crosshair lines
                    pygame.draw.line(self.screen, (255, 255, 255), 
                                   (end_x - crosshair_size, end_y), 
                                   (end_x + crosshair_size, end_y), 3)
                    pygame.draw.line(self.screen, (255, 255, 255), 
                                   (end_x, end_y - crosshair_size), 
                                   (end_x, end_y + crosshair_size), 3)
                    
                    # Draw crosshair center dot
                    pygame.draw.circle(self.screen, (255, 0, 0), (end_x, end_y), 3)
            
            # Draw height control bar
            height_bar_width = 200
            height_bar_height = 20
            height_bar_x = 50
            height_bar_y = 50
            
            # Background
            pygame.draw.rect(self.screen, (50, 50, 50), 
                           (height_bar_x, height_bar_y, height_bar_width, height_bar_height))
            pygame.draw.rect(self.screen, (255, 255, 255), 
                           (height_bar_x, height_bar_y, height_bar_width, height_bar_height), 2)
            
            # Height level (fills from left to right)
            height_percent = (self.velocity - self.min_velocity) / (self.max_velocity - self.min_velocity)
            height_width = int(height_percent * height_bar_width)
            pygame.draw.rect(self.screen, (0, 255, 255), 
                           (height_bar_x, height_bar_y, height_width, height_bar_height))
            
            # Moving height indicator
            indicator_x = height_bar_x + height_width
            pygame.draw.line(self.screen, (255, 0, 0), 
                           (indicator_x, height_bar_y - 5), 
                           (indicator_x, height_bar_y + height_bar_height + 5), 3)
            
            # Velocity text
            velocity_text = self.small_font.render(f"Max Velocity: {self.velocity:.0f}px/s - Mouse wheel to adjust", True, (255, 255, 255))
            self.screen.blit(velocity_text, (height_bar_x, height_bar_y - 25))
        
        # Draw turn indicator
        if self.waiting_for_arrow:
            turn_text = f"Waiting for arrow..."
            turn_color = (255, 255, 0)  # Yellow for waiting
        else:
            turn_text = f"Turn: {self.current_turn.title()}"
            turn_color = (255, 255, 255)  # White for normal turn
        
        turn_surface = self.font.render(turn_text, True, turn_color)
        self.screen.blit(turn_surface, (self.width // 2 - 50, 50))
        
        # Draw AI type indicator
        ai_text = f"AI: {self.ai_type.replace('_', '-').title()}"
        if self.ai_type == "rl" and not self.rl_ai.is_trained():
            ai_text += " (Untrained)"
        ai_surface = self.small_font.render(ai_text, True, (255, 255, 255))
        self.screen.blit(ai_surface, (self.width // 2 - 50, 80))
        
        # Draw controls hint
        controls_text = "Press T to toggle AI type"
        controls_surface = self.small_font.render(controls_text, True, (200, 200, 200))
        self.screen.blit(controls_surface, (self.width // 2 - 80, 100))
        
        # Draw wind indicator (like Worms)
        if self.current_turn == "player" and not self.game_over:
            wind_text = "Wind: None"
            wind_surface = self.small_font.render(wind_text, True, (255, 255, 255))
            self.screen.blit(wind_surface, (self.width - 150, 50))
        
        # Draw game over screen
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            if self.winner == "player":
                win_text = "Penguin Wins!"
                color = (0, 255, 0)
            else:
                win_text = "Crab Wins!"
                color = (255, 0, 0)
            
            win_surface = self.font.render(win_text, True, color)
            win_rect = win_surface.get_rect(center=(self.width // 2, self.height // 2))
            self.screen.blit(win_surface, win_rect)
            
            restart_text = self.small_font.render("Press R to restart", True, (255, 255, 255))
            restart_rect = restart_text.get_rect(center=(self.width // 2, self.height // 2 + 50))
            self.screen.blit(restart_text, restart_rect)
    
    def draw(self):
        """Draw the game."""
        # Clear screen
        self.screen.fill((135, 206, 235))  # Sky blue background
        
        # Draw ground
        pygame.draw.rect(self.screen, (34, 139, 34), (0, 500, self.width, 100))
        
        # Draw entities
        self.penguin_fortress.draw(self.screen)
        self.crab_fortress.draw(self.screen)
        self.penguin.draw(self.screen)
        self.crab.draw(self.screen)
        
        # Draw moving walls
        self.top_wall.draw(self.screen)
        self.bottom_wall.draw(self.screen)
        
        # Draw arrows
        for arrow in self.active_arrows:
            arrow.draw(self.screen)
        
        # Draw UI
        self.draw_ui()
        
        pygame.display.flip()
    
    def update(self):
        """Update game state."""
        self.handle_events()
        
        if not self.game_over:
            # Calculate delta time once for all updates
            current_time = pygame.time.get_ticks() / 1000.0
            dt = current_time - self.last_time
            dt = min(dt, 1.0 / 30.0)  # Cap at 30 FPS minimum
            self.last_time = current_time
            
            self.update_player_input()
            self.update_ai_turn()
            self.update_arrows_with_dt(dt)
            self.update_walls_with_dt(dt)
        
        # Handle restart
        keys = pygame.key.get_pressed()
        if keys[pygame.K_r] and self.game_over:
            self.restart_game()
    
    def restart_game(self):
        """Restart the game."""
        self.game_over = False
        self.winner = None
        self.current_turn = "player"
        self.active_arrows.clear()
        self.power = 50.0  # Reset to starting power
        self.velocity = 1000.0  # Reset to half the velocity range
        self.waiting_for_arrow = False  # Reset waiting state
        self.setup_entities()
    
    def run(self):
        """Main game loop."""
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
