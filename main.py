import pygame
import sys
from config import *
from game_manager import GameManager

def main():
    pygame.init()
    pygame.mixer.init()
    
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("米其林之路 - 餐厅经营与烹饪游戏")
    
    clock = pygame.time.Clock()
    
    game_manager = GameManager(screen)
    
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game_manager.handle_event(event)
        
        game_manager.update(dt)
        game_manager.render()
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
