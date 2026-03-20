import pygame
import sys
import json
import random
import math
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple

pygame.init()
pygame.font.init()

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 150, 0)
BLUE = (0, 100, 200)
LIGHT_BLUE = (100, 180, 255)
YELLOW = (255, 220, 0)
ORANGE = (255, 150, 0)
BROWN = (139, 90, 43)
DARK_BROWN = (101, 67, 33)
BEIGE = (245, 245, 220)
CREAM = (255, 253, 208)
GOLD = (255, 215, 0)
SKIN = (255, 200, 150)
CHEF_WHITE = (250, 250, 255)
TABLE_WOOD = (160, 120, 80)
FLOOR_TILE_1 = (240, 230, 210)
FLOOR_TILE_2 = (220, 210, 190)

class GameState(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    COOKING_MINIGAME = auto()
    DAY_END = auto()
    UPGRADE_SHOP = auto()
    VICTORY = auto()

class IngredientType(Enum):
    VEGETABLE = "蔬菜"
    MEAT = "肉类"
    FLOUR = "面粉"
    RICE = "米饭"
    EGG = "鸡蛋"
    FISH = "鱼肉"

class DishType(Enum):
    SALAD = "沙拉"
    STEAK = "牛排"
    PASTA = "意大利面"
    FRIED_RICE = "炒饭"
    OMELET = "煎蛋卷"
    FISH_PLATE = "鱼排"

class CustomerType(Enum):
    NORMAL = "普通顾客"
    CRITIC = "美食评论家"
    VIP = "VIP顾客"

class EquipmentType(Enum):
    FRIDGE = "冰箱"
    STOVE = "炉灶"
    CUTTING_BOARD = "切菜板"
    SERVING_TABLE = "上菜区"
    TRASH = "垃圾桶"
    TABLE = "餐桌"

@dataclass
class Ingredient:
    type: IngredientType
    name: str
    is_cooked: bool = False
    is_cut: bool = False
    quality: float = 1.0

@dataclass
class Dish:
    type: DishType
    name: str
    ingredients: List[IngredientType]
    cook_time: int
    price: int
    reputation: int
    is_cooked: bool = False
    quality: float = 1.0

DISH_RECIPES = {
    DishType.SALAD: Dish(DishType.SALAD, "沙拉", [IngredientType.VEGETABLE], 0, 30, 5),
    DishType.STEAK: Dish(DishType.STEAK, "牛排", [IngredientType.MEAT], 8, 80, 15),
    DishType.PASTA: Dish(DishType.PASTA, "意大利面", [IngredientType.FLOUR, IngredientType.VEGETABLE], 6, 60, 10),
    DishType.FRIED_RICE: Dish(DishType.FRIED_RICE, "炒饭", [IngredientType.RICE, IngredientType.EGG], 5, 50, 8),
    DishType.OMELET: Dish(DishType.OMELET, "煎蛋卷", [IngredientType.EGG], 4, 40, 6),
    DishType.FISH_PLATE: Dish(DishType.FISH_PLATE, "鱼排", [IngredientType.FISH], 7, 70, 12),
}

INGREDIENT_COLORS = {
    IngredientType.VEGETABLE: GREEN,
    IngredientType.MEAT: RED,
    IngredientType.FLOUR: WHITE,
    IngredientType.RICE: (255, 255, 240),
    IngredientType.EGG: YELLOW,
    IngredientType.FISH: LIGHT_BLUE,
}

class Particle:
    def __init__(self, x: float, y: float, vx: float, vy: float, 
                 color: Tuple[int, int, int], lifetime: int, size: int = 3):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.lifetime -= 1
        
    def draw(self, screen: pygame.Surface):
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha), (self.size, self.size), self.size)
        screen.blit(surf, (int(self.x - self.size), int(self.y - self.size)))
        
    def is_dead(self) -> bool:
        return self.lifetime <= 0

class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []
        
    def add_particle(self, x: float, y: float, vx: float, vy: float, 
                     color: Tuple[int, int, int], lifetime: int, size: int = 3):
        self.particles.append(Particle(x, y, vx, vy, color, lifetime, size))
        
    def add_fire_effect(self, x: float, y: float):
        for _ in range(3):
            vx = random.uniform(-1, 1)
            vy = random.uniform(-2, -0.5)
            color = random.choice([ORANGE, RED, YELLOW])
            self.add_particle(x + random.randint(-10, 10), y, vx, vy, color, 30)
            
    def add_steam_effect(self, x: float, y: float):
        for _ in range(2):
            vx = random.uniform(-0.5, 0.5)
            vy = random.uniform(-1.5, -0.5)
            self.add_particle(x + random.randint(-5, 5), y, vx, vy, (220, 220, 220), 40, 4)
            
    def add_sparkle_effect(self, x: float, y: float):
        for _ in range(12):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 6)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.add_particle(x, y, vx, vy, GOLD, 40, 5)
            
    def add_smoke_effect(self, x: float, y: float):
        for _ in range(5):
            vx = random.uniform(-1, 1)
            vy = random.uniform(-2, -0.5)
            self.add_particle(x + random.randint(-10, 10), y, vx, vy, (80, 80, 80), 50, 6)
            
    def add_coin_effect(self, x: float, y: float):
        for _ in range(8):
            vx = random.uniform(-2, 2)
            vy = random.uniform(-4, -1)
            self.add_particle(x, y, vx, vy, GOLD, 30, 4)
        
    def update(self):
        for particle in self.particles[:]:
            particle.update()
            if particle.is_dead():
                self.particles.remove(particle)
                
    def draw(self, screen: pygame.Surface):
        for particle in self.particles:
            particle.draw(screen)

