import pygame
import random
import math
from config import *

class CookingMinigame:
    def __init__(self, minigame_type, cooking_item, game_manager):
        self.minigame_type = minigame_type
        self.cooking_item = cooking_item
        self.game_manager = game_manager
        self.result = None
        self.finished = False
        
        self.quality = 50
        self.success_count = 0
        self.fail_count = 0
        
        if minigame_type == 'chopping':
            self.init_chopping()
        elif minigame_type == 'stirring':
            self.init_stirring()
            
    def init_chopping(self):
        self.keys_sequence = []
        self.current_index = 0
        self.key_display_time = 2000
        self.current_key = None
        self.key_timer = 0
        self.show_result = False
        self.result_timer = 0
        self.total_rounds = 5
        self.current_round = 0
        self.generate_next_key()
        
    def init_stirring(self):
        self.stir_position = 0
        self.optimal_zone_center = random.randint(110, 140)
        self.optimal_zone_width = 25
        self.heat_level = 50
        self.target_heat = 75
        self.stir_timer = 0
        self.stir_duration = 8000
        self.mouse_held = False
        self.last_mouse_pos = None
        self.stir_speed = 0
        
    def generate_next_key(self):
        if self.current_round >= self.total_rounds:
            self.finish_minigame()
            return
            
        self.current_key = random.choice(CHOPPING_KEYS)
        self.key_timer = self.key_display_time
        self.show_result = False
        self.current_round += 1
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.minigame_type == 'chopping':
                self.handle_chopping_input(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.minigame_type == 'stirring':
                self.mouse_held = True
                self.last_mouse_pos = pygame.mouse.get_pos()
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.minigame_type == 'stirring':
                self.mouse_held = False
                self.last_mouse_pos = None
                
    def handle_chopping_input(self, key):
        if self.show_result:
            return
            
        key_name = pygame.key.name(key).upper()
        if key_name == self.current_key:
            timing_bonus = (self.key_timer / self.key_display_time) * 20
            self.quality = min(100, self.quality + 10 + timing_bonus)
            self.success_count += 1
        else:
            self.quality = max(0, self.quality - 15)
            self.fail_count += 1
            
        self.show_result = True
        self.result_timer = 300
        
    def handle_stirring_input(self):
        if not self.mouse_held:
            return
            
        current_pos = pygame.mouse.get_pos()
        if self.last_mouse_pos:
            dx = current_pos[0] - self.last_mouse_pos[0]
            dy = current_pos[1] - self.last_mouse_pos[1]
            distance = math.sqrt(dx * dx + dy * dy)
            self.stir_speed = distance
            
            center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
            dist_from_center = math.sqrt((current_pos[0] - center_x) ** 2 + 
                                        (current_y - center_y) ** 2) if hasattr(current_pos, '__getitem__') else 0
            
            if STIR_OPTIMAL_MIN <= dist_from_center <= STIR_OPTIMAL_MAX:
                self.heat_level = min(100, self.heat_level + 0.5)
                self.quality = min(100, self.quality + 0.3)
            else:
                self.heat_level = max(0, self.heat_level - 0.2)
                
        self.last_mouse_pos = current_pos
        
    def update(self, dt):
        if self.finished:
            return self.result
            
        if self.minigame_type == 'chopping':
            return self.update_chopping(dt)
        elif self.minigame_type == 'stirring':
            return self.update_stirring(dt)
            
    def update_chopping(self, dt):
        if self.show_result:
            self.result_timer -= dt * 1000
            if self.result_timer <= 0:
                self.generate_next_key()
        else:
            self.key_timer -= dt * 1000
            if self.key_timer <= 0:
                self.quality = max(0, self.quality - 10)
                self.fail_count += 1
                self.show_result = True
                self.result_timer = 300
                
        return None
        
    def update_stirring(self, dt):
        self.stir_timer += dt * 1000
        self.handle_stirring_input()
        
        self.heat_level = max(0, self.heat_level - 0.1)
        
        if self.stir_timer >= self.stir_duration:
            self.finish_minigame()
            
        return None
        
    def finish_minigame(self):
        self.finished = True
        self.result = {
            'quality': int(self.quality),
            'success': self.quality >= 50
        }
        return self.result
        
    def render(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        screen.blit(overlay, (0, 0))
        
        if self.minigame_type == 'chopping':
            self.render_chopping(screen)
        elif self.minigame_type == 'stirring':
            self.render_stirring(screen)
            
    def render_chopping(self, screen):
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("切菜小游戏", True, WHITE)
        screen.blit(title, (center_x - title.get_width() // 2, 100))
        
        progress_text = f"进度: {self.current_round}/{self.total_rounds}"
        progress_font = pygame.font.Font(None, 32)
        progress = progress_font.render(progress_text, True, WHITE)
        screen.blit(progress, (center_x - progress.get_width() // 2, 150))
        
        if self.current_key and not self.show_result:
            key_surface = pygame.Surface((100, 100))
            key_surface.fill(WHITE)
            pygame.draw.rect(key_surface, BLACK, (0, 0, 100, 100), 3)
            
            key_font = pygame.font.Font(None, 72)
            key_text = key_font.render(self.current_key, True, BLACK)
            key_surface.blit(key_text, (50 - key_text.get_width() // 2, 50 - key_text.get_height() // 2))
            
            screen.blit(key_surface, (center_x - 50, center_y - 50))
            
            timer_width = int((self.key_timer / self.key_display_time) * 200)
            pygame.draw.rect(screen, GREEN, (center_x - 100, center_y + 70, timer_width, 10))
            pygame.draw.rect(screen, WHITE, (center_x - 100, center_y + 70, 200, 10), 2)
            
        if self.show_result:
            result_font = pygame.font.Font(None, 64)
            if self.success_count > self.fail_count:
                result_text = result_font.render("完美!", True, GREEN)
            else:
                result_text = result_font.render("继续加油!", True, ORANGE)
            screen.blit(result_text, (center_x - result_text.get_width() // 2, center_y - 20))
            
        quality_font = pygame.font.Font(None, 32)
        quality_text = quality_font.render(f"品质: {int(self.quality)}%", True, WHITE)
        screen.blit(quality_text, (center_x - quality_text.get_width() // 2, SCREEN_HEIGHT - 100))
        
    def render_stirring(self, screen):
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("翻炒小游戏", True, WHITE)
        screen.blit(title, (center_x - title.get_width() // 2, 50))
        
        pygame.draw.circle(screen, DARK_GRAY, (center_x, center_y), STIR_RING_OUTER)
        pygame.draw.circle(screen, BLACK, (center_x, center_y), STIR_RING_INNER)
        
        optimal_rect = pygame.Rect(center_x - STIR_OPTIMAL_MAX, center_y - STIR_OPTIMAL_MAX,
                                  STIR_OPTIMAL_MAX * 2, STIR_OPTIMAL_MAX * 2)
        pygame.draw.circle(screen, (100, 200, 100, 100), (center_x, center_y), 
                          (STIR_OPTIMAL_MIN + STIR_OPTIMAL_MAX) // 2, 
                          (STIR_OPTIMAL_MAX - STIR_OPTIMAL_MIN) // 2)
        
        mouse_pos = pygame.mouse.get_pos()
        dist = math.sqrt((mouse_pos[0] - center_x) ** 2 + (mouse_pos[1] - center_y) ** 2)
        
        if STIR_OPTIMAL_MIN <= dist <= STIR_OPTIMAL_MAX:
            pygame.draw.circle(screen, GREEN, mouse_pos, 15)
        else:
            pygame.draw.circle(screen, RED, mouse_pos, 15)
            
        progress_ratio = self.stir_timer / self.stir_duration
        progress_width = int(300 * progress_ratio)
        pygame.draw.rect(screen, WHITE, (center_x - 150, SCREEN_HEIGHT - 80, 300, 20), 2)
        pygame.draw.rect(screen, GREEN, (center_x - 150, SCREEN_HEIGHT - 80, progress_width, 20))
        
        heat_text = f"火候: {int(self.heat_level)}%"
        heat_font = pygame.font.Font(None, 32)
        heat_render = heat_font.render(heat_text, True, WHITE)
        screen.blit(heat_render, (center_x - heat_render.get_width() // 2, SCREEN_HEIGHT - 120))
        
        quality_text = f"品质: {int(self.quality)}%"
        quality_render = heat_font.render(quality_text, True, WHITE)
        screen.blit(quality_render, (center_x - quality_render.get_width() // 2, SCREEN_HEIGHT - 150))
        
        hint_font = pygame.font.Font(None, 24)
        hint_text = hint_font.render("按住鼠标在绿色区域内画圈翻炒", True, LIGHT_GRAY)
        screen.blit(hint_text, (center_x - hint_text.get_width() // 2, SCREEN_HEIGHT - 40))
