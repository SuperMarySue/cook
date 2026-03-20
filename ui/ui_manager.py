import pygame
from config import *
from utils.font_utils import get_font

class UIManager:
    def __init__(self, screen, resource_system, order_system):
        self.screen = screen
        self.resource_system = resource_system
        self.order_system = order_system
        self.font_large = get_font(48)
        self.font_medium = get_font(32)
        self.font_small = get_font(24)
        
    def render_top_bar(self):
        pygame.draw.rect(self.screen, (60, 60, 70), (0, 0, SCREEN_WIDTH, 50))
        pygame.draw.rect(self.screen, (100, 100, 110), (0, 0, SCREEN_WIDTH, 50), 2)
        
        gold_text = self.font_medium.render(f"金币: {self.resource_system.gold}", True, YELLOW)
        self.screen.blit(gold_text, (20, 12))
        
        stars = self.resource_system.get_star_rating()
        star_text = "★" * stars + "☆" * (3 - stars)
        reputation_text = self.font_medium.render(f"声誉: {star_text}", True, WHITE)
        self.screen.blit(reputation_text, (200, 12))
        
        day_text = self.font_medium.render(f"第 {getattr(self, 'day_number', 1)} 天", True, WHITE)
        self.screen.blit(day_text, (SCREEN_WIDTH - 150, 12))
        
    def render_left_panel(self, chef):
        panel_x = 10
        panel_y = 60
        panel_width = 150
        panel_height = 200
        
        pygame.draw.rect(self.screen, (50, 50, 60), (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, (100, 100, 120), (panel_x, panel_y, panel_width, panel_height), 2)
        
        chef_text = self.font_small.render("主厨状态", True, WHITE)
        self.screen.blit(chef_text, (panel_x + 10, panel_y + 10))
        
        stamina_label = self.font_small.render("体力:", True, WHITE)
        self.screen.blit(stamina_label, (panel_x + 10, panel_y + 40))
        chef.render_stamina_bar(self.screen, panel_x + 10, panel_y + 60, 130, 15)
        
        if chef.skill_active:
            skill_text = self.font_small.render("特技激活中!", True, YELLOW)
            self.screen.blit(skill_text, (panel_x + 10, panel_y + 85))
        elif chef.skill_cooldown > 0:
            cooldown_text = self.font_small.render(f"冷却: {int(chef.skill_cooldown/1000)}s", True, GRAY)
            self.screen.blit(cooldown_text, (panel_x + 10, panel_y + 85))
        else:
            skill_text = self.font_small.render("空格: 特技", True, GREEN)
            self.screen.blit(skill_text, (panel_x + 10, panel_y + 85))
            
        if chef.holding_item:
            item_text = self.font_small.render("手持:", True, WHITE)
            self.screen.blit(item_text, (panel_x + 10, panel_y + 110))
            chef.holding_item.render(self.screen, panel_x + 70, panel_y + 130)
        else:
            item_text = self.font_small.render("手持: 无", True, LIGHT_GRAY)
            self.screen.blit(item_text, (panel_x + 10, panel_y + 110))
            
        controls_text = self.font_small.render("WASD:移动 E:交互", True, LIGHT_GRAY)
        self.screen.blit(controls_text, (panel_x + 5, panel_y + 160))
        
    def render_bottom_inventory(self, fridge):
        inventory_y = SCREEN_HEIGHT - 80
        pygame.draw.rect(self.screen, (50, 50, 60), (0, inventory_y, SCREEN_WIDTH, 80))
        pygame.draw.rect(self.screen, (100, 100, 120), (0, inventory_y, SCREEN_WIDTH, 80), 2)
        
        inv_text = self.font_small.render("冰箱库存:", True, WHITE)
        self.screen.blit(inv_text, (20, inventory_y + 10))
        
        x_offset = 20
        y_offset = inventory_y + 35
        for ing_type, count in fridge.inventory.items():
            if count > 0:
                color = INGREDIENTS[ing_type]['color']
                name = INGREDIENTS[ing_type]['name']
                
                pygame.draw.rect(self.screen, (70, 70, 80), (x_offset, y_offset, 80, 35))
                pygame.draw.rect(self.screen, color, (x_offset + 5, y_offset + 5, 25, 25))
                pygame.draw.rect(self.screen, WHITE, (x_offset, y_offset, 80, 35), 1)
                
                name_text = self.font_small.render(name, True, WHITE)
                self.screen.blit(name_text, (x_offset + 35, y_offset + 5))
                
                count_text = self.font_small.render(f"x{count}", True, YELLOW)
                self.screen.blit(count_text, (x_offset + 35, y_offset + 18))
                
                x_offset += 90
                
    def render_message(self, text, duration=2000):
        pass