class Button:
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 color: Tuple[int, int, int] = BLUE, hover_color: Tuple[int, int, int] = LIGHT_BLUE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        
    def update(self, mouse_pos: Tuple[int, int]):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
        
    def is_clicked(self, event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

class Chef:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 50
        self.speed = 4
        self.base_speed = 4
        self.stamina = 100
        self.max_stamina = 100
        self.stamina_regen = 0.3
        self.stamina_drain = 0.8
        self.is_skill_active = False
        self.skill_duration = 0
        self.max_skill_duration = 180
        self.skill_cooldown = 0
        self.holding_item: Optional[Ingredient] = None
        self.holding_dish: Optional[Dish] = None
        self.direction = "down"
        self.anim_frame = 0
        self.anim_timer = 0
        
    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - self.width//2, self.y - self.height//2, 
                          self.width, self.height)
    
    def update(self, keys):
        if self.skill_cooldown > 0:
            self.skill_cooldown -= 1
            
        if self.is_skill_active:
            self.skill_duration -= 1
            self.stamina -= self.stamina_drain
            if self.skill_duration <= 0 or self.stamina <= 0:
                self.is_skill_active = False
                self.speed = self.base_speed
                self.skill_cooldown = 300
        else:
            if self.stamina < self.max_stamina:
                self.stamina += self.stamina_regen
                
        dx, dy = 0, 0
        moving = False
        
        if keys.get(pygame.K_w, False) or keys.get(pygame.K_UP, False):
            dy = -1
            self.direction = "up"
            moving = True
        if keys.get(pygame.K_s, False) or keys.get(pygame.K_DOWN, False):
            dy = 1
            self.direction = "down"
            moving = True
        if keys.get(pygame.K_a, False) or keys.get(pygame.K_LEFT, False):
            dx = -1
            self.direction = "left"
            moving = True
        if keys.get(pygame.K_d, False) or keys.get(pygame.K_RIGHT, False):
            dx = 1
            self.direction = "right"
            moving = True
            
        if moving:
            length = math.sqrt(dx**2 + dy**2)
            if length > 0:
                dx /= length
                dy /= length
            self.x += dx * self.speed
            self.y += dy * self.speed
            
            self.anim_timer += 1
            if self.anim_timer >= 8:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 4
        else:
            self.anim_frame = 0
            self.anim_timer = 0
            
        margin = 80
        self.x = max(margin + self.width//2, min(SCREEN_WIDTH - margin - self.width//2, self.x))
        self.y = max(100 + self.height//2, min(SCREEN_HEIGHT - 100 - self.height//2, self.y))
        
    def activate_skill(self):
        if self.skill_cooldown <= 0 and self.stamina > 20 and not self.is_skill_active:
            self.is_skill_active = True
            self.skill_duration = self.max_skill_duration
            self.speed = self.base_speed * 1.8
            return True
        return False
        
    def draw(self, screen: pygame.Surface):
        x, y = int(self.x - self.width//2), int(self.y - self.height//2)
        
        shadow = pygame.Surface((self.width + 10, self.height//3), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 50), (0, 0, self.width + 10, self.height//3))
        screen.blit(shadow, (x - 5, y + self.height - 10))
        
        if self.is_skill_active:
            glow = pygame.Surface((self.width + 20, self.height + 20), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (*GOLD, 100), (0, 0, self.width + 20, self.height + 20))
            screen.blit(glow, (x - 10, y - 10))
        
        body_color = CHEF_WHITE
        pygame.draw.ellipse(screen, body_color, (x + 10, y + 20, 30, 35))
        
        head_color = SKIN
        pygame.draw.circle(screen, head_color, (x + 25, y + 15), 12)
        
        hat_rect = pygame.Rect(x + 12, y - 5, 26, 18)
        pygame.draw.rect(screen, CHEF_WHITE, hat_rect)
        pygame.draw.rect(screen, GRAY, (x + 10, y + 10, 30, 4))
        
        if self.direction == "down":
            pygame.draw.circle(screen, BLACK, (x + 20, y + 14), 2)
            pygame.draw.circle(screen, BLACK, (x + 30, y + 14), 2)
            pygame.draw.arc(screen, BLACK, (x + 20, y + 16, 10, 6), 0, math.pi, 1)
        elif self.direction == "up":
            pass
        elif self.direction == "left":
            pygame.draw.circle(screen, BLACK, (x + 18, y + 14), 2)
            pygame.draw.arc(screen, BLACK, (x + 16, y + 16, 8, 6), 0, math.pi, 1)
        elif self.direction == "right":
            pygame.draw.circle(screen, BLACK, (x + 32, y + 14), 2)
            pygame.draw.arc(screen, BLACK, (x + 26, y + 16, 8, 6), 0, math.pi, 1)
        
        leg_offset = [0, 3, 0, -3][self.anim_frame] if self.anim_frame > 0 else 0
        pygame.draw.rect(screen, BLACK, (x + 15, y + 50 + leg_offset, 8, 12))
        pygame.draw.rect(screen, BLACK, (x + 27, y + 50 - leg_offset, 8, 12))
        
        if self.holding_item:
            color = INGREDIENT_COLORS.get(self.holding_item.type, GREEN)
            pygame.draw.circle(screen, color, (x + 45, y + 25), 10)
            pygame.draw.circle(screen, BLACK, (x + 45, y + 25), 10, 1)
        elif self.holding_dish:
            pygame.draw.ellipse(screen, WHITE, (x + 40, y + 20, 20, 12))
            pygame.draw.ellipse(screen, ORANGE, (x + 42, y + 18, 16, 8))
            pygame.draw.ellipse(screen, BLACK, (x + 40, y + 20, 20, 12), 1)

class Equipment:
    def __init__(self, x: float, y: float, width: float, height: float, 
                 eq_type: EquipmentType, name: str):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.type = eq_type
        self.name = name
        self.level = 1
        self.contents: List[Ingredient] = []
        self.cooking_dish: Optional[Dish] = None
        self.cooking_progress = 0
        self.max_cooking_progress = 0
        self.is_cooking = False
        self.is_burning = False
        
    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def can_interact(self, chef: Chef) -> bool:
        dist = math.sqrt((chef.x - (self.x + self.width/2))**2 + 
                        (chef.y - (self.y + self.height/2))**2)
        return dist < 70
    
    def update(self):
        if self.is_cooking and self.cooking_dish:
            self.cooking_progress += 1
            if self.cooking_progress >= self.max_cooking_progress + 180:
                self.is_burning = True
            elif self.cooking_progress >= self.max_cooking_progress:
                self.cooking_dish.is_cooked = True
                
    def start_cooking(self, dish: Dish):
        self.cooking_dish = dish
        self.cooking_progress = 0
        self.max_cooking_progress = dish.cook_time * 60
        self.is_cooking = True
        self.is_burning = False
        
    def stop_cooking(self) -> Optional[Dish]:
        if self.cooking_dish:
            dish = self.cooking_dish
            if self.is_burning:
                dish.quality = 0.3
            elif dish.is_cooked:
                dish.quality = 1.0
            else:
                dish.quality = 0.5
            self.cooking_dish = None
            self.cooking_progress = 0
            self.is_cooking = False
            self.is_burning = False
            return dish
        return None
        
    def draw(self, screen: pygame.Surface, particles: ParticleSystem, font: pygame.font.Font):
        if self.type == EquipmentType.FRIDGE:
            self.draw_fridge(screen, font)
        elif self.type == EquipmentType.STOVE:
            self.draw_stove(screen, particles, font)
        elif self.type == EquipmentType.CUTTING_BOARD:
            self.draw_cutting_board(screen, font)
        elif self.type == EquipmentType.SERVING_TABLE:
            self.draw_serving_table(screen, font)
        elif self.type == EquipmentType.TRASH:
            self.draw_trash(screen, font)
        elif self.type == EquipmentType.TABLE:
            self.draw_table(screen, font)
            
    def draw_fridge(self, screen: pygame.Surface, font: pygame.font.Font):
        body_color = (220, 240, 255)
        pygame.draw.rect(screen, body_color, self.get_rect())
        pygame.draw.rect(screen, (180, 200, 220), self.get_rect(), 3)
        
        pygame.draw.line(screen, (180, 200, 220), 
                        (self.x + self.width//2, self.y + 5),
                        (self.x + self.width//2, self.y + self.height - 5), 2)
        
        pygame.draw.rect(screen, (160, 180, 200), 
                        (self.x + self.width//2 - 3, self.y + 20, 6, 20))
        pygame.draw.rect(screen, (160, 180, 200), 
                        (self.x + self.width//2 - 3, self.y + self.height - 40, 6, 20))
        
        name_surf = font.render(self.name, True, BLACK)
        screen.blit(name_surf, (self.x + 5, self.y - 20))
        
    def draw_stove(self, screen: pygame.Surface, particles: ParticleSystem, font: pygame.font.Font):
        body_color = (80, 80, 80) if not self.is_cooking else (100, 60, 60)
        pygame.draw.rect(screen, body_color, self.get_rect())
        pygame.draw.rect(screen, (50, 50, 50), self.get_rect(), 3)
        
        burner_color = (60, 60, 60) if not self.is_cooking else (
            ORANGE if not self.is_burning else DARK_GRAY)
        pygame.draw.circle(screen, burner_color, 
                          (int(self.x + self.width//2), int(self.y + self.height//2 - 5)), 20)
        pygame.draw.circle(screen, (40, 40, 40), 
                          (int(self.x + self.width//2), int(self.y + self.height//2 - 5)), 20, 3)
        
        pygame.draw.rect(screen, (60, 60, 60), 
                        (self.x + 10, self.y + self.height - 20, self.width - 20, 15))
        pygame.draw.circle(screen, RED, (int(self.x + 20), int(self.y + self.height - 12)), 4)
        
        if self.is_cooking and self.cooking_dish:
            particles.add_fire_effect(self.x + self.width/2, self.y + self.height/2)
            if self.cooking_dish.is_cooked:
                particles.add_steam_effect(self.x + self.width/2, self.y + self.height/2)
            if self.is_burning:
                particles.add_smoke_effect(self.x + self.width/2, self.y + self.height/2)
                
            bar_width = self.width - 10
            progress = min(1.0, self.cooking_progress / self.max_cooking_progress)
            bar_y = self.y - 25
            pygame.draw.rect(screen, (60, 60, 60), (self.x + 5, bar_y, bar_width, 10))
            if self.is_burning:
                bar_color = DARK_GRAY
            elif self.cooking_dish.is_cooked:
                bar_color = GREEN
            else:
                bar_color = YELLOW
            pygame.draw.rect(screen, bar_color, 
                           (self.x + 5, bar_y, int(bar_width * progress), 10))
            
        name_surf = font.render(self.name, True, BLACK)
        screen.blit(name_surf, (self.x + 5, self.y - 45))
        
    def draw_cutting_board(self, screen: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(screen, TABLE_WOOD, self.get_rect())
        pygame.draw.rect(screen, DARK_BROWN, self.get_rect(), 3)
        
        pygame.draw.line(screen, (140, 100, 60), 
                        (self.x + 10, self.y + 10), 
                        (self.x + self.width - 10, self.y + self.height - 10), 2)
        pygame.draw.line(screen, (140, 100, 60), 
                        (self.x + self.width - 10, self.y + 10), 
                        (self.x + 10, self.y + self.height - 10), 2)
        
        knife_x = self.x + self.width - 20
        pygame.draw.rect(screen, (200, 200, 200), (knife_x, self.y + 10, 8, self.height - 20))
        pygame.draw.rect(screen, (120, 80, 40), (knife_x - 2, self.y + 5, 12, 15))
        
        name_surf = font.render(self.name, True, BLACK)
        screen.blit(name_surf, (self.x + 5, self.y - 20))
        
    def draw_serving_table(self, screen: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(screen, (150, 200, 150), self.get_rect())
        pygame.draw.rect(screen, DARK_GREEN, self.get_rect(), 3)
        
        pygame.draw.line(screen, (100, 150, 100), 
                        (self.x + 10, self.y + self.height//2),
                        (self.x + self.width - 10, self.y + self.height//2), 2)
        
        bell_x = self.x + self.width//2
        bell_y = self.y + 15
        pygame.draw.circle(screen, GOLD, (bell_x, bell_y), 10)
        pygame.draw.circle(screen, (180, 150, 0), (bell_x, bell_y), 10, 2)
        
        name_surf = font.render(self.name, True, BLACK)
        screen.blit(name_surf, (self.x + 5, self.y - 20))
        
    def draw_trash(self, screen: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(screen, (100, 100, 100), self.get_rect())
        pygame.draw.rect(screen, (60, 60, 60), self.get_rect(), 3)
        
        pygame.draw.ellipse(screen, (80, 80, 80), 
                           (self.x + 10, self.y + 10, self.width - 20, 15))
        pygame.draw.ellipse(screen, (50, 50, 50), 
                           (self.x + 10, self.y + 10, self.width - 20, 15), 2)
        
        for i in range(3):
            y_pos = self.y + 30 + i * 12
            pygame.draw.arc(screen, (70, 70, 70), 
                          (self.x + 15, y_pos, self.width - 30, 10), 0, math.pi, 2)
        
        name_surf = font.render(self.name, True, BLACK)
        screen.blit(name_surf, (self.x + 5, self.y - 20))
        
    def draw_table(self, screen: pygame.Surface, font: pygame.font.Font):
        pygame.draw.ellipse(screen, TABLE_WOOD, 
                           (self.x, self.y, self.width, self.height))
        pygame.draw.ellipse(screen, DARK_BROWN, 
                           (self.x, self.y, self.width, self.height), 3)
        
        center_x = self.x + self.width//2
        center_y = self.y + self.height//2
        pygame.draw.ellipse(screen, (180, 140, 100), 
                           (center_x - 15, center_y - 10, 30, 20))

class Customer:
    def __init__(self, customer_type: CustomerType, dish_type: DishType):
        self.type = customer_type
        self.order = DISH_RECIPES[dish_type]
        self.patience = self.get_base_patience()
        self.max_patience = self.patience
        self.mood = 1.0
        self.x = random.randint(150, SCREEN_WIDTH - 150)
        self.y = random.randint(450, SCREEN_HEIGHT - 150)
        self.wait_time = 0
        self.has_eaten = False
        self.bounce_offset = 0
        self.bounce_timer = 0
        
    def get_base_patience(self) -> int:
        if self.type == CustomerType.NORMAL:
            return 600
        elif self.type == CustomerType.CRITIC:
            return 900
        else:
            return 450
            
    def update(self):
        if not self.has_eaten:
            self.wait_time += 1
            self.patience -= 1
            self.mood = max(0, self.patience / self.max_patience)
            
        self.bounce_timer += 1
        if self.bounce_timer >= 30:
            self.bounce_timer = 0
        self.bounce_offset = abs(math.sin(self.bounce_timer / 30 * math.pi)) * 3
            
    def get_mood_color(self) -> Tuple[int, int, int]:
        if self.mood > 0.7:
            return GREEN
        elif self.mood > 0.4:
            return YELLOW
        elif self.mood > 0.2:
            return ORANGE
        else:
            return RED
            
    def serve(self, dish: Dish) -> Tuple[int, int]:
        self.has_eaten = True
        quality_mult = dish.quality * self.mood
        
        if self.type == CustomerType.CRITIC:
            gold = int(dish.price * quality_mult * 1.5)
            rep = int(dish.reputation * quality_mult * 2)
        elif self.type == CustomerType.VIP:
            gold = int(dish.price * quality_mult * 2)
            rep = int(dish.reputation * quality_mult * 1.5)
        else:
            gold = int(dish.price * quality_mult)
            rep = int(dish.reputation * quality_mult)
            
        return gold, rep
        
    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        x, y = int(self.x), int(self.y - self.bounce_offset)
        
        shadow = pygame.Surface((50, 20), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 50), (0, 0, 50, 20))
        screen.blit(shadow, (x - 25, y + 35))
        
        if self.type == CustomerType.NORMAL:
            body_color = (100, 150, 200)
        elif self.type == CustomerType.CRITIC:
            body_color = (200, 180, 100)
        else:
            body_color = (180, 100, 200)
            
        pygame.draw.ellipse(screen, body_color, (x - 20, y, 40, 45))
        
        head_color = SKIN
        pygame.draw.circle(screen, head_color, (x, y - 10), 15)
        
        pygame.draw.circle(screen, BLACK, (x - 5, y - 12), 2)
        pygame.draw.circle(screen, BLACK, (x + 5, y - 12), 2)
        
        mood_color = self.get_mood_color()
        if self.mood > 0.7:
            pygame.draw.arc(screen, mood_color, (x - 8, y - 8, 16, 10), 0, math.pi, 2)
        elif self.mood > 0.4:
            pygame.draw.line(screen, mood_color, (x - 6, y - 4), (x + 6, y - 4), 2)
        else:
            pygame.draw.arc(screen, mood_color, (x - 8, y - 2, 16, 10), math.pi, 0, 2)
        
        bubble_width = 100
        bubble_height = 50
        bubble_x = x - bubble_width//2
        bubble_y = y - 80
        
        pygame.draw.ellipse(screen, WHITE, 
                           (bubble_x, bubble_y, bubble_width, bubble_height))
        pygame.draw.ellipse(screen, GRAY, 
                           (bubble_x, bubble_y, bubble_width, bubble_height), 2)
        
        pygame.draw.polygon(screen, WHITE, 
                           [(x - 5, bubble_y + bubble_height - 5), 
                            (x + 5, bubble_y + bubble_height - 5),
                            (x, bubble_y + bubble_height + 5)])
        
        order_text = font.render(self.order.name, True, BLACK)
        text_rect = order_text.get_rect(center=(x, bubble_y + 20))
        screen.blit(order_text, text_rect)
        
        time_left = self.patience // 60
        time_color = GREEN if time_left > 5 else (YELLOW if time_left > 2 else RED)
        time_text = font.render(f"{time_left}s", True, time_color)
        screen.blit(time_text, (x - 15, bubble_y + 32))

class CookingMinigame:
    def __init__(self, game_type: str, dish: Dish):
        self.game_type = game_type
        self.dish = dish
        self.is_active = True
        self.success = False
        self.quality = 0.5
        
        if game_type == "cutting":
            self.progress = 0
            self.target_zones = [(20, 30), (50, 60), (80, 90)]
            self.current_zone = 0
            self.bar_pos = 0
            self.bar_direction = 1
            self.bar_speed = 2.5
            self.score = 0
        elif game_type == "cooking":
            self.heat = 50
            self.target_heat = 70
            self.heat_range = 15
            self.stability = 0
            self.heat_change = 0
            
    def update(self, keys):
        if self.game_type == "cutting":
            self.bar_pos += self.bar_speed * self.bar_direction
            if self.bar_pos >= 100 or self.bar_pos <= 0:
                self.bar_direction *= -1
                
            if keys.get(pygame.K_SPACE, False) and not getattr(self, 'space_pressed', False):
                self.space_pressed = True
                hit = False
                for start, end in self.target_zones:
                    if start <= self.bar_pos <= end:
                        self.current_zone += 1
                        self.score += 1
                        hit = True
                        if self.current_zone >= len(self.target_zones):
                            self.success = True
                            self.quality = 0.7 + (self.score / len(self.target_zones)) * 0.3
                            self.is_active = False
                        break
                if not hit:
                    self.bar_speed = min(4, self.bar_speed + 0.5)
            elif not keys.get(pygame.K_SPACE, False):
                self.space_pressed = False
                    
        elif self.game_type == "cooking":
            self.heat_change = 0
            if keys.get(pygame.K_UP, False) or keys.get(pygame.K_w, False):
                self.heat_change = 1
            if keys.get(pygame.K_DOWN, False) or keys.get(pygame.K_s, False):
                self.heat_change = -1
            self.heat += self.heat_change * 0.8
            self.heat = max(0, min(100, self.heat))
            
            if abs(self.heat - self.target_heat) <= self.heat_range:
                self.stability += 1
                if self.stability >= 180:
                    self.success = True
                    self.quality = 1.0 - (abs(self.heat - self.target_heat) / 100) * 0.5
                    self.is_active = False
            else:
                self.stability = max(0, self.stability - 2)
                
    def draw(self, screen: pygame.Surface, font_large: pygame.font.Font, 
             font_medium: pygame.font.Font, font_small: pygame.font.Font):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(200)
        screen.blit(overlay, (0, 0))
        
        panel = pygame.Rect(SCREEN_WIDTH//2 - 350, SCREEN_HEIGHT//2 - 200, 700, 400)
        pygame.draw.rect(screen, (50, 50, 70), panel)
        pygame.draw.rect(screen, GOLD, panel, 4)
        
        title = font_large.render(f"{self.dish.name} - {'切菜' if self.game_type == 'cutting' else '翻炒'}", 
                                 True, WHITE)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 160))
        
        if self.game_type == "cutting":
            bar_bg = pygame.Rect(SCREEN_WIDTH//2 - 300, SCREEN_HEIGHT//2 - 30, 600, 60)
            pygame.draw.rect(screen, (80, 80, 80), bar_bg)
            
            for i, (start, end) in enumerate(self.target_zones):
                zone_color = GREEN if i < self.current_zone else (100, 200, 100)
                zone_rect = pygame.Rect(SCREEN_WIDTH//2 - 300 + start * 6, 
                                       SCREEN_HEIGHT//2 - 25, (end - start) * 6, 50)
                pygame.draw.rect(screen, zone_color, zone_rect)
                pygame.draw.rect(screen, WHITE, zone_rect, 2)
                
            cursor_x = SCREEN_WIDTH//2 - 300 + self.bar_pos * 6
            pygame.draw.polygon(screen, RED, [
                (cursor_x, SCREEN_HEIGHT//2 - 40),
                (cursor_x - 10, SCREEN_HEIGHT//2 - 55),
                (cursor_x + 10, SCREEN_HEIGHT//2 - 55)
            ])
            pygame.draw.polygon(screen, RED, [
                (cursor_x, SCREEN_HEIGHT//2 + 40),
                (cursor_x - 10, SCREEN_HEIGHT//2 + 55),
                (cursor_x + 10, SCREEN_HEIGHT//2 + 55)
            ])
            
            instr = font_medium.render("按空格键在绿色区域切菜！", True, WHITE)
            screen.blit(instr, (SCREEN_WIDTH//2 - instr.get_width()//2, SCREEN_HEIGHT//2 + 80))
            
            progress_text = font_small.render(f"进度: {self.current_zone}/{len(self.target_zones)}", True, WHITE)
            screen.blit(progress_text, (SCREEN_WIDTH//2 - 50, SCREEN_HEIGHT//2 + 120))
            
        elif self.game_type == "cooking":
            heat_bg = pygame.Rect(SCREEN_WIDTH//2 - 60, SCREEN_HEIGHT//2 - 150, 120, 300)
            pygame.draw.rect(screen, (80, 80, 80), heat_bg)
            
            fill_height = int(280 * self.heat / 100)
            fill_rect = pygame.Rect(SCREEN_WIDTH//2 - 50, 
                                   SCREEN_HEIGHT//2 + 130 - fill_height, 100, fill_height)
            
            if self.heat > 80:
                heat_color = RED
            elif self.heat > 50:
                heat_color = ORANGE
            else:
                heat_color = BLUE
            pygame.draw.rect(screen, heat_color, fill_rect)
            
            target_y = SCREEN_HEIGHT//2 + 130 - int(280 * self.target_heat / 100)
            pygame.draw.line(screen, GREEN, (SCREEN_WIDTH//2 - 70, target_y), 
                           (SCREEN_WIDTH//2 + 70, target_y), 4)
            pygame.draw.polygon(screen, GREEN, [
                (SCREEN_WIDTH//2 - 75, target_y),
                (SCREEN_WIDTH//2 - 85, target_y - 8),
                (SCREEN_WIDTH//2 - 85, target_y + 8)
            ])
            pygame.draw.polygon(screen, GREEN, [
                (SCREEN_WIDTH//2 + 75, target_y),
                (SCREEN_WIDTH//2 + 85, target_y - 8),
                (SCREEN_WIDTH//2 + 85, target_y + 8)
            ])
            
            zone_height = int(280 * self.heat_range / 100)
            zone_rect = pygame.Rect(SCREEN_WIDTH//2 - 55, target_y - zone_height//2, 
                                   110, zone_height)
            zone_surf = pygame.Surface((zone_rect.width, zone_rect.height), pygame.SRCALPHA)
            zone_surf.fill((*GREEN, 100))
            screen.blit(zone_surf, (zone_rect.x, zone_rect.y))
            
            heat_text = font_large.render(f"{int(self.heat)}°", True, WHITE)
            screen.blit(heat_text, (SCREEN_WIDTH//2 + 80, SCREEN_HEIGHT//2 - 20))
            
            instr = font_medium.render("使用 ↑↓ 或 WS 键控制火候", True, WHITE)
            screen.blit(instr, (SCREEN_WIDTH//2 - instr.get_width()//2, SCREEN_HEIGHT//2 + 180))
            
            stability_width = 200
            pygame.draw.rect(screen, (80, 80, 80), 
                           (SCREEN_WIDTH//2 - stability_width//2, SCREEN_HEIGHT//2 + 220, 
                            stability_width, 20))
            stability_fill = min(stability_width, int(stability_width * self.stability / 180))
            pygame.draw.rect(screen, GREEN, 
                           (SCREEN_WIDTH//2 - stability_width//2, SCREEN_HEIGHT//2 + 220, 
                            stability_fill, 20))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("主厨餐厅 - Restaurant Chef")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = GameState.MAIN_MENU
        self.particles = ParticleSystem()
        
        self.chef = Chef(SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
        self.equipment: List[Equipment] = []
        self.setup_kitchen()
        
        self.gold = 500
        self.reputation = 0
        self.day = 1
        self.day_time = 0
        self.max_day_time = 3600
        
        self.inventory: Dict[IngredientType, int] = {
            IngredientType.VEGETABLE: 10,
            IngredientType.MEAT: 5,
            IngredientType.FLOUR: 8,
            IngredientType.RICE: 8,
            IngredientType.EGG: 10,
            IngredientType.FISH: 5
        }
        
        self.unlocked_recipes = [DishType.SALAD, DishType.OMELET]
        self.stove_count = 1
        self.fridge_capacity = 20
        
        self.customers: List[Customer] = []
        self.customer_spawn_timer = 0
        
        self.current_minigame: Optional[CookingMinigame] = None
        self.day_income = 0
        
        self.font_large = pygame.font.SysFont("simhei", 72)
        self.font_medium = pygame.font.SysFont("simhei", 36)
        self.font_small = pygame.font.SysFont("simhei", 24)
        self.font_tiny = pygame.font.SysFont("simhei", 18)
        
        self.menu_buttons = [
            Button(SCREEN_WIDTH//2 - 150, 320, 300, 60, "开始游戏"),
            Button(SCREEN_WIDTH//2 - 150, 400, 300, 60, "继续存档"),
            Button(SCREEN_WIDTH//2 - 150, 480, 300, 60, "游戏说明"),
        ]
        
    def setup_kitchen(self):
        self.equipment.append(Equipment(80, 150, 90, 100, EquipmentType.FRIDGE, "冰箱"))
        self.equipment.append(Equipment(200, 150, 90, 90, EquipmentType.STOVE, "炉灶1"))
        self.equipment.append(Equipment(320, 150, 90, 70, EquipmentType.CUTTING_BOARD, "切菜板"))
        self.equipment.append(Equipment(SCREEN_WIDTH - 220, 150, 120, 90, 
                                       EquipmentType.SERVING_TABLE, "上菜区"))
        self.equipment.append(Equipment(SCREEN_WIDTH - 120, 280, 70, 70, 
                                       EquipmentType.TRASH, "垃圾桶"))
        
        self.equipment.append(Equipment(150, 450, 80, 60, EquipmentType.TABLE, "餐桌1"))
        self.equipment.append(Equipment(350, 480, 80, 60, EquipmentType.TABLE, "餐桌2"))
        self.equipment.append(Equipment(550, 450, 80, 60, EquipmentType.TABLE, "餐桌3"))
        self.equipment.append(Equipment(750, 480, 80, 60, EquipmentType.TABLE, "餐桌4"))
        self.equipment.append(Equipment(950, 450, 80, 60, EquipmentType.TABLE, "餐桌5"))
        
    def spawn_customer(self):
        if len(self.customers) < 6:
            rand = random.random()
            if rand < 0.08:
                customer_type = CustomerType.CRITIC
            elif rand < 0.2:
                customer_type = CustomerType.VIP
            else:
                customer_type = CustomerType.NORMAL
                
            available_dishes = [d for d in self.unlocked_recipes 
                              if all(self.inventory.get(ing, 0) > 0 
                                    for ing in DISH_RECIPES[d].ingredients)]
            if available_dishes:
                dish = random.choice(available_dishes)
                self.customers.append(Customer(customer_type, dish))
                
    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.PLAYING:
                    if event.key == pygame.K_SPACE:
                        self.chef.activate_skill()
                    elif event.key == pygame.K_e:
                        self.handle_interaction()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                        
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_q:
                        self.state = GameState.MAIN_MENU
                        
                elif self.state == GameState.COOKING_MINIGAME:
                    if event.key == pygame.K_ESCAPE:
                        self.current_minigame = None
                        self.state = GameState.PLAYING
                        
                elif self.state == GameState.DAY_END:
                    if event.key == pygame.K_RETURN:
                        self.state = GameState.UPGRADE_SHOP
                    elif event.key == pygame.K_SPACE:
                        self.next_day()
                        
                elif self.state == GameState.UPGRADE_SHOP:
                    if event.key == pygame.K_ESCAPE:
                        self.next_day()
                    elif event.key == pygame.K_1:
                        self.buy_upgrade("stove")
                    elif event.key == pygame.K_2:
                        self.buy_upgrade("fridge")
                    elif event.key == pygame.K_3:
                        self.buy_upgrade("recipe")
                    elif event.key == pygame.K_4:
                        self.buy_ingredients()
                        
                elif self.state == GameState.VICTORY:
                    if event.key == pygame.K_RETURN:
                        self.__init__()
                        
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == GameState.MAIN_MENU:
                    for i, button in enumerate(self.menu_buttons):
                        if button.is_clicked(event):
                            if i == 0:
                                self.state = GameState.PLAYING
                            elif i == 1:
                                self.load_game()
                                self.state = GameState.PLAYING
                            elif i == 2:
                                pass
                elif self.state == GameState.PLAYING:
                    self.handle_mouse_click(event.pos)
                    
        if self.state == GameState.MAIN_MENU:
            for button in self.menu_buttons:
                button.update(mouse_pos)
                
    def handle_mouse_click(self, pos: Tuple[int, int]):
        for eq in self.equipment:
            if eq.get_rect().collidepoint(pos):
                if eq.can_interact(self.chef):
                    self.interact_with_equipment(eq)
                break
                
    def handle_interaction(self):
        for eq in self.equipment:
            if eq.can_interact(self.chef):
                self.interact_with_equipment(eq)
                break
                
    def interact_with_equipment(self, eq: Equipment):
        if eq.type == EquipmentType.FRIDGE:
            self.open_fridge()
        elif eq.type == EquipmentType.STOVE:
            self.use_stove(eq)
        elif eq.type == EquipmentType.CUTTING_BOARD:
            self.use_cutting_board()
        elif eq.type == EquipmentType.SERVING_TABLE:
            self.serve_dish()
        elif eq.type == EquipmentType.TRASH:
            self.trash_item()
            
    def open_fridge(self):
        if not self.chef.holding_item and not self.chef.holding_dish:
            for ing_type in self.inventory:
                if self.inventory[ing_type] > 0:
                    self.chef.holding_item = Ingredient(ing_type, ing_type.value)
                    self.inventory[ing_type] -= 1
                    break
                    
    def use_stove(self, stove: Equipment):
        if self.chef.holding_dish and not stove.is_cooking:
            dish = self.chef.holding_dish
            self.chef.holding_dish = None
            stove.start_cooking(dish)
        elif stove.cooking_dish and not self.chef.holding_dish:
            dish = stove.stop_cooking()
            if dish:
                self.chef.holding_dish = dish
                
    def use_cutting_board(self):
        if self.chef.holding_item and not self.chef.holding_dish:
            item = self.chef.holding_item
            if item.type in [IngredientType.VEGETABLE, IngredientType.MEAT, IngredientType.FISH]:
                for dish_type, recipe in DISH_RECIPES.items():
                    if item.type in recipe.ingredients and dish_type in self.unlocked_recipes:
                        self.current_minigame = CookingMinigame("cutting", recipe)
                        self.state = GameState.COOKING_MINIGAME
                        break
                        
    def serve_dish(self):
        if self.chef.holding_dish:
            for customer in self.customers:
                if not customer.has_eaten and customer.order.type == self.chef.holding_dish.type:
                    gold, rep = customer.serve(self.chef.holding_dish)
                    self.gold += gold
                    self.day_income += gold
                    self.reputation += rep
                    self.particles.add_sparkle_effect(customer.x, customer.y)
                    self.particles.add_coin_effect(customer.x, customer.y - 50)
                    self.customers.remove(customer)
                    self.chef.holding_dish = None
                    self.check_victory()
                    break
                    
    def trash_item(self):
        self.chef.holding_item = None
        self.chef.holding_dish = None
        
    def buy_upgrade(self, upgrade_type: str):
        if upgrade_type == "stove" and self.stove_count < 3:
            cost = 2000 * self.stove_count
            if self.gold >= cost:
                self.gold -= cost
                self.stove_count += 1
                stove_name = f"炉灶{self.stove_count}"
                x_pos = 200 + (self.stove_count - 1) * 120
                self.equipment.append(Equipment(x_pos, 260, 90, 90, 
                                               EquipmentType.STOVE, stove_name))
                
        elif upgrade_type == "fridge":
            cost = 1000
            if self.gold >= cost:
                self.gold -= cost
                self.fridge_capacity += 10
                
        elif upgrade_type == "recipe":
            locked = [r for r in DishType if r not in self.unlocked_recipes]
            if locked:
                cost = 1500
                if self.gold >= cost:
                    self.gold -= cost
                    self.unlocked_recipes.append(locked[0])
                    
    def buy_ingredients(self):
        pack_cost = 200
        if self.gold >= pack_cost:
            total_items = sum(self.inventory.values())
            if total_items < self.fridge_capacity:
                self.gold -= pack_cost
                for ing_type in self.inventory:
                    space = self.fridge_capacity - total_items
                    add = min(5, space // len(self.inventory) + 1)
                    self.inventory[ing_type] = min(self.fridge_capacity, 
                                                   self.inventory[ing_type] + add)
                    
    def next_day(self):
        self.day += 1
        self.day_time = 0
        self.day_income = 0
        self.customers.clear()
        self.state = GameState.PLAYING
        
    def check_victory(self):
        if self.gold >= 50000 and len(self.unlocked_recipes) >= 5 and self.reputation >= 100:
            self.state = GameState.VICTORY
            
    def save_game(self):
        save_data = {
            "gold": self.gold,
            "reputation": self.reputation,
            "day": self.day,
            "inventory": {k.value: v for k, v in self.inventory.items()},
            "unlocked_recipes": [r.value for r in self.unlocked_recipes],
            "stove_count": self.stove_count,
            "fridge_capacity": self.fridge_capacity
        }
        with open("save.json", "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False)
            
    def load_game(self):
        try:
            with open("save.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                self.gold = data.get("gold", 500)
                self.reputation = data.get("reputation", 0)
                self.day = data.get("day", 1)
                self.inventory = {IngredientType(k): v 
                                for k, v in data.get("inventory", {}).items()}
                self.unlocked_recipes = [DishType(r) 
                                        for r in data.get("unlocked_recipes", [])]
                self.stove_count = data.get("stove_count", 1)
                self.fridge_capacity = data.get("fridge_capacity", 20)
                
                self.equipment = [e for e in self.equipment 
                                if e.type != EquipmentType.STOVE]
                for i in range(2, self.stove_count + 1):
                    x_pos = 200 + (i - 1) * 120
                    self.equipment.append(Equipment(x_pos, 260, 90, 90, 
                                                   EquipmentType.STOVE, f"炉灶{i}"))
        except FileNotFoundError:
            pass
            
    def update(self):
        keys_pressed = pygame.key.get_pressed()
        keys_dict = {}
        for i in range(len(keys_pressed)):
            if keys_pressed[i]:
                keys_dict[i] = True
        
        if self.state == GameState.PLAYING:
            self.chef.update(keys_dict)
            self.particles.update()
            
            for eq in self.equipment:
                eq.update()
                
            self.day_time += 1
            if self.day_time >= self.max_day_time:
                self.state = GameState.DAY_END
                self.save_game()
                
            self.customer_spawn_timer += 1
            if self.customer_spawn_timer >= 360:
                self.spawn_customer()
                self.customer_spawn_timer = 0
                
            for customer in self.customers[:]:
                customer.update()
                if customer.patience <= 0:
                    self.customers.remove(customer)
                    
        elif self.state == GameState.COOKING_MINIGAME and self.current_minigame:
            self.current_minigame.update(keys_dict)
            if not self.current_minigame.is_active:
                if self.current_minigame.success:
                    if self.chef.holding_item:
                        for dish_type, recipe in DISH_RECIPES.items():
                            if self.chef.holding_item.type in recipe.ingredients:
                                new_dish = Dish(dish_type, recipe.name, 
                                              recipe.ingredients[:],
                                              recipe.cook_time, recipe.price, 
                                              recipe.reputation)
                                new_dish.quality = self.current_minigame.quality
                                self.chef.holding_dish = new_dish
                                self.chef.holding_item = None
                                break
                self.current_minigame = None
                self.state = GameState.PLAYING
                
    def draw(self):
        self.screen.fill(FLOOR_TILE_1)
        
        for x in range(0, SCREEN_WIDTH, 80):
            for y in range(100, SCREEN_HEIGHT - 80, 80):
                color = FLOOR_TILE_1 if ((x // 80) + (y // 80)) % 2 == 0 else FLOOR_TILE_2
                pygame.draw.rect(self.screen, color, (x, y, 80, 80))
        
        if self.state == GameState.MAIN_MENU:
            self.draw_main_menu()
        elif self.state == GameState.PLAYING:
            self.draw_game()
        elif self.state == GameState.PAUSED:
            self.draw_game()
            self.draw_pause_menu()
        elif self.state == GameState.COOKING_MINIGAME:
            self.draw_game()
            if self.current_minigame:
                self.current_minigame.draw(self.screen, self.font_large, 
                                          self.font_medium, self.font_small)
        elif self.state == GameState.DAY_END:
            self.draw_day_end()
        elif self.state == GameState.UPGRADE_SHOP:
            self.draw_upgrade_shop()
        elif self.state == GameState.VICTORY:
            self.draw_victory()
            
        pygame.display.flip()
        
    def draw_main_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((30, 30, 50))
        self.screen.blit(overlay, (0, 0))
        
        title = self.font_large.render("主厨餐厅", True, GOLD)
        shadow = self.font_large.render("主厨餐厅", True, (100, 80, 0))
        self.screen.blit(shadow, (SCREEN_WIDTH//2 - title.get_width()//2 + 3, 153))
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        subtitle = self.font_medium.render("Restaurant Chef", True, WHITE)
        self.screen.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 230))
        
        for button in self.menu_buttons:
            button.draw(self.screen, self.font_medium)
            
        hint = self.font_small.render("鼠标点击按钮选择", True, LIGHT_GRAY)
        self.screen.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, 580))
        
    def draw_game(self):
        wall_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 100)
        pygame.draw.rect(self.screen, (240, 230, 200), wall_rect)
        pygame.draw.line(self.screen, (200, 180, 150), (0, 100), (SCREEN_WIDTH, 100), 3)
        
        for i in range(5):
            x = 100 + i * 250
            pygame.draw.rect(self.screen, (180, 160, 140), (x, 20, 60, 60))
            pygame.draw.rect(self.screen, (220, 240, 255), (x + 10, 30, 40, 40))
        
        for eq in self.equipment:
            eq.draw(self.screen, self.particles, self.font_tiny)
            
        for customer in self.customers:
            customer.draw(self.screen, self.font_tiny)
            
        self.chef.draw(self.screen)
        self.particles.draw(self.screen)
        
        self.draw_ui()
        
    def draw_ui(self):
        ui_bg = pygame.Rect(0, 0, SCREEN_WIDTH, 90)
        pygame.draw.rect(self.screen, (40, 40, 60), ui_bg)
        pygame.draw.line(self.screen, GOLD, (0, 90), (SCREEN_WIDTH, 90), 3)
        
        coin_icon = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(coin_icon, GOLD, (15, 15), 12)
        pygame.draw.circle(coin_icon, (180, 150, 0), (15, 15), 12, 2)
        self.screen.blit(coin_icon, (20, 15))
        gold_text = self.font_medium.render(f"{self.gold}", True, GOLD)
        self.screen.blit(gold_text, (55, 18))
        
        star_icon = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.polygon(star_icon, GOLD, [
            (15, 3), (18, 11), (27, 11), (20, 17), (23, 26),
            (15, 21), (7, 26), (10, 17), (3, 11), (12, 11)
        ])
        self.screen.blit(star_icon, (20, 55))
        rep_text = self.font_medium.render(f"{self.reputation}", True, WHITE)
        self.screen.blit(rep_text, (55, 55))
        
        stars = min(3, self.reputation // 50)
        star_str = "★" * stars + "☆" * (3 - stars)
        star_text = self.font_small.render(f"米其林: {star_str}", True, GOLD)
        self.screen.blit(star_text, (200, 20))
        
        day_text = self.font_small.render(f"第 {self.day} 天", True, WHITE)
        self.screen.blit(day_text, (200, 50))
        
        stamina_x, stamina_y = 400, 20
        pygame.draw.rect(self.screen, (60, 60, 60), (stamina_x, stamina_y, 160, 25))
        stamina_fill = int(160 * self.chef.stamina / self.chef.max_stamina)
        if self.chef.stamina > 60:
            stamina_color = GREEN
        elif self.chef.stamina > 30:
            stamina_color = YELLOW
        else:
            stamina_color = RED
        pygame.draw.rect(self.screen, stamina_color, (stamina_x, stamina_y, stamina_fill, 25))
        pygame.draw.rect(self.screen, WHITE, (stamina_x, stamina_y, 160, 25), 2)
        stamina_text = self.font_small.render("体力", True, WHITE)
        self.screen.blit(stamina_text, (stamina_x + 60, stamina_y + 28))
        
        if self.chef.is_skill_active:
            skill_text = self.font_medium.render("⚡ 特技激活! ⚡", True, GOLD)
            self.screen.blit(skill_text, (400, 55))
        elif self.chef.skill_cooldown > 0:
            cooldown_pct = int(100 * (1 - self.chef.skill_cooldown / 300))
            cooldown_text = self.font_small.render(f"特技冷却: {cooldown_pct}%", True, GRAY)
            self.screen.blit(cooldown_text, (400, 55))
            
        hold_x = 600
        hold_bg = pygame.Rect(hold_x, 15, 150, 60)
        pygame.draw.rect(self.screen, (60, 60, 80), hold_bg)
        pygame.draw.rect(self.screen, WHITE, hold_bg, 2)
        
        hold_title = self.font_tiny.render("手持物品", True, LIGHT_GRAY)
        self.screen.blit(hold_title, (hold_x + 45, 20))
        
        if self.chef.holding_item:
            color = INGREDIENT_COLORS.get(self.chef.holding_item.type, GREEN)
            pygame.draw.circle(self.screen, color, (hold_x + 30, 50), 12)
            pygame.draw.circle(self.screen, WHITE, (hold_x + 30, 50), 12, 2)
            item_text = self.font_small.render(self.chef.holding_item.name, True, WHITE)
            self.screen.blit(item_text, (hold_x + 50, 42))
        elif self.chef.holding_dish:
            pygame.draw.ellipse(self.screen, WHITE, (hold_x + 15, 40, 30, 20))
            pygame.draw.ellipse(self.screen, ORANGE, (hold_x + 18, 38, 24, 14))
            dish_text = self.font_small.render(self.chef.holding_dish.name, True, WHITE)
            self.screen.blit(dish_text, (hold_x + 50, 42))
        else:
            empty_text = self.font_small.render("空", True, GRAY)
            self.screen.blit(empty_text, (hold_x + 65, 42))
            
        order_x = SCREEN_WIDTH - 220
        order_bg = pygame.Rect(order_x, 10, 200, 75)
        pygame.draw.rect(self.screen, (50, 50, 70), order_bg)
        pygame.draw.rect(self.screen, GOLD, order_bg, 2)
        
        order_title = self.font_small.render("当前订单", True, GOLD)
        self.screen.blit(order_title, (order_x + 65, 15))
        
        for i, customer in enumerate(self.customers[:2]):
            time_left = customer.patience // 60
            time_color = GREEN if time_left > 5 else (YELLOW if time_left > 2 else RED)
            order_text = self.font_tiny.render(
                f"{customer.order.name} ({time_left}s)", True, time_color)
            self.screen.blit(order_text, (order_x + 10, 40 + i * 20))
            
        if len(self.customers) > 2:
            more_text = self.font_tiny.render(f"+{len(self.customers) - 2} 更多...", True, GRAY)
            self.screen.blit(more_text, (order_x + 10, 80))
            
        time_bar_width = 300
        time_progress = 1 - (self.day_time / self.max_day_time)
        time_x = SCREEN_WIDTH//2 - time_bar_width//2
        
        pygame.draw.rect(self.screen, (60, 60, 60), 
                        (time_x, SCREEN_HEIGHT - 35, time_bar_width, 25))
        pygame.draw.rect(self.screen, BLUE, 
                        (time_x, SCREEN_HEIGHT - 35, int(time_bar_width * time_progress), 25))
        pygame.draw.rect(self.screen, WHITE, 
                        (time_x, SCREEN_HEIGHT - 35, time_bar_width, 25), 2)
        time_text = self.font_small.render("营业时间", True, WHITE)
        self.screen.blit(time_text, (time_x + time_bar_width//2 - 30, SCREEN_HEIGHT - 60))
        
    def draw_pause_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(200)
        self.screen.blit(overlay, (0, 0))
        
        panel = pygame.Rect(SCREEN_WIDTH//2 - 250, SCREEN_HEIGHT//2 - 180, 500, 360)
        pygame.draw.rect(self.screen, (50, 50, 70), panel)
        pygame.draw.rect(self.screen, GOLD, panel, 4)
        
        title = self.font_large.render("游戏暂停", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 140))
        
        options = [
            ("按 P 键继续游戏", -40),
            ("按 Q 键返回主菜单", 20),
            ("", 80),
            ("操作说明:", 120),
            ("WASD / 方向键 - 移动", 160),
            ("E 键 / 鼠标 - 交互", 190),
            ("空格键 - 特技加速", 220)
        ]
        
        for text, offset in options:
            if text:
                surf = self.font_small.render(text, True, LIGHT_GRAY)
                self.screen.blit(surf, (SCREEN_WIDTH//2 - surf.get_width()//2, SCREEN_HEIGHT//2 + offset))
            
    def draw_day_end(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(220)
        self.screen.blit(overlay, (0, 0))
        
        panel = pygame.Rect(SCREEN_WIDTH//2 - 300, SCREEN_HEIGHT//2 - 200, 600, 400)
        pygame.draw.rect(self.screen, (50, 50, 70), panel)
        pygame.draw.rect(self.screen, GOLD, panel, 5)
        
        title = self.font_large.render(f"第 {self.day} 天结束", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 160))
        
        income_text = self.font_medium.render(f"今日收入: {self.day_income} 金币", True, GREEN)
        self.screen.blit(income_text, (SCREEN_WIDTH//2 - income_text.get_width()//2, SCREEN_HEIGHT//2 - 60))
        
        total_text = self.font_medium.render(f"总金币: {self.gold}", True, WHITE)
        self.screen.blit(total_text, (SCREEN_WIDTH//2 - total_text.get_width()//2, SCREEN_HEIGHT//2 - 10))
        
        rep_text = self.font_medium.render(f"当前声誉: {self.reputation}", True, GOLD)
        self.screen.blit(rep_text, (SCREEN_WIDTH//2 - rep_text.get_width()//2, SCREEN_HEIGHT//2 + 40))
        
        hint_text = self.font_small.render("按回车键进入升级商店  |  按空格键直接开始下一天", True, LIGHT_GRAY)
        self.screen.blit(hint_text, (SCREEN_WIDTH//2 - hint_text.get_width()//2, SCREEN_HEIGHT//2 + 130))
        
    def draw_upgrade_shop(self):
        self.screen.fill((40, 40, 50))
        
        title = self.font_large.render("升级商店", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 40))
        
        gold_text = self.font_medium.render(f"当前金币: {self.gold}", True, GOLD)
        self.screen.blit(gold_text, (SCREEN_WIDTH//2 - gold_text.get_width()//2, 120))
        
        upgrades = [
            (f"1. 新增炉灶 ({self.stove_count}/3)", "2000金币", self.stove_count < 3, 220),
            ("2. 扩大冰箱容量 (+10)", "1000金币", True, 300),
            (f"3. 解锁新菜谱 ({len(self.unlocked_recipes)}/{len(DishType)})", "1500金币", 
             len(self.unlocked_recipes) < len(DishType), 380),
            ("4. 购买食材包", "200金币", True, 460)
        ]
        
        for text, cost, available, y in upgrades:
            box_color = (60, 60, 80) if available else (40, 40, 50)
            text_color = WHITE if available else GRAY
            
            box = pygame.Rect(SCREEN_WIDTH//2 - 280, y, 560, 60)
            pygame.draw.rect(self.screen, box_color, box)
            pygame.draw.rect(self.screen, GOLD if available else GRAY, box, 2)
            
            name_surf = self.font_small.render(text, True, text_color)
            self.screen.blit(name_surf, (SCREEN_WIDTH//2 - 260, y + 18))
            
            cost_surf = self.font_small.render(cost, True, GOLD if available else GRAY)
            self.screen.blit(cost_surf, (SCREEN_WIDTH//2 + 180, y + 18))
            
        unlocked_text = self.font_small.render(
            f"已解锁菜谱: {', '.join(r.value for r in self.unlocked_recipes)}", True, LIGHT_GRAY)
        self.screen.blit(unlocked_text, (SCREEN_WIDTH//2 - unlocked_text.get_width()//2, 540))
        
        hint_text = self.font_small.render("按对应数字键购买  |  按 ESC 键开始下一天", True, LIGHT_GRAY)
        self.screen.blit(hint_text, (SCREEN_WIDTH//2 - hint_text.get_width()//2, 620))
        
    def draw_victory(self):
        self.screen.fill((20, 20, 40))
        
        for _ in range(5):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            self.particles.add_sparkle_effect(x, y)
        self.particles.update()
        self.particles.draw(self.screen)
        
        title = self.font_large.render("恭喜通关!", True, GOLD)
        shadow = self.font_large.render("恭喜通关!", True, (100, 80, 0))
        self.screen.blit(shadow, (SCREEN_WIDTH//2 - title.get_width()//2 + 4, 154))
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        subtitle = self.font_medium.render("你已成为米其林星级主厨!", True, WHITE)
        self.screen.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 250))
        
        stats = [
            f"总金币: {self.gold}",
            f"总天数: {self.day}",
            f"最终声誉: {self.reputation}",
            f"解锁菜谱: {len(self.unlocked_recipes)}/{len(DishType)}"
        ]
        
        for i, stat in enumerate(stats):
            surf = self.font_medium.render(stat, True, LIGHT_GRAY)
            self.screen.blit(surf, (SCREEN_WIDTH//2 - surf.get_width()//2, 350 + i * 50))
            
        hint = self.font_small.render("按回车键重新开始", True, GRAY)
        self.screen.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, 600))
        
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()