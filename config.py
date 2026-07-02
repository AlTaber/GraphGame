import pygame
import math

# Инициализируем pygame здесь, так как нам нужно сразу создать шрифты
pygame.init()

# --- Основные настройки окна ---
WIDTH, HEIGHT = 1600, 900
FPS = 120
PPU_BASE = 25  
MAP_W, MAP_H = 32, 18 

# --- Цвета ---
BG_COLOR = (250, 250, 250)
GRID_COLOR = (230, 230, 235)
AXIS_COLOR = (150, 150, 160)
TEXT_COLOR = (40, 40, 40)
BLUE_TURRET = (50, 100, 200)
RED_TARGET = (220, 50, 50)
GRAPH_COLOR = (220, 40, 40)
GHOST_COLOR = (220, 40, 40, 76) 
CRASH_COLOR = (40, 200, 80)
UI_BG = (240, 240, 245)
UI_WIN_BG = (240, 240, 245, 230)

# --- Математическое окружение ---
MATH_ENV = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "sqrt": math.sqrt, "abs": abs, "pi": math.pi, "e": math.e
}

# --- Шрифты ---
title_font = pygame.font.SysFont("segoeui", 72, bold=True)
btn_font = pygame.font.SysFont("segoeui", 26)
ui_font = pygame.font.SysFont("segoeui", 22)
axis_font = pygame.font.SysFont("segoeui", 16)
math_font = pygame.font.SysFont("consolas", 32)
math_font_bold = pygame.font.SysFont("consolas", 32, bold=True)