import pygame

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

TILE_SIZE = 40
KITCHEN_WIDTH = 800
KITCHEN_HEIGHT = 600

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 60, 60)
GREEN = (60, 180, 60)
BLUE = (60, 120, 220)
YELLOW = (255, 220, 60)
ORANGE = (255, 165, 0)
BROWN = (139, 90, 43)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
CREAM = (255, 253, 208)
WOOD_BROWN = (160, 120, 80)
STEEL_GRAY = (180, 180, 190)

CHEF_SPEED = 200
CHEF_STAMINA_MAX = 100
CHEF_STAMINA_DRAIN = 20
CHEF_STAMINA_REGEN = 5
CHEF_SKILL_DURATION = 5000
CHEF_SKILL_SPEED_MULTIPLIER = 2.0

INITIAL_GOLD = 500
TARGET_GOLD = 50000
INITIAL_REPUTATION = 0
MICHELIN_ONE_STAR = 100
MICHELIN_TWO_STAR = 200
MICHELIN_THREE_STAR = 300

CUSTOMER_SPAWN_INTERVAL_MIN = 5000
CUSTOMER_SPAWN_INTERVAL_MAX = 15000
CUSTOMER_PATIENCE_NORMAL = 60000
CUSTOMER_PATIENCE_CRITIC = 90000
CUSTOMER_HAPPINESS_DECAY_RATE = 0.5

ORDER_BASE_REWARD = 50
ORDER_TIME_BONUS_MULTIPLIER = 0.5
ORDER_QUALITY_BONUS_MULTIPLIER = 0.3

FRIDGE_INITIAL_CAPACITY = 20
FRIDGE_UPGRADE_CAPACITY = 40
STOVE_INITIAL_COUNT = 1
STOVE_MAX_COUNT = 3

INGREDIENTS = {
    'vegetable': {'name': '蔬菜', 'price': 10, 'color': GREEN},
    'meat': {'name': '肉类', 'price': 25, 'color': RED},
    'flour': {'name': '面粉', 'price': 8, 'color': (245, 222, 179)},
    'fish': {'name': '鱼类', 'price': 30, 'color': BLUE},
    'rice': {'name': '米饭', 'price': 5, 'color': WHITE},
    'egg': {'name': '鸡蛋', 'price': 12, 'color': (255, 250, 205)},
}

RECIPES = {
    'vegetable_salad': {
        'name': '蔬菜沙拉',
        'ingredients': ['vegetable', 'vegetable'],
        'cooking_time': 3000,
        'base_price': 40,
        'difficulty': 1,
        'unlocked': True
    },
    'fried_rice': {
        'name': '蛋炒饭',
        'ingredients': ['rice', 'egg', 'vegetable'],
        'cooking_time': 5000,
        'base_price': 60,
        'difficulty': 2,
        'unlocked': True
    },
    'steak': {
        'name': '牛排',
        'ingredients': ['meat', 'vegetable'],
        'cooking_time': 8000,
        'base_price': 100,
        'difficulty': 3,
        'unlocked': False
    },
    'grilled_fish': {
        'name': '烤鱼',
        'ingredients': ['fish', 'vegetable'],
        'cooking_time': 7000,
        'base_price': 90,
        'difficulty': 2,
        'unlocked': False
    },
    'noodles': {
        'name': '手工面条',
        'ingredients': ['flour', 'egg', 'meat'],
        'cooking_time': 10000,
        'base_price': 80,
        'difficulty': 3,
        'unlocked': False
    },
    'sashimi': {
        'name': '刺身拼盘',
        'ingredients': ['fish', 'fish'],
        'cooking_time': 4000,
        'base_price': 120,
        'difficulty': 4,
        'unlocked': False
    },
}

EQUIPMENT_UPGRADES = {
    'stove': {
        'name': '炉灶',
        'cost': 2000,
        'max_level': 3
    },
    'fridge': {
        'name': '冰箱',
        'cost': 1500,
        'max_level': 2
    },
    'counter': {
        'name': '操作台',
        'cost': 1000,
        'max_level': 2
    }
}

GAME_STATE_MENU = 'menu'
GAME_STATE_PLAYING = 'playing'
GAME_STATE_PAUSED = 'paused'
GAME_STATE_DAY_END = 'day_end'
GAME_STATE_UPGRADE = 'upgrade'
GAME_STATE_GAME_OVER = 'game_over'
GAME_STATE_VICTORY = 'victory'

CHOPPING_KEYS = ['A', 'S', 'D', 'F']
CHOPPING_TIMING_WINDOW = 500
STIR_RING_INNER = 100
STIR_RING_OUTER = 150
STIR_OPTIMAL_MIN = 115
STIR_OPTIMAL_MAX = 135
