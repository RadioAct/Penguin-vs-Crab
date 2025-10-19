import pygame
import math
from typing import Tuple, Optional

class Fortress:
    """Represents a fortress with health and visual properties."""
    
    def __init__(self, x: int, y: int, width: int, height: int, color: Tuple[int, int, int]):
        self.rect = pygame.Rect(x, y, width, height)
        self.max_health = 100
        self.health = self.max_health
        self.color = color
        
    def take_damage(self, damage: int) -> None:
        """Reduce fortress health by damage amount."""
        self.health = max(0, self.health - damage)
    
    def is_destroyed(self) -> bool:
        """Check if fortress is destroyed."""
        return self.health <= 0
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the fortress on screen."""
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, (0, 0, 0), self.rect, 2)
        
        # Draw health bar
        health_bar_width = self.rect.width
        health_bar_height = 10
        health_bar_x = self.rect.x
        health_bar_y = self.rect.y - 20
        
        # Background
        pygame.draw.rect(screen, (255, 0, 0), 
                        (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
        
        # Health
        health_width = int((self.health / self.max_health) * health_bar_width)
        pygame.draw.rect(screen, (0, 255, 0), 
                        (health_bar_x, health_bar_y, health_width, health_bar_height))

class Character:
    """Base class for characters (Penguin and Crab)."""
    
    def __init__(self, x: int, y: int, color: Tuple[int, int, int], max_hp: int = 3):
        self.x = x
        self.y = y
        self.color = color
        self.max_hp = max_hp
        self.hp = max_hp
        self.width = 60  # Updated to match sprite size
        self.height = 60  # Updated to match sprite size
        
    @property
    def rect(self) -> pygame.Rect:
        """Get character's collision rectangle."""
        return pygame.Rect(self.x - self.width//2, self.y - self.height//2, 
                          self.width, self.height)
    
    def take_damage(self, damage: int = 1) -> None:
        """Reduce character health by damage amount."""
        self.hp = max(0, self.hp - damage)
    
    def is_dead(self) -> bool:
        """Check if character is dead."""
        return self.hp <= 0
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the character on screen."""
        # Draw character body
        pygame.draw.ellipse(screen, self.color, self.rect)
        pygame.draw.ellipse(screen, (0, 0, 0), self.rect, 2)
        
        # Draw HP indicator
        hp_text = f"HP: {self.hp}/{self.max_hp}"
        font = pygame.font.Font(None, 24)
        text_surface = font.render(hp_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.x, self.y - 30))
        screen.blit(text_surface, text_rect)

class Penguin(Character):
    """The player-controlled penguin character."""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, (0, 100, 255))  # Blue color
        self.weapons = ["bow", "shield", "axe"]
        
        # Load and scale penguin sprite
        try:
            self.sprite = pygame.image.load("penguin.png")
            # Scale sprite to appropriate size (60x60 pixels)
            self.sprite = pygame.transform.scale(self.sprite, (60, 60))
            self.sprite_rect = self.sprite.get_rect()
        except pygame.error:
            self.sprite = None
            print("Warning: Could not load penguin.png, using fallback graphics")
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the penguin with sprite."""
        if self.sprite:
            # Draw sprite centered on character position
            sprite_rect = self.sprite_rect.copy()
            sprite_rect.center = (self.x, self.y)
            screen.blit(self.sprite, sprite_rect)
        else:
            # Fallback to original drawing method
            super().draw(screen)
        
        # Draw HP indicator
        hp_text = f"HP: {self.hp}/{self.max_hp}"
        font = pygame.font.Font(None, 24)
        text_surface = font.render(hp_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.x, self.y - 40))
        screen.blit(text_surface, text_rect)

