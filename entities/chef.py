import pygame
from config import *

class Chef:
    def __init__(self, x, y, kitchen):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 50
        self.kitchen = kitchen
        self.speed = CHEF_SPEED
        self.stamina = CHEF_STAMINA_MAX
        self.max_stamina = CHEF_STAMINA_MAX
        
        self.holding_item = None
        self.facing_direction = 'down'
        
        self.skill_active = False
        self.skill_timer = 0
        self.skill_cooldown = 0
        
        self.interaction_range = 60
        self.is_interacting = False
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.is_moving = False
        
    def reset(self):
        self.x = 400
        self.y = 400
        self.stamina = CHEF_STAMINA_MAX
        self.holding_item = None
        self.skill_active = False
        self.skill_timer = 0
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2, 
                          self.width, self.height)
        
    def move(self, dx, dy, dt, obstacles):
        if dx == 0 and dy == 0:
            self.is_moving = False
            return
            
        self.is_moving = True
        
        if dx > 0:
            self.facing_direction = 'right'
        elif dx < 0:
            self.facing_direction = 'left'
        elif dy > 0:
            self.facing_direction = 'down'
        elif dy < 0:
            self.facing_direction = 'up'
            
        current_speed = self.speed
        if self.skill_active:
            current_speed *= CHEF_SKILL_SPEED_MULTIPLIER
            
        new_x = self.x + dx * current_speed * dt
        new_y = self.y + dy * current_speed * dt
        
        test_rect = pygame.Rect(new_x - self.width // 2, self.y - self.height // 2,
                               self.width, self.height)
        can_move_x = True
        for obstacle in obstacles:
            if test_rect.colliderect(obstacle):
                can_move_x = False
                break
                
        if can_move_x:
            self.x = max(self.width // 2, min(KITCHEN_WIDTH - self.width // 2, new_x))
            
        test_rect = pygame.Rect(self.x - self.width // 2, new_y - self.height // 2,
                               self.width, self.height)
        can_move_y = True
        for obstacle in obstacles:
            if test_rect.colliderect(obstacle):
                can_move_y = False
                break
                
        if can_move_y:
            self.y = max(self.height // 2, min(KITCHEN_HEIGHT - self.height // 2, new_y))
            
    def update(self, dt):
        if self.skill_active:
            self.skill_timer -= dt * 1000
            self.stamina -= CHEF_STAMINA_DRAIN * dt
            if self.skill_timer <= 0 or self.stamina <= 0:
                self.skill_active = False
                self.skill_cooldown = 5000
        else:
            if self.skill_cooldown > 0:
                self.skill_cooldown -= dt * 1000
            self.stamina = min(self.max_stamina, self.stamina + CHEF_STAMINA_REGEN * dt)
            
        self.animation_timer += dt
        if self.animation_timer >= 0.1:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
            
    def activate_skill(self):
        if not self.skill_active and self.skill_cooldown <= 0 and self.stamina > 20:
            self.skill_active = True
            self.skill_timer = CHEF_SKILL_DURATION
            return True
        return False
        
    def can_interact_with(self, facility):
        distance = pygame.math.Vector2(self.x - facility.x, self.y - facility.y).length()
        return distance <= self.interaction_range
        
    def pick_up(self, item):
        if self.holding_item is None:
            self.holding_item = item
            return True
        return False
        
    def put_down(self):
        if self.holding_item:
            item = self.holding_item
            self.holding_item = None
            return item
        return None
        
    def render(self, screen, offset_x=0, offset_y=0):
        body_color = WHITE
        head_color = (255, 220, 180)
        hat_color = WHITE
        apron_color = (200, 50, 50)
        
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        if self.skill_active:
            glow_surface = pygame.Surface((60, 70), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_surface, (255, 215, 0, 100), (0, 0, 60, 70))
            screen.blit(glow_surface, (x - 30, y - 35))
            
        pygame.draw.ellipse(screen, head_color, (x - 12, y - 25, 24, 24))
        
        hat_points = [
            (x - 15, y - 20),
            (x, y - 45),
            (x + 15, y - 20)
        ]
        pygame.draw.polygon(screen, hat_color, hat_points)
        pygame.draw.polygon(screen, LIGHT_GRAY, hat_points, 2)
        
        pygame.draw.ellipse(screen, body_color, (x - 15, y - 5, 30, 35))
        
        pygame.draw.rect(screen, apron_color, (x - 10, y + 5, 20, 20))
        
        leg_offset = 0
        if self.is_moving:
            leg_offset = int(pygame.time.get_ticks() / 100) % 6 - 3
            
        pygame.draw.ellipse(screen, DARK_GRAY, (x - 12, y + 25 + leg_offset, 10, 8))
        pygame.draw.ellipse(screen, DARK_GRAY, (x + 2, y + 25 - leg_offset, 10, 8))
        
        if self.holding_item:
            item_x = x + 15 if self.facing_direction == 'right' else x - 25
            item_y = y
            self.holding_item.render(screen, item_x, item_y)
            
    def render_stamina_bar(self, screen, x, y, width, height):
        pygame.draw.rect(screen, DARK_GRAY, (x - 2, y - 2, width + 4, height + 4))
        pygame.draw.rect(screen, BLACK, (x, y, width, height))
        
        fill_width = int((self.stamina / self.max_stamina) * width)
        color = GREEN if self.stamina > 30 else ORANGE if self.stamina > 15 else RED
        pygame.draw.rect(screen, color, (x, y, fill_width, height))
        
        if self.skill_active:
            pygame.draw.rect(screen, YELLOW, (x, y, width, height), 2)
        elif self.skill_cooldown > 0:
            cooldown_width = int((1 - self.skill_cooldown / 5000) * width)
            pygame.draw.rect(screen, GRAY, (x, y, cooldown_width, height))
