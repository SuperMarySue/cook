import pygame
import random
from config import *
from utils.font_utils import get_font

class Order:
    def __init__(self, customer, recipe_name, recipe_data):
        self.customer = customer
        self.recipe_name = recipe_name
        self.recipe = recipe_data
        self.ingredients = recipe_data['ingredients']
        self.time_limit = 60000
        self.time_remaining = self.time_limit
        self.active = True
        self.completed = False
        self.quality = 0
        
    def update(self, dt):
        if self.active and not self.completed:
            self.time_remaining -= dt * 1000
            if self.time_remaining <= 0:
                self.active = False
                
    def complete(self, quality):
        self.completed = True
        self.active = False
        self.quality = quality
        
    def get_time_bonus(self):
        if self.time_remaining > 0:
            return int((self.time_remaining / self.time_limit) * ORDER_BASE_REWARD * ORDER_TIME_BONUS_MULTIPLIER)
        return 0


class OrderSystem:
    def __init__(self, resource_system):
        self.orders = []
        self.resource_system = resource_system
        self.completed_orders = 0
        self.failed_orders = 0
        self.font = get_font(24)
        self.name_font = get_font(20)
        
    def create_order(self, customer):
        available_recipes = [(name, data) for name, data in RECIPES.items() if data['unlocked']]
        
        if customer.is_critic:
            available_recipes = [(name, data) for name, data in available_recipes 
                                if data['difficulty'] >= 2]
            
        if not available_recipes:
            available_recipes = [(name, data) for name, data in RECIPES.items() if data['unlocked']]
            
        recipe_name, recipe_data = random.choice(available_recipes)
        order = Order(customer, recipe_name, recipe_data)
        customer.order = order
        self.orders.append(order)
        return order
        
    def cancel_order(self, order):
        if order in self.orders:
            self.orders.remove(order)
            self.failed_orders += 1
            
    def complete_order(self, order, quality):
        if order in self.orders:
            order.complete(quality)
            
            reward = order.recipe['base_price']
            time_bonus = order.get_time_bonus()
            quality_bonus = int(quality * ORDER_QUALITY_BONUS_MULTIPLIER)
            
            total_reward = reward + time_bonus + quality_bonus
            
            if order.customer.is_critic:
                total_reward = int(total_reward * 1.5)
                self.resource_system.add_reputation(10)
            else:
                self.resource_system.add_reputation(2)
                
            self.resource_system.add_gold(total_reward)
            self.completed_orders += 1
            self.orders.remove(order)
            
            return total_reward
        return 0
        
    def update(self, dt):
        for order in self.orders[:]:
            order.update(dt)
            if not order.active and not order.completed:
                self.failed_orders += 1
                self.orders.remove(order)
                
    def get_active_orders(self):
        return [order for order in self.orders if order.active]
        
    def reset(self):
        self.orders.clear()
        self.completed_orders = 0
        self.failed_orders = 0
        
    def render_orders(self, screen, x, y):
        title = self.font.render("当前订单", True, WHITE)
        screen.blit(title, (x, y))
        
        y_offset = 30
        for i, order in enumerate(self.get_active_orders()[:5]):
            order_y = y + y_offset + i * 60
            
            pygame.draw.rect(screen, (50, 50, 60), (x, order_y, 180, 55))
            pygame.draw.rect(screen, (100, 100, 120), (x, order_y, 180, 55), 2)
            
            name_text = self.name_font.render(order.recipe['name'], True, WHITE)
            screen.blit(name_text, (x + 5, order_y + 5))
            
            time_ratio = max(0, order.time_remaining / order.time_limit)
            bar_width = int(160 * time_ratio)
            bar_color = GREEN if time_ratio > 0.5 else ORANGE if time_ratio > 0.25 else RED
            pygame.draw.rect(screen, bar_color, (x + 5, order_y + 25, bar_width, 8))
            pygame.draw.rect(screen, WHITE, (x + 5, order_y + 25, 160, 8), 1)
            
            ing_x = x + 5
            for ing_type in order.ingredients[:4]:
                color = INGREDIENTS[ing_type]['color']
                pygame.draw.circle(screen, color, (ing_x + 8, order_y + 45), 6)
                pygame.draw.circle(screen, WHITE, (ing_x + 8, order_y + 45), 6, 1)
                ing_x += 16
