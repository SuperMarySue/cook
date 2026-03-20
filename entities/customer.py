import pygame
import random
import math
from config import *

class Customer:
    def __init__(self, is_critic=False):
        self.is_critic = is_critic
        self.x = -50
        self.y = 500
        self.target_x = 0
        self.target_y = 0
        self.width = 30
        self.height = 40
        
        self.state = 'entering'
        self.order = None
        self.patience = CUSTOMER_PATIENCE_CRITIC if is_critic else CUSTOMER_PATIENCE_NORMAL
        self.max_patience = self.patience
        self.happiness = 100
        self.has_left = False
        self.served = False
        
        self.seat_index = -1
        self.animation_frame = 0
        self.animation_timer = 0
        
        self.body_color = random.choice([BLUE, GREEN, ORANGE, (150, 100, 200)])
        self.hat_color = random.choice([RED, YELLOW, WHITE, GRAY])
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
                          
    def assign_seat(self, seat_index, seat_x, seat_y):
        self.seat_index = seat_index
        self.target_x = seat_x
        self.target_y = seat_y
        
    def update(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= 0.15:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
            
        if self.state == 'entering':
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance > 5:
                speed = 100
                self.x += (dx / distance) * speed * dt
                self.y += (dy / distance) * speed * dt
            else:
                self.x = self.target_x
                self.y = self.target_y
                self.state = 'waiting'
                
        elif self.state == 'waiting':
            if not self.served:
                self.patience -= dt * 1000
                
                if self.patience < self.max_patience * 0.3:
                    self.happiness = max(0, self.happiness - CUSTOMER_HAPPINESS_DECAY_RATE * dt * 10)
                else:
                    self.happiness = max(0, self.happiness - CUSTOMER_HAPPINESS_DECAY_RATE * dt)
                    
                if self.patience <= 0 or self.happiness <= 0:
                    self.state = 'leaving'
                    self.target_x = -50
                    self.happiness = 0
                    
        elif self.state == 'eating':
            self.patience -= dt * 1000
            if self.patience <= 0:
                self.state = 'leaving'
                self.target_x = -50
                
        elif self.state == 'leaving':
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance > 5:
                speed = 150
                self.x += (dx / distance) * speed * dt
                self.y += (dy / distance) * speed * dt
            else:
                self.has_left = True
                
    def serve(self, quality):
        self.served = True
        self.state = 'eating'
        
        quality_bonus = (quality - 50) * 0.5
        time_bonus = (self.patience / self.max_patience) * 20
        
        self.happiness = min(100, self.happiness + quality_bonus + time_bonus)
        
        if self.is_critic:
            self.happiness = min(100, self.happiness * 1.2)
            
        self.patience = 5000
        
    def get_reward(self):
        base_reward = self.order.recipe['base_price'] if self.order else 50
        happiness_multiplier = self.happiness / 100
        critic_bonus = 1.5 if self.is_critic else 1.0
        return int(base_reward * happiness_multiplier * critic_bonus)
        
    def render(self, screen, offset_x=0, offset_y=0):
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        if self.is_critic:
            pygame.draw.circle(screen, YELLOW, (x, y - 35), 8)
            font = pygame.font.Font(None, 16)
            text = font.render("★", True, ORANGE)
            screen.blit(text, (x - 5, y - 40))
            
        pygame.draw.ellipse(screen, (255, 220, 180), (x - 10, y - 20, 20, 20))
        
        pygame.draw.rect(screen, self.hat_color, (x - 12, y - 30, 24, 12))
        
        pygame.draw.ellipse(screen, self.body_color, (x - 12, y - 5, 24, 30))
        
        leg_offset = 0
        if self.state == 'entering' or self.state == 'leaving':
            leg_offset = int(math.sin(pygame.time.get_ticks() / 100) * 3)
            
        pygame.draw.ellipse(screen, DARK_GRAY, (x - 10, y + 20 + leg_offset, 8, 6))
        pygame.draw.ellipse(screen, DARK_GRAY, (x + 2, y + 20 - leg_offset, 8, 6))
        
        if self.state == 'waiting':
            self.render_mood_icon(screen, x, y - 45)
            self.render_patience_bar(screen, x - 15, y + 30, 30, 4)
            
    def render_mood_icon(self, screen, x, y):
        if self.happiness > 70:
            pygame.draw.arc(screen, BLACK, (x - 8, y - 4, 16, 12), 3.14, 0, 2)
            pygame.draw.circle(screen, BLACK, (x - 4, y - 2), 2)
            pygame.draw.circle(screen, BLACK, (x + 4, y - 2), 2)
        elif self.happiness > 40:
            pygame.draw.line(screen, BLACK, (x - 6, y), (x + 6, y), 2)
            pygame.draw.circle(screen, BLACK, (x - 4, y - 2), 2)
            pygame.draw.circle(screen, BLACK, (x + 4, y - 2), 2)
        else:
            pygame.draw.arc(screen, RED, (x - 8, y, 16, 12), 0, 3.14, 2)
            pygame.draw.circle(screen, BLACK, (x - 4, y - 2), 2)
            pygame.draw.circle(screen, BLACK, (x + 4, y - 2), 2)
            
    def render_patience_bar(self, screen, x, y, width, height):
        pygame.draw.rect(screen, DARK_GRAY, (x - 1, y - 1, width + 2, height + 2))
        pygame.draw.rect(screen, BLACK, (x, y, width, height))
        
        fill_width = int((self.patience / self.max_patience) * width)
        color = GREEN if self.patience > self.max_patience * 0.5 else ORANGE if self.patience > self.max_patience * 0.25 else RED
        pygame.draw.rect(screen, color, (x, y, fill_width, height))
