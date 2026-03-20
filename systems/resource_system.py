from config import *

class ResourceSystem:
    def __init__(self):
        self.gold = INITIAL_GOLD
        self.reputation = INITIAL_REPUTATION
        self.day_earnings = 0
        self.total_earnings = 0
        
    def reset(self):
        self.gold = INITIAL_GOLD
        self.reputation = INITIAL_REPUTATION
        self.day_earnings = 0
        self.total_earnings = 0
        
    def add_gold(self, amount):
        self.gold += amount
        self.day_earnings += amount
        self.total_earnings += amount
        
    def spend_gold(self, amount):
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False
        
    def add_reputation(self, amount):
        self.reputation = max(0, self.reputation + amount)
        
    def get_star_rating(self):
        if self.reputation >= MICHELIN_THREE_STAR:
            return 3
        elif self.reputation >= MICHELIN_TWO_STAR:
            return 2
        elif self.reputation >= MICHELIN_ONE_STAR:
            return 1
        return 0
        
    def can_afford(self, amount):
        return self.gold >= amount
        
    def reset_day_earnings(self):
        self.day_earnings = 0
        
    def save(self):
        return {
            'gold': self.gold,
            'reputation': self.reputation,
            'total_earnings': self.total_earnings
        }
        
    def load(self, data):
        self.gold = data.get('gold', INITIAL_GOLD)
        self.reputation = data.get('reputation', INITIAL_REPUTATION)
        self.total_earnings = data.get('total_earnings', 0)
