import pygame
import random
from config import *
from utils.font_utils import get_font

class Kitchen:
    def __init__(self):
        self.facilities = []
        self.obstacles = []
        self.stove_level = 1
        self.fridge_level = 1
        self.counter_level = 1
        self.font = get_font(18)
        self.setup_kitchen()
        
    def reset(self):
        self.stove_level = 1
        self.fridge_level = 1
        self.counter_level = 1
        self.setup_kitchen()
        
    def setup_kitchen(self):
        self.facilities.clear()
        self.obstacles.clear()
        
        self.fridge = Fridge(100, 150, self.fridge_level)
        self.facilities.append(self.fridge)
        self.obstacles.append(self.fridge.get_rect())
        
        self.stoves = []
        stove_positions = [(300, 150), (450, 150), (600, 150)]
        for i in range(self.stove_level):
            stove = Stove(stove_positions[i][0], stove_positions[i][1])
            self.stoves.append(stove)
            self.facilities.append(stove)
            self.obstacles.append(stove.get_rect())
            
        self.serving_counter = ServingCounter(700, 400)
        self.facilities.append(self.serving_counter)
        self.obstacles.append(self.serving_counter.get_rect())
        
        self.counter = Counter(100, 400, self.counter_level)
        self.facilities.append(self.counter)
        self.obstacles.append(self.counter.get_rect())
        
        self.trash_bin = TrashBin(700, 150)
        self.facilities.append(self.trash_bin)
        self.obstacles.append(self.trash_bin.get_rect())
        
        wall_rect = pygame.Rect(0, 0, KITCHEN_WIDTH, 20)
        self.obstacles.append(wall_rect)
        wall_rect = pygame.Rect(0, KITCHEN_HEIGHT - 20, KITCHEN_WIDTH, 20)
        self.obstacles.append(wall_rect)
        wall_rect = pygame.Rect(0, 0, 20, KITCHEN_HEIGHT)
        self.obstacles.append(wall_rect)
        wall_rect = pygame.Rect(KITCHEN_WIDTH - 20, 0, 20, KITCHEN_HEIGHT)
        self.obstacles.append(wall_rect)
        
    def upgrade_stove(self):
        if self.stove_level < STOVE_MAX_COUNT:
            self.stove_level += 1
            self.setup_kitchen()
            return True
        return False
        
    def upgrade_fridge(self):
        if self.fridge_level < 2:
            self.fridge_level += 1
            self.setup_kitchen()
            return True
        return False
        
    def get_facility_at(self, x, y):
        for facility in self.facilities:
            if facility.get_rect().collidepoint(x, y):
                return facility
        return None
        
    def render(self, screen, offset_x=0, offset_y=0):
        pygame.draw.rect(screen, (240, 235, 220), 
                        (offset_x, offset_y, KITCHEN_WIDTH, KITCHEN_HEIGHT))
        
        for i in range(0, KITCHEN_WIDTH, TILE_SIZE):
            for j in range(0, KITCHEN_HEIGHT, TILE_SIZE):
                if (i // TILE_SIZE + j // TILE_SIZE) % 2 == 0:
                    pygame.draw.rect(screen, (250, 245, 230), 
                                   (offset_x + i, offset_y + j, TILE_SIZE, TILE_SIZE))
                                   
        for facility in self.facilities:
            facility.render(screen, offset_x, offset_y)
            
    def save(self):
        return {
            'stove_level': self.stove_level,
            'fridge_level': self.fridge_level,
            'counter_level': self.counter_level
        }
        
    def load(self, data):
        self.stove_level = data.get('stove_level', 1)
        self.fridge_level = data.get('fridge_level', 1)
        self.counter_level = data.get('counter_level', 1)
        self.setup_kitchen()


class Fridge:
    def __init__(self, x, y, level=1):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 100
        self.level = level
        self.capacity = FRIDGE_INITIAL_CAPACITY if level == 1 else FRIDGE_UPGRADE_CAPACITY
        self.inventory = {}
        self.selected_ingredient = None
        self.font = get_font(18)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
                          
    def add_ingredient(self, ingredient_type, amount=1):
        if ingredient_type in INGREDIENTS:
            current = self.inventory.get(ingredient_type, 0)
            if sum(self.inventory.values()) + amount <= self.capacity:
                self.inventory[ingredient_type] = current + amount
                return True
        return False
        
    def remove_ingredient(self, ingredient_type):
        if ingredient_type in self.inventory and self.inventory[ingredient_type] > 0:
            self.inventory[ingredient_type] -= 1
            if self.inventory[ingredient_type] == 0:
                del self.inventory[ingredient_type]
            return True
        return False
        
    def get_ingredient_count(self, ingredient_type):
        return self.inventory.get(ingredient_type, 0)
        
    def render(self, screen, offset_x=0, offset_y=0):
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        pygame.draw.rect(screen, (180, 190, 200), 
                        (x - self.width // 2, y - self.height // 2, 
                         self.width, self.height))
        pygame.draw.rect(screen, (220, 230, 240), 
                        (x - self.width // 2, y - self.height // 2, 
                         self.width, self.height), 3)
                         
        pygame.draw.rect(screen, WHITE,
                        (x - self.width // 2 + 5, y - self.height // 2 + 5,
                         self.width - 10, 30))
        pygame.draw.rect(screen, WHITE,
                        (x - self.width // 2 + 5, y - self.height // 2 + 40,
                         self.width - 10, 30))
                         
        pygame.draw.rect(screen, (100, 100, 110),
                        (x - 5, y - self.height // 2 + 10, 10, 20))
        pygame.draw.rect(screen, (100, 100, 110),
                        (x - 5, y - self.height // 2 + 45, 10, 20))
                        
        text = self.font.render("冰箱", True, BLACK)
        screen.blit(text, (x - text.get_width() // 2, y + self.height // 2 + 5))


class Stove:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 70
        self.height = 50
        self.is_cooking = False
        self.cooking_item = None
        self.cooking_progress = 0
        self.cooking_time = 0
        self.quality = 0
        self.font = get_font(18)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
                          
    def start_cooking(self, item):
        if not self.is_cooking:
            self.is_cooking = True
            self.cooking_item = item
            self.cooking_progress = 0
            self.cooking_time = item.cooking_time if hasattr(item, 'cooking_time') else 5000
            self.quality = 50
            return True
        return False
        
    def update(self, dt):
        if self.is_cooking:
            self.cooking_progress += dt * 1000
            if self.cooking_progress >= self.cooking_time:
                self.quality = max(0, self.quality - 10 * dt)
                
    def finish_cooking(self):
        if self.is_cooking:
            item = self.cooking_item
            item.quality = min(100, max(0, self.quality))
            self.is_cooking = False
            self.cooking_item = None
            self.cooking_progress = 0
            return item
        return None
        
    def render(self, screen, offset_x=0, offset_y=0):
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        pygame.draw.rect(screen, (80, 80, 90),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height))
        pygame.draw.rect(screen, (40, 40, 50),
                        (x - self.width // 2 + 5, y - self.height // 2 + 5,
                         self.width - 10, self.height - 15))
                         
        burner_color = (255, 100, 50) if self.is_cooking else (60, 60, 70)
        pygame.draw.circle(screen, burner_color, (x - 15, y - 5), 12)
        pygame.draw.circle(screen, burner_color, (x + 15, y - 5), 12)
        
        if self.is_cooking:
            progress_width = int((self.cooking_progress / self.cooking_time) * (self.width - 10))
            pygame.draw.rect(screen, ORANGE,
                           (x - self.width // 2 + 5, y + self.height // 2 - 10,
                            progress_width, 5))
                            
            if self.cooking_progress >= self.cooking_time:
                pygame.draw.rect(screen, RED,
                               (x - self.width // 2 + 5, y + self.height // 2 - 10,
                                self.width - 10, 5))
                                
        text = self.font.render("炉灶", True, WHITE)
        screen.blit(text, (x - text.get_width() // 2, y + self.height // 2 - 25))


class ServingCounter:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 40
        self.items = []
        self.font = get_font(18)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
                          
    def place_item(self, item):
        self.items.append(item)
        return True
        
    def take_item(self):
        if self.items:
            return self.items.pop(0)
        return None
        
    def render(self, screen, offset_x=0, offset_y=0):
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        pygame.draw.rect(screen, (140, 100, 60),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height))
        pygame.draw.rect(screen, (100, 70, 40),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height), 3)
                         
        for i, item in enumerate(self.items[:3]):
            item.render(screen, x - 25 + i * 25, y)
            
        text = self.font.render("上菜区", True, WHITE)
        screen.blit(text, (x - text.get_width() // 2, y - self.height // 2 - 15))


class Counter:
    def __init__(self, x, y, level=1):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 40
        self.level = level
        self.item = None
        self.font = get_font(18)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
                          
    def place_item(self, item):
        if self.item is None:
            self.item = item
            return True
        return False
        
    def take_item(self):
        if self.item:
            item = self.item
            self.item = None
            return item
        return None
        
    def render(self, screen, offset_x=0, offset_y=0):
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        pygame.draw.rect(screen, (140, 100, 60),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height))
        pygame.draw.rect(screen, (100, 70, 40),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height), 2)
                         
        if self.item:
            self.item.render(screen, x, y)
            
        text = self.font.render("操作台", True, WHITE)
        screen.blit(text, (x - text.get_width() // 2, y - self.height // 2 - 15))


class TrashBin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 50
        self.font = get_font(16)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
                          
    def render(self, screen, offset_x=0, offset_y=0):
        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        
        pygame.draw.rect(screen, (60, 60, 70),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height))
        pygame.draw.rect(screen, (100, 100, 110),
                        (x - self.width // 2, y - self.height // 2,
                         self.width, self.height), 2)
                         
        text = self.font.render("垃圾桶", True, WHITE)
        screen.blit(text, (x - text.get_width() // 2, y + self.height // 2 + 5))
