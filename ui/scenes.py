import pygame
from config import *

class MenuScene:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.selected_option = 0
        self.options = ['开始游戏', '继续存档', '设置']
        self.title_font = pygame.font.Font(None, 72)
        self.option_font = pygame.font.Font(None, 48)
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.select_option()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            self.check_mouse_click(mouse_pos)
            
    def check_mouse_click(self, pos):
        center_x = SCREEN_WIDTH // 2
        start_y = 300
        for i, option in enumerate(self.options):
            option_y = start_y + i * 70
            text = self.option_font.render(option, True, WHITE)
            rect = text.get_rect(center=(center_x, option_y))
            if rect.collidepoint(pos):
                self.selected_option = i
                self.select_option()
                break
                
    def select_option(self):
        if self.selected_option == 0:
            self.game_manager.new_game()
        elif self.selected_option == 1:
            if self.game_manager.save_system.has_save():
                self.game_manager.load_game()
            else:
                self.game_manager.new_game()
        elif self.selected_option == 2:
            pass
            
    def update(self, dt):
        pass
        
    def render(self, screen):
        screen.fill((30, 30, 50))
        
        for i in range(20):
            for j in range(15):
                if (i + j) % 2 == 0:
                    pygame.draw.rect(screen, (35, 35, 55), (i * 64, j * 48, 64, 48))
                    
        title = self.title_font.render("米其林之路", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title, title_rect)
        
        subtitle_font = pygame.font.Font(None, 36)
        subtitle = subtitle_font.render("餐厅经营与烹饪游戏", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        screen.blit(subtitle, subtitle_rect)
        
        center_x = SCREEN_WIDTH // 2
        start_y = 300
        
        for i, option in enumerate(self.options):
            if i == self.selected_option:
                color = YELLOW
                pygame.draw.rect(screen, (60, 60, 80), 
                               (center_x - 120, start_y + i * 70 - 25, 240, 50))
            else:
                color = WHITE
                
            text = self.option_font.render(option, True, color)
            text_rect = text.get_rect(center=(center_x, start_y + i * 70))
            screen.blit(text, text_rect)
            
        hint_font = pygame.font.Font(None, 24)
        hint = hint_font.render("使用上下键选择，回车确认", True, LIGHT_GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        screen.blit(hint, hint_rect)


class GameScene:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game_manager.start_transition(GAME_STATE_PAUSED)
            elif event.key == pygame.K_SPACE:
                self.game_manager.chef.activate_skill()
            elif event.key == pygame.K_e:
                self.handle_interaction()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.handle_mouse_click(event.pos)
                
    def handle_interaction(self):
        chef = self.game_manager.chef
        kitchen = self.game_manager.kitchen
        
        for facility in kitchen.facilities:
            if chef.can_interact_with(facility):
                self.interact_with_facility(facility)
                break
                
    def interact_with_facility(self, facility):
        chef = self.game_manager.chef
        
        if hasattr(facility, 'inventory'):
            if chef.holding_item is None:
                for ing_type, count in facility.inventory.items():
                    if count > 0:
                        from entities.items import Ingredient
                        facility.remove_ingredient(ing_type)
                        chef.pick_up(Ingredient(ing_type))
                        break
            else:
                if hasattr(chef.holding_item, 'type'):
                    facility.add_ingredient(chef.holding_item.type)
                    chef.put_down()
                    
        elif hasattr(facility, 'is_cooking'):
            if not facility.is_cooking and chef.holding_item:
                if hasattr(chef.holding_item, 'ingredients'):
                    facility.start_cooking(chef.holding_item)
                    chef.put_down()
            elif facility.is_cooking:
                if facility.cooking_progress >= facility.cooking_time:
                    item = facility.finish_cooking()
                    if item and chef.holding_item is None:
                        chef.pick_up(item)
                        
        elif hasattr(facility, 'items'):
            if chef.holding_item:
                facility.place_item(chef.put_down())
                self.check_serving(facility)
            else:
                item = facility.take_item()
                if item:
                    chef.pick_up(item)
                    
        elif hasattr(facility, 'item'):
            if chef.holding_item:
                if facility.place_item(chef.holding_item):
                    chef.put_down()
            else:
                item = facility.take_item()
                if item:
                    chef.pick_up(item)
                    
    def check_serving(self, serving_counter):
        for item in serving_counter.items[:]:
            if hasattr(item, 'recipe_name'):
                order = self.find_matching_order(item.recipe_name)
                if order:
                    serving_counter.items.remove(item)
                    reward = self.game_manager.order_system.complete_order(
                        order, item.quality
                    )
                    order.customer.serve(item.quality)
                    break
                    
    def find_matching_order(self, recipe_name):
        for order in self.game_manager.order_system.orders:
            if order.recipe_name == recipe_name and order.active:
                return order
        return None
        
    def handle_mouse_click(self, pos):
        pass
        
    def update(self, dt):
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = 1
            
        self.game_manager.chef.move(dx, dy, dt, self.game_manager.kitchen.obstacles)
        self.game_manager.chef.update(dt)
        
        for stove in self.game_manager.kitchen.stoves:
            stove.update(dt)
            if stove.is_cooking:
                self.game_manager.particle_system.emit_fire(stove.x, stove.y - 30, 2)
                if stove.cooking_progress >= stove.cooking_time * 1.5:
                    self.game_manager.particle_system.emit_smoke(stove.x, stove.y - 40, 1)
                    
        self.game_manager.particle_system.update(dt)
        
        self.game_manager.customer_spawn_timer += dt * 1000
        if self.game_manager.customer_spawn_timer >= self.game_manager.customer_spawn_interval:
            self.game_manager.customer_spawn_timer = 0
            self.game_manager.customer_spawn_interval = pygame.time.get_ticks() % (
                CUSTOMER_SPAWN_INTERVAL_MAX - CUSTOMER_SPAWN_INTERVAL_MIN
            ) + CUSTOMER_SPAWN_INTERVAL_MIN
            self.game_manager.spawn_customer()
            
        self.game_manager.update_customers(dt)
        self.game_manager.order_system.update(dt)
        
        self.game_manager.day_timer += dt * 1000
        if self.game_manager.day_timer >= self.game_manager.day_duration:
            self.game_manager.end_day()
            
        if self.game_manager.check_victory():
            self.game_manager.start_transition(GAME_STATE_VICTORY)
            
    def render(self, screen):
        screen.fill((40, 40, 60))
        
        kitchen_offset_x = 50
        kitchen_offset_y = 60
        
        self.game_manager.kitchen.render(screen, kitchen_offset_x, kitchen_offset_y)
        
        self.game_manager.particle_system.render(screen, kitchen_offset_x, kitchen_offset_y)
        
        self.game_manager.chef.render(screen, kitchen_offset_x, kitchen_offset_y)
        
        self.render_dining_area(screen)
        
        for customer in self.game_manager.customers:
            customer.render(screen)
            
        self.game_manager.ui_manager.render_top_bar()
        self.game_manager.ui_manager.render_left_panel(self.game_manager.chef)
        self.game_manager.order_system.render_orders(screen, SCREEN_WIDTH - 200, 60)
        self.game_manager.ui_manager.render_bottom_inventory(self.game_manager.kitchen.fridge)
        
        self.render_day_timer(screen)
        
    def render_dining_area(self, screen):
        dining_x = KITCHEN_WIDTH + 100
        dining_y = 100
        dining_width = SCREEN_WIDTH - dining_x - 50
        dining_height = 400
        
        pygame.draw.rect(screen, WOOD_BROWN, (dining_x, dining_y, dining_width, dining_height))
        pygame.draw.rect(screen, BROWN, (dining_x, dining_y, dining_width, dining_height), 3)
        
        font = pygame.font.Font(None, 24)
        text = font.render("用餐区", True, WHITE)
        screen.blit(text, (dining_x + 10, dining_y + 10))
        
        seats = [(dining_x + 60, dining_y + 100), (dining_x + 180, dining_y + 100),
                (dining_x + 60, dining_y + 250), (dining_x + 180, dining_y + 250)]
                
        for i, (sx, sy) in enumerate(seats):
            pygame.draw.rect(screen, (100, 80, 60), (sx - 25, sy - 20, 50, 40))
            pygame.draw.ellipse(screen, (80, 60, 40), (sx - 20, sy - 15, 40, 30))
            
    def render_day_timer(self, screen):
        timer_ratio = 1 - (self.game_manager.day_timer / self.game_manager.day_duration)
        bar_width = int(200 * timer_ratio)
        
        pygame.draw.rect(screen, DARK_GRAY, (SCREEN_WIDTH // 2 - 100, 55, 200, 15))
        pygame.draw.rect(screen, GREEN if timer_ratio > 0.3 else ORANGE if timer_ratio > 0.1 else RED,
                        (SCREEN_WIDTH // 2 - 100, 55, bar_width, 15))
        pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH // 2 - 100, 55, 200, 15), 1)


class PauseScene:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.selected_option = 0
        self.options = ['继续游戏', '保存游戏', '返回主菜单']
        self.font = pygame.font.Font(None, 48)
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game_manager.start_transition(GAME_STATE_PLAYING)
            elif event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                self.select_option()
                
    def select_option(self):
        if self.selected_option == 0:
            self.game_manager.start_transition(GAME_STATE_PLAYING)
        elif self.selected_option == 1:
            self.game_manager.save_game()
        elif self.selected_option == 2:
            self.game_manager.start_transition(GAME_STATE_MENU)
            
    def update(self, dt):
        pass
        
    def render(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(150)
        screen.blit(overlay, (0, 0))
        
        title_font = pygame.font.Font(None, 72)
        title = title_font.render("游戏暂停", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 200))
        screen.blit(title, title_rect)
        
        center_x = SCREEN_WIDTH // 2
        start_y = 300
        
        for i, option in enumerate(self.options):
            color = YELLOW if i == self.selected_option else WHITE
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(center_x, start_y + i * 60))
            screen.blit(text, text_rect)


class DayEndScene:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.selected_option = 0
        self.options = ['升级设备', '进货食材', '开始新的一天']
        self.font = pygame.font.Font(None, 36)
        self.animation_progress = 0
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                self.select_option()
                
    def select_option(self):
        if self.selected_option == 0:
            self.game_manager.start_transition(GAME_STATE_UPGRADE)
        elif self.selected_option == 1:
            self.show_shop()
        elif self.selected_option == 2:
            self.game_manager.day_number += 1
            self.game_manager.resource_system.reset_day_earnings()
            self.game_manager.start_new_day()
            self.game_manager.start_transition(GAME_STATE_PLAYING)
            
    def show_shop(self):
        pass
        
    def update(self, dt):
        self.animation_progress = min(1, self.animation_progress + dt * 2)
        
    def render(self, screen):
        screen.fill((30, 30, 40))
        
        title_font = pygame.font.Font(None, 56)
        title = title_font.render(f"第 {self.game_manager.day_number} 天 结算", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        screen.blit(title, title_rect)
        
        stats_y = 180
        stats_font = pygame.font.Font(None, 36)
        
        earnings_text = stats_font.render(
            f"今日收入: {self.game_manager.resource_system.day_earnings} 金币", True, GREEN)
        screen.blit(earnings_text, (SCREEN_WIDTH // 2 - 120, stats_y))
        
        total_text = stats_font.render(
            f"总金币: {self.game_manager.resource_system.gold}", True, YELLOW)
        screen.blit(total_text, (SCREEN_WIDTH // 2 - 120, stats_y + 40))
        
        completed_text = stats_font.render(
            f"完成订单: {self.game_manager.order_system.completed_orders}", True, WHITE)
        screen.blit(completed_text, (SCREEN_WIDTH // 2 - 120, stats_y + 80))
        
        failed_text = stats_font.render(
            f"失败订单: {self.game_manager.order_system.failed_orders}", True, RED)
        screen.blit(failed_text, (SCREEN_WIDTH // 2 - 120, stats_y + 120))
        
        reputation_text = stats_font.render(
            f"声誉: {self.game_manager.resource_system.reputation}", True, WHITE)
        screen.blit(reputation_text, (SCREEN_WIDTH // 2 - 120, stats_y + 160))
        
        center_x = SCREEN_WIDTH // 2
        start_y = 450
        
        for i, option in enumerate(self.options):
            color = YELLOW if i == self.selected_option else WHITE
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(center_x, start_y + i * 50))
            screen.blit(text, text_rect)


class UpgradeScene:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.selected_item = 0
        self.items = ['炉灶升级', '冰箱升级', '解锁菜谱', '返回']
        self.font = pygame.font.Font(None, 36)
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game_manager.start_transition(GAME_STATE_DAY_END)
            elif event.key == pygame.K_UP:
                self.selected_item = (self.selected_item - 1) % len(self.items)
            elif event.key == pygame.K_DOWN:
                self.selected_item = (self.selected_item + 1) % len(self.items)
            elif event.key == pygame.K_RETURN:
                self.select_item()
                
    def select_item(self):
        if self.selected_item == 0:
            self.upgrade_stove()
        elif self.selected_item == 1:
            self.upgrade_fridge()
        elif self.selected_item == 2:
            self.unlock_recipe()
        elif self.selected_item == 3:
            self.game_manager.start_transition(GAME_STATE_DAY_END)
            
    def upgrade_stove(self):
        cost = EQUIPMENT_UPGRADES['stove']['cost']
        if self.game_manager.resource_system.spend_gold(cost):
            self.game_manager.kitchen.upgrade_stove()
            
    def upgrade_fridge(self):
        cost = EQUIPMENT_UPGRADES['fridge']['cost']
        if self.game_manager.resource_system.spend_gold(cost):
            self.game_manager.kitchen.upgrade_fridge()
            
    def unlock_recipe(self):
        for name, recipe in RECIPES.items():
            if not recipe['unlocked']:
                cost = recipe['base_price'] * 5
                if self.game_manager.resource_system.spend_gold(cost):
                    recipe['unlocked'] = True
                break
                
    def update(self, dt):
        pass
        
    def render(self, screen):
        screen.fill((30, 30, 40))
        
        title_font = pygame.font.Font(None, 56)
        title = title_font.render("升级商店", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        screen.blit(title, title_rect)
        
        gold_font = pygame.font.Font(None, 36)
        gold_text = gold_font.render(f"金币: {self.game_manager.resource_system.gold}", True, YELLOW)
        screen.blit(gold_text, (50, 130))
        
        center_x = SCREEN_WIDTH // 2
        start_y = 200
        
        for i, item in enumerate(self.items):
            color = YELLOW if i == self.selected_item else WHITE
            text = self.font.render(item, True, color)
            text_rect = text.get_rect(center=(center_x, start_y + i * 60))
            screen.blit(text, text_rect)
            
            if i == 0:
                info = f"当前: {self.game_manager.kitchen.stove_level}/{STOVE_MAX_COUNT}"
                cost = f"费用: {EQUIPMENT_UPGRADES['stove']['cost']}"
            elif i == 1:
                info = f"当前: {self.game_manager.kitchen.fridge_level}/2"
                cost = f"费用: {EQUIPMENT_UPGRADES['fridge']['cost']}"
            elif i == 2:
                locked = [r for r in RECIPES.values() if not r['unlocked']]
                info = f"待解锁: {len(locked)}"
                cost = "费用: 菜谱价格x5"
            else:
                continue
                
            info_text = self.font.render(info, True, LIGHT_GRAY)
            screen.blit(info_text, (center_x + 150, start_y + i * 60 - 10))
            cost_text = self.font.render(cost, True, ORANGE)
            screen.blit(cost_text, (center_x + 150, start_y + i * 60 + 15))
