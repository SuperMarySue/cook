import pygame
import random
from config import *
from entities.chef import Chef
from entities.customer import Customer
from entities.kitchen import Kitchen
from systems.order_system import OrderSystem
from systems.resource_system import ResourceSystem
from systems.particle_system import ParticleSystem
from ui.ui_manager import UIManager
from ui.scenes import MenuScene, GameScene, PauseScene, DayEndScene, UpgradeScene
from systems.save_system import SaveSystem

class GameManager:
    def __init__(self, screen):
        self.screen = screen
        self.state = GAME_STATE_MENU
        self.previous_state = None
        self.transition_alpha = 0
        self.transitioning = False
        self.transition_target = None
        
        self.save_system = SaveSystem()
        self.resource_system = ResourceSystem()
        self.kitchen = Kitchen()
        self.chef = Chef(400, 400, self.kitchen)
        self.order_system = OrderSystem(self.resource_system)
        self.particle_system = ParticleSystem()
        self.ui_manager = UIManager(screen, self.resource_system, self.order_system)
        
        self.customers = []
        self.customer_spawn_timer = 0
        self.customer_spawn_interval = random.randint(
            CUSTOMER_SPAWN_INTERVAL_MIN, 
            CUSTOMER_SPAWN_INTERVAL_MAX
        )
        
        self.day_timer = 0
        self.day_duration = 180000
        self.day_number = 1
        
        self.scenes = {
            GAME_STATE_MENU: MenuScene(self),
            GAME_STATE_PLAYING: GameScene(self),
            GAME_STATE_PAUSED: PauseScene(self),
            GAME_STATE_DAY_END: DayEndScene(self),
            GAME_STATE_UPGRADE: UpgradeScene(self),
            GAME_STATE_GAME_OVER: GameScene(self),
            GAME_STATE_VICTORY: GameScene(self),
        }
        
        self.current_minigame = None
        
    def handle_event(self, event):
        if self.transitioning:
            return
            
        if self.current_minigame:
            self.current_minigame.handle_event(event)
            return
            
        self.scenes[self.state].handle_event(event)
        
    def update(self, dt):
        if self.transitioning:
            self.update_transition(dt)
            return
            
        if self.current_minigame:
            result = self.current_minigame.update(dt)
            if result is not None:
                self.current_minigame = None
            return
            
        self.scenes[self.state].update(dt)
        
    def update_transition(self, dt):
        if self.transition_alpha < 255:
            self.transition_alpha = min(255, self.transition_alpha + 500 * dt)
            if self.transition_alpha >= 255 and self.transition_target is not None:
                self.state = self.transition_target
                self.transition_target = None
        else:
            self.transition_alpha = max(0, self.transition_alpha - 500 * dt)
            if self.transition_alpha <= 0:
                self.transitioning = False
                self.transition_alpha = 0
        
    def start_transition(self, target_state):
        self.transitioning = True
        self.transition_target = target_state
        self.transition_alpha = 0
        
    def render(self):
        self.scenes[self.state].render(self.screen)
        
        if self.current_minigame:
            self.current_minigame.render(self.screen)
            
        if self.transitioning:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill(BLACK)
            overlay.set_alpha(int(self.transition_alpha))
            self.screen.blit(overlay, (0, 0))
            
    def spawn_customer(self):
        is_critic = random.random() < 0.1
        customer = Customer(is_critic)
        self.customers.append(customer)
        self.order_system.create_order(customer)
        
    def update_customers(self, dt):
        for customer in self.customers[:]:
            customer.update(dt)
            if customer.has_left:
                self.customers.remove(customer)
                if customer.order and customer.order.active:
                    self.order_system.cancel_order(customer.order)
                    self.resource_system.add_reputation(-5)
                    
    def start_new_day(self):
        self.day_timer = 0
        self.customers.clear()
        self.order_system.reset()
        self.customer_spawn_interval = random.randint(
            CUSTOMER_SPAWN_INTERVAL_MIN,
            CUSTOMER_SPAWN_INTERVAL_MAX
        )
        
    def end_day(self):
        self.start_transition(GAME_STATE_DAY_END)
        
    def check_victory(self):
        if self.resource_system.gold >= TARGET_GOLD:
            unlocked_count = sum(1 for r in RECIPES.values() if r['unlocked'])
            if unlocked_count >= 4:
                if self.resource_system.reputation >= MICHELIN_ONE_STAR:
                    return True
        return False
        
    def start_minigame(self, minigame_type, cooking_item):
        from systems.cooking_minigame import CookingMinigame
        self.current_minigame = CookingMinigame(minigame_type, cooking_item, self)
        
    def new_game(self):
        self.resource_system.reset()
        self.kitchen.reset()
        self.chef.reset()
        self.order_system.reset()
        self.customers.clear()
        self.day_number = 1
        self.start_transition(GAME_STATE_PLAYING)
        
    def load_game(self):
        data = self.save_system.load()
        if data:
            self.resource_system.load(data['resources'])
            self.kitchen.load(data['kitchen'])
            self.day_number = data.get('day_number', 1)
            self.start_transition(GAME_STATE_PLAYING)
            return True
        return False
        
    def save_game(self):
        data = {
            'resources': self.resource_system.save(),
            'kitchen': self.kitchen.save(),
            'day_number': self.day_number
        }
        self.save_system.save(data)
