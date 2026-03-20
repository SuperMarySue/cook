import pygame
import random
import math
from config import *

class Particle:
    def __init__(self, x, y, particle_type='fire'):
        self.x = x
        self.y = y
        self.particle_type = particle_type
        self.lifetime = random.uniform(0.5, 1.5)
        self.age = 0
        self.size = random.randint(3, 8)
        self.vx = random.uniform(-20, 20)
        self.vy = random.uniform(-50, -20)
        self.alpha = 255
        
        if particle_type == 'fire':
            self.color = random.choice([RED, ORANGE, YELLOW])
            self.vy = random.uniform(-80, -40)
        elif particle_type == 'smoke':
            self.color = random.choice([GRAY, DARK_GRAY, (100, 100, 100)])
            self.size = random.randint(5, 15)
            self.lifetime = random.uniform(1.0, 2.5)
        elif particle_type == 'sparkle':
            self.color = random.choice([YELLOW, WHITE, (255, 215, 0)])
            self.size = random.randint(2, 5)
            self.lifetime = random.uniform(0.3, 0.8)
        elif particle_type == 'steam':
            self.color = (200, 200, 200, 150)
            self.size = random.randint(8, 20)
            self.lifetime = random.uniform(1.0, 2.0)
            
    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        if self.particle_type == 'fire':
            self.vy -= 50 * dt
            self.size = max(1, self.size - 3 * dt)
        elif self.particle_type == 'smoke':
            self.vx += random.uniform(-10, 10) * dt
            self.size += 5 * dt
        elif self.particle_type == 'sparkle':
            self.vy += 30 * dt
        elif self.particle_type == 'steam':
            self.size += 10 * dt
            self.vx += random.uniform(-5, 5) * dt
            
        self.alpha = int(255 * (1 - self.age / self.lifetime))
        
    def is_alive(self):
        return self.age < self.lifetime
        
    def render(self, screen):
        if self.alpha <= 0:
            return
            
        surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        color_with_alpha = (*self.color[:3], max(0, min(255, self.alpha)))
        pygame.draw.circle(surface, color_with_alpha, (self.size, self.size), self.size)
        screen.blit(surface, (int(self.x - self.size), int(self.y - self.size)))


class ParticleSystem:
    def __init__(self):
        self.particles = []
        
    def emit(self, x, y, particle_type, count=1):
        for _ in range(count):
            particle = Particle(x, y, particle_type)
            self.particles.append(particle)
            
    def emit_fire(self, x, y, count=5):
        for _ in range(count):
            offset_x = random.randint(-15, 15)
            particle = Particle(x + offset_x, y, 'fire')
            self.particles.append(particle)
            
    def emit_smoke(self, x, y, count=3):
        for _ in range(count):
            offset_x = random.randint(-10, 10)
            particle = Particle(x + offset_x, y, 'smoke')
            self.particles.append(particle)
            
    def emit_sparkle(self, x, y, count=10):
        for _ in range(count):
            offset_x = random.randint(-30, 30)
            offset_y = random.randint(-30, 30)
            particle = Particle(x + offset_x, y + offset_y, 'sparkle')
            self.particles.append(particle)
            
    def emit_steam(self, x, y, count=2):
        for _ in range(count):
            offset_x = random.randint(-10, 10)
            particle = Particle(x + offset_x, y, 'steam')
            self.particles.append(particle)
            
    def update(self, dt):
        for particle in self.particles[:]:
            particle.update(dt)
            if not particle.is_alive():
                self.particles.remove(particle)
                
    def render(self, screen, offset_x=0, offset_y=0):
        for particle in self.particles:
            particle.x += offset_x
            particle.y += offset_y
            particle.render(screen)
            particle.x -= offset_x
            particle.y -= offset_y
            
    def clear(self):
        self.particles.clear()
