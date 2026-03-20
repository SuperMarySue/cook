import pygame
from config import *

class Ingredient:
    def __init__(self, ingredient_type):
        self.type = ingredient_type
        self.name = INGREDIENTS[ingredient_type]['name']
        self.color = INGREDIENTS[ingredient_type]['color']
        self.price = INGREDIENTS[ingredient_type]['price']
        self.processed = False
        
    def render(self, screen, x, y, size=20):
        pygame.draw.circle(screen, self.color, (int(x), int(y)), size // 2)
        pygame.draw.circle(screen, BLACK, (int(x), int(y)), size // 2, 1)


class Dish:
    def __init__(self, recipe_name, recipe_data):
        self.recipe_name = recipe_name
        self.recipe = recipe_data
        self.name = recipe_data['name']
        self.ingredients = recipe_data['ingredients']
        self.cooking_time = recipe_data['cooking_time']
        self.quality = 50
        self.is_cooked = False
        self.is_burned = False
        
    def cook(self, quality):
        self.quality = quality
        self.is_cooked = True
        if quality < 30:
            self.is_burned = True
            
    def render(self, screen, x, y, size=30):
        if self.is_burned:
            pygame.draw.circle(screen, (50, 50, 50), (int(x), int(y)), size)
        else:
            pygame.draw.circle(screen, CREAM, (int(x), int(y)), size)
            
        if self.is_cooked and not self.is_burned:
            if self.quality > 80:
                pygame.draw.circle(screen, YELLOW, (int(x), int(y)), size + 3, 2)
            elif self.quality > 60:
                pygame.draw.circle(screen, GREEN, (int(x), int(y)), size + 3, 2)
                
        pygame.draw.circle(screen, BROWN, (int(x), int(y)), size, 2)
        
        font = pygame.font.Font(None, 16)
        text = font.render(self.name[:2], True, BLACK)
        screen.blit(text, (int(x) - text.get_width() // 2, int(y) - text.get_height() // 2))


class CookingItem:
    def __init__(self, ingredients, recipe_name=None):
        self.ingredients = ingredients
        self.recipe_name = recipe_name
        self.cooking_time = 5000
        self.quality = 50
        self.state = 'raw'
        
        if recipe_name and recipe_name in RECIPES:
            self.cooking_time = RECIPES[recipe_name]['cooking_time']
            
    def get_matching_recipe(self):
        ingredient_counts = {}
        for ing in self.ingredients:
            ingredient_counts[ing.type] = ingredient_counts.get(ing.type, 0) + 1
            
        for recipe_name, recipe in RECIPES.items():
            if not recipe['unlocked']:
                continue
            recipe_counts = {}
            for ing in recipe['ingredients']:
                recipe_counts[ing] = recipe_counts.get(ing, 0) + 1
                
            if ingredient_counts == recipe_counts:
                return recipe_name, recipe
                
        return None, None
        
    def render(self, screen, x, y):
        pygame.draw.ellipse(screen, WOOD_BROWN, (int(x) - 20, int(y) - 10, 40, 25))
        pygame.draw.ellipse(screen, BROWN, (int(x) - 20, int(y) - 10, 40, 25), 2)
        
        for i, ing in enumerate(self.ingredients[:3]):
            offset_x = (i - 1) * 12
            ing.render(screen, x + offset_x, y - 5, 15)
