import pygame
import os

def get_chinese_font(size):
    chinese_fonts = [
        "SimHei",
        "Microsoft YaHei",
        "SimSun",
        "NSimSun",
        "FangSong",
        "KaiTi",
        "Arial Unicode MS",
    ]
    
    for font_name in chinese_fonts:
        try:
            font = pygame.font.SysFont(font_name, size)
            test_surface = font.render("测试", True, (255, 255, 255))
            if test_surface.get_width() > 10:
                return font
        except:
            continue
    
    return pygame.font.Font(None, size)

def get_font(size):
    return get_chinese_font(size)