class Crab(Character):
    """The AI-controlled crab character."""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, (255, 100, 100))  # Red color
        self.weapons = ["sword", "horse"]
        
        # Load and scale crab sprite
        try:
            self.sprite = pygame.image.load("crab.png")
            # Scale sprite to appropriate size (60x60 pixels)
            self.sprite = pygame.transform.scale(self.sprite, (60, 60))
            self.sprite_rect = self.sprite.get_rect()
        except pygame.error:
            self.sprite = None
            print("Warning: Could not load crab.png, using fallback graphics")
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the crab with sprite."""
        if self.sprite:
            # Draw sprite centered on character position
            sprite_rect = self.sprite_rect.copy()
            sprite_rect.center = (self.x, self.y)
            screen.blit(self.sprite, sprite_rect)
        else:
            # Fallback to original drawing method
            super().draw(screen)
        
        # Draw HP indicator
        hp_text = f"HP: {self.hp}/{self.max_hp}"
        font = pygame.font.Font(None, 24)
        text_surface = font.render(hp_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.x, self.y - 40))
        screen.blit(text_surface, text_rect)

class Arrow:
    """Represents a fired arrow with physics properties."""
    
    def __init__(self, start_x: float, start_y: float, angle: float, velocity: float, owner: str):
        self.start_x = start_x
        self.start_y = start_y
        self.angle = angle
        self.velocity = velocity
        self.owner = owner  # "player" or "ai"
        self.current_x = start_x
        self.current_y = start_y
        self.time = 0
        self.active = True
        self.trajectory = []
        
        # Calculate initial velocity components (same as calculate_trajectory_line)
        self.vx = velocity * math.cos(angle)
        self.vy = velocity * math.sin(angle)
        
        # Direction correction: AI (crab) shoots leftward, player (penguin) shoots rightward
        if self.owner == "ai":
            # For AI shooting leftward, negate the horizontal velocity
            self.vx = -abs(self.vx)  # Make horizontal velocity negative for leftward movement
        
    def update(self, dt: float, physics) -> None:
        """Update arrow position using the same ballistic physics as calculate_trajectory_line."""
        if not self.active:
            return
        
        # Use the exact same ballistic physics as calculate_trajectory_line
        # Update position using current velocities
        self.current_x += self.vx * dt
        self.current_y -= self.vy * dt  # Negative because screen y increases downward
        
        # Apply gravity to vertical velocity
        self.vy -= physics.gravity * dt
        
        self.time += dt
        
        # Deactivate if off screen horizontally (left/right), hit ground, or max flight time reached
        max_flight_time = 20.0  # Maximum 20 seconds flight time
        if (self.current_x > 1300 or self.current_x < -200 or 
            self.current_y > 500 or self.time > max_flight_time):  # Ground level or timeout
            self.active = False
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the arrow on screen."""
        if not self.active:
            return
        
        # Calculate current velocity magnitude and direction
        current_speed = math.sqrt(self.vx * self.vx + self.vy * self.vy)
        if current_speed > 0:
            # Draw arrow pointing in direction of current velocity
            arrow_length = 15
            arrow_end_x = self.current_x + (self.vx / current_speed) * arrow_length
            arrow_end_y = self.current_y - (self.vy / current_speed) * arrow_length
        else:
            # Fallback if velocity is zero
            arrow_end_x = self.current_x + 10
            arrow_end_y = self.current_y
        
        color = (255, 255, 0) if self.owner == "player" else (255, 0, 255)
        pygame.draw.line(screen, color, 
                        (self.current_x, self.current_y), 
                        (arrow_end_x, arrow_end_y), 3)

class MovingWall:
    """Represents a moving wall that creates obstacles for projectiles."""
    
    def __init__(self, x: int, width: int, color: Tuple[int, int, int], wall_type: str = "top"):
        self.x = x
        self.width = width
        self.color = color
        self.wall_type = wall_type  # "top" or "bottom"
        self.gap_center = 300  # Will be updated by game
        
    def update(self, gap_center: float, screen_height: int):
        """Update wall position based on gap center movement."""
        self.gap_center = gap_center
        
    def get_collision_rect(self, screen_height: int) -> pygame.Rect:
        """Get the collision rectangle for this wall."""
        gap_height = 100  # Height of the gap between walls
        
        if self.wall_type == "top":
            # Top wall extends from top of screen down to gap
            wall_top = 0
            wall_bottom = self.gap_center - gap_height // 2
            return pygame.Rect(self.x, wall_top, self.width, wall_bottom - wall_top)
        else:  # "bottom"
            # Bottom wall extends from gap up to bottom of screen
            wall_top = self.gap_center + gap_height // 2
            wall_bottom = screen_height
            return pygame.Rect(self.x, wall_top, self.width, wall_bottom - wall_top)
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the wall on screen."""
        screen_height = screen.get_height()
        collision_rect = self.get_collision_rect(screen_height)
        
        # Draw the wall
        pygame.draw.rect(screen, self.color, collision_rect)
        pygame.draw.rect(screen, (0, 0, 0), collision_rect, 2)
        
        # Add some visual detail
        inner_rect = pygame.Rect(collision_rect.x + 5, collision_rect.y + 5, 
                                collision_rect.width - 10, collision_rect.height - 10)
        pygame.draw.rect(screen, (100, 100, 100), inner_rect)
