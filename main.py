import pygame
import sys
import math

# ==========================================
# MODULE 1: CONFIG & SETUP
# ==========================================
WIDTH, HEIGHT = 1600, 900
FPS = 120
PPU_BASE = 25  
MAP_W, MAP_H = 32, 18 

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

MATH_ENV = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "sqrt": math.sqrt, "abs": abs, "pi": math.pi, "e": math.e
}

pygame.init()
title_font = pygame.font.SysFont("segoeui", 72, bold=True)
btn_font = pygame.font.SysFont("segoeui", 26)
ui_font = pygame.font.SysFont("segoeui", 22)
axis_font = pygame.font.SysFont("segoeui", 16)
math_font = pygame.font.SysFont("consolas", 32)
math_font_bold = pygame.font.SysFont("consolas", 32, bold=True)


# ==========================================
# MODULE 2: UI COMPONENTS
# ==========================================
class Button:
    def __init__(self, x, y, width, height, text, action, param=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.param = param
        self.is_hovered = False

    def draw(self, surface):
        color = (220, 220, 230) if self.is_hovered else UI_BG
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (180, 180, 190), self.rect, width=2, border_radius=8)
        text_surf = btn_font.render(self.text, True, TEXT_COLOR)
        surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def update(self, mouse_pos): 
        self.is_hovered = self.rect.collidepoint(mouse_pos)

class Slider:
    def __init__(self, x, y, width):
        self.rect = pygame.Rect(x, y, width, 20)
        self.values = [0.1, 0.01, 0.001]
        self.index = 0
        self.dragging = False
        
    def get_value(self): return self.values[self.index]
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self.update_index(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1: 
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging: 
            self.update_index(event.pos[0])

    def update_index(self, mouse_x):
        rel_x = max(0, min(mouse_x - self.rect.x, self.rect.width))
        ratio = rel_x / self.rect.width
        if ratio < 0.25: self.index = 0
        elif ratio < 0.75: self.index = 1
        else: self.index = 2

    def draw(self, surface):
        pygame.draw.rect(surface, (200, 200, 205), self.rect, border_radius=10)
        step_width = self.rect.width / 2
        handle_x = self.rect.x + (self.index * step_width)
        pygame.draw.circle(surface, (100, 100, 200), (int(handle_x), self.rect.centery), 15)
        val_text = ui_font.render(f"Дискретизация: {self.get_value()}", True, TEXT_COLOR)
        surface.blit(val_text, (self.rect.centerx - val_text.get_width()//2, self.rect.y - 35))
        if self.index == 2:
            warn_text = axis_font.render("Внимание: возможны задержки при просчете", True, (200, 100, 50))
            surface.blit(warn_text, (self.rect.centerx - warn_text.get_width()//2, self.rect.y + 25))

class AdvancedTextBox:
    def __init__(self, x, y, min_width, height, prefix="y = ", active=False):
        self.rect = pygame.Rect(x, y, min_width, height)
        self.min_width = min_width
        self.prefix = prefix
        self.text = ""
        self.active = active
        self.cursor_idx = 0
        self.cursor_timer = 0
        self.cursor_visible = True
        self.limit = 25

    def handle_event(self, event):
        if not self.active: return
        if event.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            if mods & pygame.KMOD_CTRL:
                if event.key == pygame.K_c: 
                    pygame.scrap.put_text(self.text)
                elif event.key == pygame.K_v:
                    clip_text = pygame.scrap.get_text()
                    if clip_text:
                        clip_text = clip_text.strip('\x00\r\n')
                        to_insert = clip_text[:self.limit - len(self.text)]
                        self.text = self.text[:self.cursor_idx] + to_insert + self.text[self.cursor_idx:]
                        self.cursor_idx += len(to_insert)
                return
            if event.key == pygame.K_LEFT:
                self.cursor_idx = max(0, self.cursor_idx - 1)
                self.cursor_visible = True
            elif event.key == pygame.K_RIGHT:
                self.cursor_idx = min(len(self.text), self.cursor_idx + 1)
                self.cursor_visible = True
            elif event.key == pygame.K_BACKSPACE:
                if self.cursor_idx > 0:
                    self.text = self.text[:self.cursor_idx-1] + self.text[self.cursor_idx:]
                    self.cursor_idx -= 1
            elif event.key == pygame.K_DELETE:
                if self.cursor_idx < len(self.text):
                    self.text = self.text[:self.cursor_idx] + self.text[self.cursor_idx+1:]
            elif event.key != pygame.K_RETURN and event.key != pygame.K_TAB and event.unicode:
                if len(self.text) < self.limit:
                    self.text = self.text[:self.cursor_idx] + event.unicode + self.text[self.cursor_idx:]
                    self.cursor_idx += 1

    def draw(self, surface, dt):
        self.cursor_timer += dt
        if self.cursor_timer >= 500:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
            
        prefix_surf = math_font_bold.render(self.prefix, True, (20, 20, 20))
        text_surf = math_font.render(self.text if self.text else "?", True, TEXT_COLOR if self.text else (180,180,180))
        
        content_width = prefix_surf.get_width() + text_surf.get_width()
        self.rect.width = max(self.min_width, content_width + 40)
        
        pygame.draw.rect(surface, (255, 255, 255), self.rect, border_radius=8)
        border_color = (100, 100, 200) if self.active else (180, 180, 190)
        border_width = 3 if self.active else 2
        pygame.draw.rect(surface, border_color, self.rect, width=border_width, border_radius=8)
        
        start_x = self.rect.x + 15
        surface.blit(prefix_surf, (start_x, self.rect.y + 15))
        surface.blit(text_surf, (start_x + prefix_surf.get_width(), self.rect.y + 15))
        
        if self.active and self.cursor_visible:
            text_before_cursor = self.text[:self.cursor_idx]
            cursor_offset = math_font.render(text_before_cursor, True, (0,0,0)).get_width()
            cursor_x = start_x + prefix_surf.get_width() + cursor_offset
            pygame.draw.line(surface, TEXT_COLOR, (cursor_x, self.rect.y + 12), (cursor_x, self.rect.y + 45), 2)


# ==========================================
# MODULE 3: LEVEL ENTITIES (OBSTACLES)
# ==========================================
class Obstacle:
    def __init__(self, color, destructible):
        self.color = color; self.destructible = destructible; self.holes = []
    def add_hole(self, x, y, r=0.5):
        if self.destructible: self.holes.append((x, y, r))
    def in_hole(self, x, y):
        for hx, hy, hr in self.holes:
            if (x - hx)**2 + (y - hy)**2 <= hr**2: return True
        return False
    def collide(self, x, y): return False

class CircleObstacle(Obstacle):
    def __init__(self, cx, cy, r, color, destructible):
        super().__init__(color, destructible)
        self.cx, self.cy, self.r = cx, cy, r
    def collide(self, x, y):
        if (x - self.cx)**2 + (y - self.cy)**2 <= self.r**2: return not self.in_hole(x, y)
        return False

class SegmentObstacle(Obstacle):
    def __init__(self, x1, y1, x2, y2, thickness, color, destructible):
        super().__init__(color, destructible)
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2; self.thickness = thickness
    def collide(self, x, y):
        l2 = (self.x2 - self.x1)**2 + (self.y2 - self.y1)**2
        if l2 == 0: dist = math.hypot(x - self.x1, y - self.y1)
        else:
            t = max(0, min(1, ((x - self.x1)*(self.x2 - self.x1) + (y - self.y1)*(self.y2 - self.y1)) / l2))
            px, py = self.x1 + t*(self.x2 - self.x1), self.y1 + t*(self.y2 - self.y1)
            dist = math.hypot(x - px, y - py)
        if dist <= self.thickness / 2: return not self.in_hole(x, y)
        return False


# ==========================================
# MODULE 4: LEVEL MANAGER
# ==========================================
class LevelManager:
    @staticmethod
    def generate_tunnel(func_str, turret_pos, x_dir, x_min, x_max, step, gap, obs_radius, c_obs):
        obstacles = []
        MATH_ENV['x'] = 0
        try: y0 = eval(func_str, {"__builtins__": {}}, MATH_ENV)
        except Exception: return []
        
        # 1. Предрасчет точек идеального пути (для зачистки каши из кругов)
        path_points = []
        px = 0
        while px <= x_max + 5:
            local_x = px * x_dir
            MATH_ENV['x'] = local_x
            try:
                y = eval(func_str, {"__builtins__": {}}, MATH_ENV)
                global_y = turret_pos[1] + (y - y0)
                global_x = turret_pos[0] + local_x
                path_points.append((global_x, global_y))
            except Exception: pass
            px += 0.5
            
        # 2. Генерация препятствий с проверкой на пересечение
        x = x_min
        while x <= x_max:
            local_x = x * x_dir
            MATH_ENV['x'] = local_x
            try:
                y = eval(func_str, {"__builtins__": {}}, MATH_ENV)
                global_y = turret_pos[1] + (y - y0)
                global_x = turret_pos[0] + local_x
                
                MATH_ENV['x'] = local_x + 0.01 * x_dir
                y_plus = eval(func_str, {"__builtins__": {}}, MATH_ENV)
                dy = y_plus - y
                dx = 0.01 * x_dir
                
                l = math.hypot(dx, dy)
                if l == 0: l = 1
                nx, ny = -dy/l, dx/l
                
                cx1, cy1 = global_x + nx * gap, global_y + ny * gap
                cx2, cy2 = global_x - nx * gap, global_y - ny * gap
                
                # Умный фильтр: удаляет препятствия, если они слишком близко к ЛЮБОЙ точке пути или турели
                def is_valid(cx, cy):
                    if math.hypot(cx - turret_pos[0], cy - turret_pos[1]) < obs_radius + 2.0:
                        return False
                    for p_x, p_y in path_points:
                        # gap - 0.2 дает небольшой допуск, гарантируя что туннель не будет уже чем gap
                        if math.hypot(cx - p_x, cy - p_y) < gap - 0.2:
                            return False
                    return True

                if is_valid(cx1, cy1):
                    obstacles.append(CircleObstacle(cx1, cy1, obs_radius, c_obs, False))
                if is_valid(cx2, cy2):
                    obstacles.append(CircleObstacle(cx2, cy2, obs_radius, c_obs, False))
            except Exception: pass
            x += step
        return obstacles

    @staticmethod
    def get_tutorial_level(level_num):
        c_blue = (50, 80, 180)
        cfg = {
            'type': 'tutorial', 'turret_pos': (-25, -10), 'x_dir': 1,
            'max_angle': None, 'string_targets': [], 'targets': []
        }
        
        def place_target(func, x_local_dist):
            MATH_ENV['x'] = 0
            y0 = eval(func, {"__builtins__": {}}, MATH_ENV)
            MATH_ENV['x'] = x_local_dist * cfg['x_dir']
            y_tgt = eval(func, {"__builtins__": {}}, MATH_ENV)
            global_x = cfg['turret_pos'][0] + (x_local_dist * cfg['x_dir'])
            global_y = cfg['turret_pos'][1] + (y_tgt - y0)
            cfg['targets'] = [{'pos': (global_x, global_y), 'radius': 1.5, 'hit': False}]

        if level_num == 1:
            cfg['display_template'] = "A*x"
            cfg['eval_template'] = "({A})*x"
            cfg['params'] = ['A']
            func = "0.5*x"
            place_target(func, 30)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 3.5, 1.5, c_blue)
            
        elif level_num == 2:
            cfg['turret_pos'] = (-20, 0)
            cfg['display_template'] = "A*(x + B)^2"
            cfg['eval_template'] = "({A})*(x + ({B}))**2"
            cfg['params'] = ['A', 'B']
            func = "-0.01*(x - 20)**2"
            place_target(func, 35)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.0, 1.5, c_blue)
            
        elif level_num == 3:
            cfg['turret_pos'] = (-25, 0)
            cfg['display_template'] = "A*sin(B*x)"
            cfg['eval_template'] = "({A})*sin(({B})*x)"
            cfg['params'] = ['A', 'B']
            func = "8*sin(0.2*x)"
            place_target(func, 40)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 4, 45, 1.5, 3.8, 1.5, c_blue)
            
        elif level_num == 4:
            cfg['turret_pos'] = (-20, -10)
            cfg['display_template'] = "A*abs(x + B)"
            cfg['eval_template'] = "({A})*abs(x + ({B}))"
            cfg['params'] = ['A', 'B']
            func = "-1*abs(x - 20)"
            place_target(func, 40) 
            # Увеличенный gap позволяет безопасно пройти "острие" галочки
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.5, 1.5, c_blue)
            
        elif level_num == 5:
            cfg['turret_pos'] = (-25, -12)
            cfg['display_template'] = "A*e^(B*x)"
            cfg['eval_template'] = "({A})*e**(({B})*x)"
            cfg['params'] = ['A', 'B']
            func = "0.5*e**(0.1*x)"
            place_target(func, 35)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 40, 1.5, 4.0, 1.5, c_blue)
            
        elif level_num == 6:
            cfg['turret_pos'] = (-25, 0)
            cfg['display_template'] = "A*(x + B)^3"
            cfg['eval_template'] = "({A})*(x + ({B}))**3"
            cfg['params'] = ['A', 'B']
            func = "0.001*(x - 20)**3"
            place_target(func, 40)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.0, 1.5, c_blue)
            
        elif level_num == 7:
            cfg['turret_pos'] = (-25, -10)
            cfg['display_template'] = "A*sqrt(x + B)"
            cfg['eval_template'] = "({A})*sqrt(x + ({B}))"
            cfg['params'] = ['A', 'B']
            func = "4*sqrt(x)"
            place_target(func, 40)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 2, 45, 1.5, 3.5, 1.5, c_blue)

        elif level_num == 8:
            cfg['turret_pos'] = (-25, -5)
            cfg['display_template'] = "A*x + B*sin(C*x)"
            cfg['eval_template'] = "({A})*x + ({B})*sin(({C})*x)"
            cfg['params'] = ['A', 'B', 'C']
            func = "0.2*x + 3*sin(0.3*x)" # Частота понижена для комфортного прохождения
            place_target(func, 45)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 4, 45, 1.5, 4.2, 1.5, c_blue)

        elif level_num == 9:
            cfg['turret_pos'] = (-25, -10)
            cfg['display_template'] = "A*abs(x + B) + C*x"
            cfg['eval_template'] = "({A})*abs(x + ({B})) + ({C})*x"
            cfg['params'] = ['A', 'B', 'C']
            func = "-0.5*abs(x - 20) + 0.3*x"
            place_target(func, 45)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.2, 1.5, c_blue)

        elif level_num == 10:
            cfg['turret_pos'] = (-25, 0)
            cfg['display_template'] = "A*sin(B*x)*e^(C*x)"
            cfg['eval_template'] = "({A})*sin(({B})*x)*e**(({C})*x)"
            cfg['params'] = ['A', 'B', 'C']
            func = "3*sin(0.25*x)*e**(0.03*x)" # Сглажено, чтобы нормали не сходили с ума
            place_target(func, 45)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 4, 45, 1.5, 4.5, 1.5, c_blue)
            
        return cfg

    @staticmethod
    def get_standard_level(level_num):
        c_black = (40, 40, 40) 
        c_blue = (50, 80, 180)
        
        cfg = {
            'type': 'standard', 'turret_pos': (-20, -10), 'x_dir': 1,
            'max_angle': None, 'targets': [], 'string_targets': [], 'obstacles': []
        }
        
        if level_num == 1:
            cfg['targets'] = [{'pos': (15, 8), 'radius': 1.0, 'hit': False}]
            
        elif level_num == 2:
            cfg['turret_pos'] = (-28, 14)
            cfg['targets'] = [
                {'pos': (10, 10), 'radius': 1.0, 'hit': False},
                {'pos': (25, -2), 'radius': 1.0, 'hit': False},
                {'pos': (15, -12), 'radius': 1.0, 'hit': False},
                {'pos': (-10, -5), 'radius': 1.0, 'hit': False},
                {'pos': (0, 5), 'radius': 1.0, 'hit': False}
            ]
            
        elif level_num == 3:
            cfg['turret_pos'] = (-25, -5)
            cfg['targets'] = [{'pos': (22, 10), 'radius': 1.0, 'hit': False}]
            cfg['obstacles'] = [
                CircleObstacle(-5, 0, 4, c_black, True),
                CircleObstacle(10, -8, 3.5, c_blue, False),
                SegmentObstacle(-15, 12, 0, 12, 2.0, c_black, True),
                SegmentObstacle(8, 2, 8, 15, 1.5, c_blue, False)
            ]
            
        elif level_num == 4:
            cfg['turret_pos'] = (25, -5) 
            cfg['x_dir'] = -1 
            cfg['max_angle'] = 45.0 
            cfg['string_targets'] = [{'p1': (-25, -10), 'p2': (-25, 10), 'hit': False}]
            cfg['obstacles'] = [
                CircleObstacle(10, -5, 4.0, c_blue, False),   
                CircleObstacle(15, 8, 3.5, c_blue, False),
                CircleObstacle(-5, 2, 4.5, c_blue, False),
                CircleObstacle(0, -10, 4.0, c_blue, False),
                CircleObstacle(-15, -6, 4.0, c_blue, False),
                CircleObstacle(-10, 12, 4.5, c_blue, False),
                CircleObstacle(5, 5, 3.5, c_blue, False)
            ]
            
        elif level_num == 5:
            cfg['turret_pos'] = (-25, -10)
            cfg['string_targets'] = [
                {'p1': (-10, -12), 'p2': (-10, -6), 'hit': False},
                {'p1': (15, 6), 'p2': (15, 12), 'hit': False}
            ]
            cfg['obstacles'] = [
                CircleObstacle(-15, 2, 6.0, c_blue, False),
                SegmentObstacle(-25, -5, -10, -5, 2.0, c_blue, False),
                CircleObstacle(0, -12, 6.0, c_blue, False),
                CircleObstacle(15, -4, 6.0, c_blue, False),
                SegmentObstacle(-5, 10, 20, 10, 2.0, c_blue, False),
                CircleObstacle(-10, -8.8, 1.5, c_black, True),
                CircleObstacle(5, 7.6, 1.5, c_black, True)
            ]
            
        elif level_num == 6:
            cfg['turret_pos'] = (-28, -15)
            cfg['string_targets'] = [
                {'p1': (-18, -17), 'p2': (-18, -11), 'hit': False}, 
                {'p1': (-8, -4), 'p2': (-8, 2), 'hit': False},      
                {'p1': (-3, -3), 'p2': (-3, 3), 'hit': False},      
                {'p1': (7, 4), 'p2': (7, 10), 'hit': False},        
                {'p1': (17, 12), 'p2': (17, 18), 'hit': False}      
            ]
            cfg['obstacles'] = [
                CircleObstacle(-20, -2, 6.0, c_blue, False),  
                CircleObstacle(-5, -12, 5.0, c_blue, False),  
                CircleObstacle(5, 15, 6.0, c_blue, False),    
                CircleObstacle(18, 2, 6.0, c_blue, False),    
                SegmentObstacle(-30, -9, -15, -9, 2.0, c_blue, False), 
                SegmentObstacle(-10, 5, 5, 5, 2.0, c_blue, False),     
                SegmentObstacle(12, 8, 25, 8, 2.0, c_blue, False),     
                CircleObstacle(-13, -7.5, 1.5, c_black, True),
                CircleObstacle(2, 1.1, 1.5, c_black, True),
                CircleObstacle(12, 13.9, 1.5, c_black, True)
            ]
        return cfg


# ==========================================
# MODULE 5: GAME ENGINE
# ==========================================
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("GraphGame")
        self.clock = pygame.time.Clock()
        self.state = "MAIN_MENU" 
        
        self.cam_x, self.cam_y, self.zoom = 0, 0, 1.0
        self.is_panning = False
        self.pan_start = (0, 0)
        self.pi_mode = False
        
        self.setup_menus()
        
    def to_screen(self, lx, ly):
        sx = (WIDTH // 2) + (lx * PPU_BASE * self.zoom) + self.cam_x
        sy = (HEIGHT // 2) - (ly * PPU_BASE * self.zoom) + self.cam_y
        return sx, sy

    def to_logical(self, sx, sy):
        lx = (sx - (WIDTH // 2) - self.cam_x) / (PPU_BASE * self.zoom)
        ly = ((HEIGHT // 2) - sy + self.cam_y) / (PPU_BASE * self.zoom)
        return lx, ly

    def clamp_camera(self):
        limit_x = max(0.0, MAP_W * PPU_BASE * self.zoom - WIDTH / 2)
        limit_y = max(0.0, MAP_H * PPU_BASE * self.zoom - HEIGHT / 2)
        self.cam_x = max(-limit_x, min(limit_x, self.cam_x))
        self.cam_y = max(-limit_y, min(limit_y, self.cam_y))

    def setup_menus(self):
        center_x = WIDTH // 2 - 200
        self.main_menu_btns = [
            Button(center_x, 300, 400, 60, "Туториал", "TUTORIAL_MENU"),
            Button(center_x, 380, 400, 60, "Уровни", "LEVELS_MENU"),
            Button(center_x, 460, 400, 60, "Выход", "QUIT")
        ]
        self.slider = Slider(WIDTH//2 - 200, 600, 400)
        
        def create_grid(cols, count, start_y, action_prefix):
            btns = []
            btn_size = 90
            spacing = 25
            total_width = cols * btn_size + (cols - 1) * spacing
            start_x = WIDTH // 2 - total_width // 2
            
            for i in range(count):
                row = i // cols
                col = i % cols
                bx = start_x + col * (btn_size + spacing)
                by = start_y + row * (btn_size + spacing)
                btns.append(Button(bx, by, btn_size, btn_size, str(i+1), action_prefix, i+1))
            
            rows = math.ceil(count / cols)
            back_y = start_y + rows * (btn_size + spacing) + 30
            btns.append(Button(WIDTH // 2 - 150, back_y, 300, 50, "Назад", "MAIN_MENU"))
            return btns
            
        self.tutorial_menu_btns = create_grid(5, 10, 250, "LOAD_TUTORIAL")
        self.levels_menu_btns = create_grid(3, 6, 250, "LOAD_STANDARD")

    def load_level(self, level_num, is_tutorial):
        self.current_level = level_num
        self.is_tutorial = is_tutorial
        self.cam_x, self.cam_y, self.zoom = 0, 0, 1.0 
        self.turret_angle = 0.0
        
        if is_tutorial: cfg = LevelManager.get_tutorial_level(level_num)
        else: cfg = LevelManager.get_standard_level(level_num)
        
        self.turret_pos = cfg['turret_pos']
        self.x_dir = cfg['x_dir']
        self.max_angle = cfg['max_angle']
        self.targets = cfg['targets']
        self.string_targets = cfg['string_targets']
        self.obstacles = cfg['obstacles']
        
        self.textboxes = []
        if is_tutorial:
            self.display_template = cfg['display_template']
            self.eval_template = cfg['eval_template']
            self.params = cfg['params']
            tb_width = 150
            for i, p in enumerate(self.params):
                tb = AdvancedTextBox(0, HEIGHT - 90, tb_width, 60, prefix=f"{p} = ", active=(i==0))
                self.textboxes.append(tb)
        else:
            self.textboxes = [AdvancedTextBox(WIDTH // 2 - 250, HEIGHT - 90, 500, 60, prefix="y = ", active=True)]
            
        self.btn_back = Button(20, 20, 120, 45, "Меню", "LEVELS_MENU" if not is_tutorial else "TUTORIAL_MENU")
        self.btn_pi = Button(160, 20, 60, 45, "\u03C0", "TOGGLE_PI") 
        self.btn_dir = Button(WIDTH - 240, HEIGHT - 85, 220, 50, "Направление: X \u2192", "TOGGLE_DIR")
        if self.x_dir == -1: self.btn_dir.text = "Направление: \u2190 X"
        
        if not self.is_tutorial:
            self.popup_rect = pygame.Rect(WIDTH - 380, 20, 360, 290)
            self.btn_restart = Button(WIDTH - 360, 190, 150, 40, "Заново", "RESTART")
            self.btn_win_menu = Button(WIDTH - 200, 190, 150, 40, "Меню", "MENU_FROM_WIN")
            self.btn_copy = Button(WIDTH - 360, 240, 310, 40, "Скопировать функцию", "COPY_FUNC")
        else:
            self.popup_rect = pygame.Rect(WIDTH - 380, 20, 360, 240)
            self.btn_restart = Button(WIDTH - 360, 190, 150, 40, "Заново", "RESTART")
            self.btn_win_menu = Button(WIDTH - 200, 190, 150, 40, "Меню", "MENU_FROM_WIN")
            self.btn_copy = None
        
        self.graph_logical_points = []
        self.ghost_points = [] 
        self.ghost_crash_pos = None 
        self.hit_events = [] 
        self.total_graph_length = 0.0
        self.anim_distance = 0.0 
        self.game_status = "INPUT" 
        self.message = ""
        self.attempts = 0
        self.last_function = ""
        self.pending_impact = None
        self.turret_radius = 0.7
        self.state = "LEVEL"

    def draw_grid(self):
        self.screen.fill(BG_COLOR)
        min_lx, max_ly = self.to_logical(0, 0)
        max_lx, min_ly = self.to_logical(WIDTH, HEIGHT)
        
        grid_step = math.pi if self.pi_mode else 1
        label_step = math.pi if self.pi_mode else 5
        
        start_x = math.floor(min_lx / grid_step) * grid_step
        end_x = math.ceil(max_lx / grid_step) * grid_step
        start_y = math.floor(min_ly / grid_step) * grid_step
        end_y = math.ceil(max_ly / grid_step) * grid_step

        x = start_x
        while x <= end_x:
            sx, _ = self.to_screen(x, 0)
            is_zero = abs(x) < 0.001
            color, thick = (AXIS_COLOR, 2) if is_zero else (GRID_COLOR, 1)
            pygame.draw.line(self.screen, color, (sx, 0), (sx, HEIGHT), thick)
            if not is_zero and abs(x % label_step) < 0.001:
                label_txt = f"{int(round(x/math.pi))}\u03C0" if self.pi_mode else str(int(round(x)))
                if label_txt == "1\u03C0": label_txt = "\u03C0"
                if label_txt == "-1\u03C0": label_txt = "-\u03C0"
                txt = axis_font.render(label_txt, True, TEXT_COLOR)
                _, sy_zero = self.to_screen(0, 0)
                self.screen.blit(txt, (sx + 5, sy_zero + 5))
            x += grid_step

        y = start_y
        while y <= end_y:
            _, sy = self.to_screen(0, y)
            is_zero = abs(y) < 0.001
            color, thick = (AXIS_COLOR, 2) if is_zero else (GRID_COLOR, 1)
            pygame.draw.line(self.screen, color, (0, sy), (WIDTH, sy), thick)
            if not is_zero and abs(y % label_step) < 0.001:
                label_txt = f"{int(round(y/math.pi))}\u03C0" if self.pi_mode else str(int(round(y)))
                if label_txt == "1\u03C0": label_txt = "\u03C0"
                if label_txt == "-1\u03C0": label_txt = "-\u03C0"
                txt = axis_font.render(label_txt, True, TEXT_COLOR)
                sx_zero, _ = self.to_screen(0, 0)
                self.screen.blit(txt, (sx_zero + 5, sy + 5))
            y += grid_step
            
        zx, zy = self.to_screen(0, 0)
        self.screen.blit(axis_font.render("0", True, TEXT_COLOR), (zx + 5, zy + 5))
        
        border_sx1, border_sy1 = self.to_screen(-MAP_W, MAP_H)
        border_sx2, border_sy2 = self.to_screen(MAP_W, -MAP_H)
        pygame.draw.rect(self.screen, (120, 120, 130), (border_sx1, border_sy1, border_sx2 - border_sx1, border_sy2 - border_sy1), max(3, int(6*self.zoom)))

    def draw_obstacles(self):
        if not self.obstacles: return
        obs_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        obs_surf.fill((0,0,0,0))
        
        for obs in self.obstacles:
            if isinstance(obs, CircleObstacle):
                cx, cy = self.to_screen(obs.cx, obs.cy)
                r = int(obs.r * PPU_BASE * self.zoom)
                pygame.draw.circle(obs_surf, obs.color, (cx, cy), r)
            elif isinstance(obs, SegmentObstacle):
                p1 = self.to_screen(obs.x1, obs.y1)
                p2 = self.to_screen(obs.x2, obs.y2)
                t = max(1, int(obs.thickness * PPU_BASE * self.zoom))
                pygame.draw.line(obs_surf, obs.color, p1, p2, t)
                pygame.draw.circle(obs_surf, obs.color, p1, t//2)
                pygame.draw.circle(obs_surf, obs.color, p2, t//2)
                
        for obs in self.obstacles:
            if obs.destructible and obs.holes:
                for hx, hy, hr in obs.holes:
                    cx, cy = self.to_screen(hx, hy)
                    r = int(hr * PPU_BASE * self.zoom)
                    if r > 0:
                        hole_surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                        hole_surf.fill((0,0,0,0))
                        pygame.draw.circle(hole_surf, (255, 255, 255, 255), (r, r), r)
                        obs_surf.blit(hole_surf, (cx - r, cy - r), special_flags=pygame.BLEND_RGBA_SUB)
                        
        self.screen.blit(obs_surf, (0, 0))

    def line_intersection(self, p1, p2, p3, p4):
        den = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0])
        if den == 0: return None
        t = ((p1[0] - p3[0]) * (p3[1] - p4[1]) - (p1[1] - p3[1]) * (p3[0] - p4[0])) / den
        u = -((p1[0] - p2[0]) * (p1[1] - p3[1]) - (p1[1] - p2[1]) * (p1[0] - p3[0])) / den
        if 0 <= t <= 1 and 0 <= u <= 1:
            return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))
        return None

    def calculate_graph(self):
        if self.is_tutorial:
            formula = self.eval_template
            for p_name, tb in zip(self.params, self.textboxes):
                val = tb.text.replace("^", "**") if tb.text else "0"
                formula = formula.replace(f"{{{p_name}}}", val)
            self.last_function = self.display_template
            for p_name, tb in zip(self.params, self.textboxes):
                self.last_function = self.last_function.replace(p_name, tb.text if tb.text else "0")
        else:
            formula = self.textboxes[0].text.replace("^", "**")
            self.last_function = self.textboxes[0].text
            
        step_size = self.slider.get_value()
        
        if step_size <= 0.001:
            msg_surf = title_font.render("Идет просчет, подождите...", True, (100, 100, 200))
            self.screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH//2, HEIGHT//2 - 100)))
            pygame.display.flip() 

        if self.graph_logical_points and self.game_status == "INPUT":
            self.ghost_points = list(self.graph_logical_points)
            if self.pending_impact and self.pending_impact.get('type') in ['wall', 'obstacle', 'angle']:
                 self.ghost_crash_pos = self.graph_logical_points[-1]
            else:
                 self.ghost_crash_pos = None

        self.graph_logical_points.clear()
        self.hit_events.clear()
        self.anim_distance = 0.0
        self.total_graph_length = 0.0
        self.pending_impact = None
        targets_hit_now = set()
        str_targets_hit_now = set()
        
        try:
            MATH_ENV['x'] = 0
            y0 = eval(formula, {"__builtins__": {}}, MATH_ENV)
        except Exception:
            self.game_status = "ERROR"
            self.message = "Ошибка: Функция введена некорректно!"
            return

        steps_count = int((MAP_W * 2.5) / step_size)
        prev_x, prev_y = self.turret_pos
        
        for step in range(steps_count): 
            local_x = step * step_size * self.x_dir
            MATH_ENV['x'] = local_x
            try:
                local_y = eval(formula, {"__builtins__": {}}, MATH_ENV)
                global_x = self.turret_pos[0] + local_x
                global_y = self.turret_pos[1] + (local_y - y0)
                
                dist = math.hypot(global_x - prev_x, global_y - prev_y)
                sub_steps = max(1, int(dist / 0.2)) 
                collision_found = False
                
                for i in range(1, sub_steps + 1):
                    ix = prev_x + (global_x - prev_x) * (i / sub_steps)
                    iy = prev_y + (global_y - prev_y) * (i / sub_steps)
                    
                    if self.max_angle is not None and len(self.graph_logical_points) > 0:
                        last_px, last_py = self.graph_logical_points[-1]
                        if ix != last_px:
                            dx = abs(ix - last_px)
                            dy = abs(iy - last_py)
                            angle_deg = math.degrees(math.atan2(dy, dx))
                            if angle_deg > self.max_angle + 1e-4:
                                self.graph_logical_points.append((ix, iy))
                                self.pending_impact = {'type': 'angle'}
                                collision_found = True
                                break

                    if abs(ix) >= MAP_W or abs(iy) >= MAP_H:
                        ix = max(-MAP_W, min(MAP_W, ix))
                        iy = max(-MAP_H, min(MAP_H, iy))
                        self.graph_logical_points.append((ix, iy))
                        self.pending_impact = {'type': 'wall'}
                        collision_found = True
                        break
                        
                    for obs in self.obstacles:
                        if obs.collide(ix, iy):
                            self.graph_logical_points.append((ix, iy))
                            self.pending_impact = {'type': 'obstacle', 'obs': obs, 'pos': (ix, iy)}
                            collision_found = True
                            break
                    if collision_found: break
                    
                    for tgt_idx, tgt in enumerate(self.targets):
                        if not tgt['hit'] and tgt_idx not in targets_hit_now:
                            if math.hypot(ix - tgt['pos'][0], iy - tgt['pos'][1]) <= tgt['radius']:
                                targets_hit_now.add(tgt_idx)
                                self.hit_events.append({'x_dist': abs(ix - self.turret_pos[0]), 'tgt_idx': tgt_idx, 'type': 'circle'})
                                
                    if len(self.graph_logical_points) > 0:
                        last_pt = self.graph_logical_points[-1]
                        for st_idx, st in enumerate(self.string_targets):
                            if not st['hit'] and st_idx not in str_targets_hit_now:
                                intersect = self.line_intersection(last_pt, (ix, iy), st['p1'], st['p2'])
                                if intersect:
                                    str_targets_hit_now.add(st_idx)
                                    self.hit_events.append({'x_dist': abs(intersect[0] - self.turret_pos[0]), 'tgt_idx': st_idx, 'type': 'string'})

                if collision_found: break 
                self.graph_logical_points.append((global_x, global_y))
                prev_x, prev_y = global_x, global_y
                
            except Exception: break 
                
        if len(self.graph_logical_points) < 2:
            self.game_status = "ERROR"
            self.message = "Ошибка: Невозможно построить кривую"
            return
            
        self.game_status = "SHOOTING"
        self.message = ""
        self.attempts += 1
        
        for i in range(1, len(self.graph_logical_points)):
            p1 = self.graph_logical_points[i-1]
            p2 = self.graph_logical_points[i]
            self.total_graph_length += abs(p2[0]-p1[0]) 
            
        p1, p2 = self.graph_logical_points[0], self.graph_logical_points[1]
        self.turret_angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])

    def get_drawn_points(self):
        if not self.graph_logical_points: return []
        drawn = [self.to_screen(*self.graph_logical_points[0])]
        accumulated = 0.0
        for i in range(1, len(self.graph_logical_points)):
            p1 = self.graph_logical_points[i-1]
            p2 = self.graph_logical_points[i]
            dist = abs(p2[0]-p1[0]) 
            
            if accumulated + dist <= self.anim_distance:
                drawn.append(self.to_screen(*p2))
                accumulated += dist
            else:
                remaining = self.anim_distance - accumulated
                ratio = remaining / dist if dist > 0 else 0
                lx = p1[0] + (p2[0]-p1[0]) * ratio
                ly = p1[1] + (p2[1]-p1[1]) * ratio
                drawn.append(self.to_screen(lx, ly))
                break
        return drawn

    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            mouse_pos = pygame.mouse.get_pos()
            events = pygame.event.get()
            
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

                if self.state == "LEVEL":
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 2: 
                            self.is_panning = True; self.pan_start = mouse_pos
                        elif event.button == 4:
                            self.zoom = min(5.0, self.zoom * 1.1); self.clamp_camera()
                        elif event.button == 5:
                            self.zoom = max(0.5, self.zoom / 1.1); self.clamp_camera()
                    elif event.type == pygame.MOUSEBUTTONUP:
                        if event.button == 2: self.is_panning = False
                    elif event.type == pygame.MOUSEMOTION:
                        if self.is_panning:
                            dx = mouse_pos[0] - self.pan_start[0]
                            dy = mouse_pos[1] - self.pan_start[1]
                            self.cam_x += dx; self.cam_y += dy
                            self.clamp_camera(); self.pan_start = mouse_pos

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == "MAIN_MENU": 
                        for btn in self.main_menu_btns:
                            if btn.rect.collidepoint(mouse_pos):
                                if btn.action == "QUIT": pygame.quit(); sys.exit()
                                else: self.state = btn.action
                    elif self.state == "TUTORIAL_MENU": 
                        for btn in self.tutorial_menu_btns:
                            if btn.rect.collidepoint(mouse_pos):
                                if btn.action == "MAIN_MENU": self.state = "MAIN_MENU"
                                elif btn.action == "LOAD_TUTORIAL": self.load_level(btn.param, True)
                    elif self.state == "LEVELS_MENU": 
                        for btn in self.levels_menu_btns:
                            if btn.rect.collidepoint(mouse_pos):
                                if btn.action == "MAIN_MENU": self.state = "MAIN_MENU"
                                elif btn.action == "LOAD_STANDARD": self.load_level(btn.param, False)
                    elif self.state == "LEVEL":
                        if self.game_status == "WIN_POPUP":
                            btns_to_check = [self.btn_restart, self.btn_win_menu]
                            if self.btn_copy: btns_to_check.append(self.btn_copy)
                            for btn in btns_to_check:
                                if btn.rect.collidepoint(mouse_pos):
                                    if btn.action == "RESTART": self.load_level(self.current_level, self.is_tutorial)
                                    elif btn.action == "MENU_FROM_WIN": self.state = "TUTORIAL_MENU" if self.is_tutorial else "LEVELS_MENU"
                                    elif btn.action == "COPY_FUNC": pygame.scrap.put_text(self.last_function)
                        else:
                            if self.btn_back.rect.collidepoint(mouse_pos): 
                                self.state = "TUTORIAL_MENU" if self.is_tutorial else "LEVELS_MENU"
                            if self.btn_pi.rect.collidepoint(mouse_pos): self.pi_mode = not self.pi_mode
                            if self.btn_dir.rect.collidepoint(mouse_pos):
                                self.x_dir *= -1
                                self.btn_dir.text = "Направление: X \u2192" if self.x_dir == 1 else "Направление: \u2190 X"
                            
                            for i, tb in enumerate(self.textboxes):
                                if tb.rect.collidepoint(mouse_pos):
                                    for t in self.textboxes: t.active = False
                                    tb.active = True

                if self.state == "MAIN_MENU": self.slider.handle_event(event)
                
                if self.state == "LEVEL" and self.game_status in ["INPUT", "ERROR"]:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_TAB:
                            active_idx = next((i for i, tb in enumerate(self.textboxes) if tb.active), 0)
                            self.textboxes[active_idx].active = False
                            self.textboxes[(active_idx + 1) % len(self.textboxes)].active = True
                        elif event.key == pygame.K_RETURN:
                            ready = all(tb.text.strip() != "" for tb in self.textboxes)
                            if ready: self.calculate_graph()
                            else: self.message = "Заполните все параметры!"
                        else:
                            active_idx = next((i for i, tb in enumerate(self.textboxes) if tb.active), -1)
                            if active_idx != -1:
                                tb = self.textboxes[active_idx]
                                switched = False
                                if event.key == pygame.K_LEFT and tb.cursor_idx == 0:
                                    tb.active = False
                                    prev_tb = self.textboxes[(active_idx - 1) % len(self.textboxes)]
                                    prev_tb.active = True
                                    prev_tb.cursor_idx = len(prev_tb.text)
                                    switched = True
                                elif event.key == pygame.K_RIGHT and tb.cursor_idx == len(tb.text):
                                    tb.active = False
                                    next_tb = self.textboxes[(active_idx + 1) % len(self.textboxes)]
                                    next_tb.active = True
                                    next_tb.cursor_idx = 0
                                    switched = True
                                
                                if not switched:
                                    tb.handle_event(event)

            self.draw_grid()

            if self.state == "MAIN_MENU":
                title_surf = title_font.render("GraphGame", True, TEXT_COLOR)
                self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 180)))
                for btn in self.main_menu_btns:
                    btn.update(mouse_pos); btn.draw(self.screen)
                self.slider.draw(self.screen)

            elif self.state == "TUTORIAL_MENU":
                title_surf = title_font.render("Обучение", True, TEXT_COLOR)
                self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 150)))
                for btn in self.tutorial_menu_btns:
                    btn.update(mouse_pos); btn.draw(self.screen)

            elif self.state == "LEVELS_MENU":
                title_surf = title_font.render("Обычные уровни", True, TEXT_COLOR)
                self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 150)))
                for btn in self.levels_menu_btns:
                    btn.update(mouse_pos); btn.draw(self.screen)

            elif self.state == "LEVEL":
                if self.ghost_points:
                    ghost_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    ghost_surf.fill((0,0,0,0))
                    g_screen_points = [self.to_screen(x, y) for x, y in self.ghost_points]
                    if len(g_screen_points) > 1:
                        pygame.draw.lines(ghost_surf, GHOST_COLOR, False, g_screen_points, max(2, int(3*self.zoom)))
                    if self.ghost_crash_pos:
                        cx, cy = self.to_screen(*self.ghost_crash_pos)
                        cr = max(3, int(6*self.zoom))
                        pygame.draw.circle(ghost_surf, (CRASH_COLOR[0], CRASH_COLOR[1], CRASH_COLOR[2], 150), (cx, cy), cr)
                    self.screen.blit(ghost_surf, (0,0))

                self.draw_obstacles()
                
                if self.game_status != "WIN_POPUP":
                    self.btn_back.update(mouse_pos); self.btn_back.draw(self.screen)
                    self.btn_pi.update(mouse_pos); self.btn_pi.draw(self.screen)
                    self.btn_dir.update(mouse_pos); self.btn_dir.draw(self.screen)
                    
                    turns_surf = ui_font.render(f"Ходы: {self.attempts}", True, TEXT_COLOR)
                    self.screen.blit(turns_surf, (270, 25))

                    if self.max_angle is not None:
                        ang_txt = f"Макс. угол: {self.max_angle}\u00B0"
                        curr_ang = 0.0
                        drawn_pts = self.get_drawn_points()
                        if self.game_status == "SHOOTING" and len(drawn_pts) > 1:
                            l_p1 = self.to_logical(*drawn_pts[-2])
                            l_p2 = self.to_logical(*drawn_pts[-1])
                            if l_p1[0] != l_p2[0]:
                                dx = abs(l_p2[0] - l_p1[0])
                                dy = abs(l_p2[1] - l_p1[1])
                                curr_ang = math.degrees(math.atan2(dy, dx))
                        ang_val_txt = f" | Текущий: {int(curr_ang)}\u00B0" if self.game_status == "SHOOTING" else ""
                        color_ang = (200, 50, 50) if curr_ang > self.max_angle + 1e-4 else TEXT_COLOR
                        ang_surf = ui_font.render(ang_txt + ang_val_txt, True, color_ang)
                        self.screen.blit(ang_surf, (WIDTH // 2 - ang_surf.get_width()//2, 25))

                for tgt in self.targets:
                    tx, ty = self.to_screen(*tgt['pos'])
                    tr = int(tgt['radius'] * PPU_BASE * self.zoom)
                    if tgt['hit']:
                        hit_surf = pygame.Surface((tr*2, tr*2), pygame.SRCALPHA)
                        pygame.draw.circle(hit_surf, (220, 50, 50, 80), (tr, tr), tr)
                        pygame.draw.circle(hit_surf, (255, 255, 255, 120), (tr, tr), int(tr * 0.7), max(1, int(2*self.zoom)))
                        pygame.draw.circle(hit_surf, (255, 255, 255, 120), (tr, tr), int(tr * 0.3), max(1, int(2*self.zoom)))
                        self.screen.blit(hit_surf, (tx - tr, ty - tr))
                    else:
                        pygame.draw.circle(self.screen, RED_TARGET, (tx, ty), tr)
                        pygame.draw.circle(self.screen, (255, 255, 255), (tx, ty), int(tr * 0.7), max(1, int(2*self.zoom)))
                        pygame.draw.circle(self.screen, (255, 255, 255), (tx, ty), int(tr * 0.3), max(1, int(2*self.zoom)))

                for st in self.string_targets:
                    p1 = self.to_screen(*st['p1'])
                    p2 = self.to_screen(*st['p2'])
                    t = max(1, int(0.2 * PPU_BASE * self.zoom)) 
                    c = (220, 50, 50, 80) if st['hit'] else RED_TARGET
                    if st['hit']:
                        hit_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        hit_surf.fill((0,0,0,0))
                        pygame.draw.line(hit_surf, c, p1, p2, t)
                        self.screen.blit(hit_surf, (0,0))
                    else: pygame.draw.line(self.screen, c, p1, p2, t)

                tur_x, tur_y = self.to_screen(*self.turret_pos)
                tur_r = int(self.turret_radius * PPU_BASE * self.zoom)
                display_angle = self.turret_angle if self.game_status != "INPUT" else (0 if self.x_dir == 1 else math.pi)
                end_x = tur_x + math.cos(display_angle) * (tur_r + 15 * self.zoom)
                end_y = tur_y - math.sin(display_angle) * (tur_r + 15 * self.zoom)
                pygame.draw.line(self.screen, (30, 30, 30), (tur_x, tur_y), (end_x, end_y), max(2, int(6*self.zoom)))
                pygame.draw.circle(self.screen, BLUE_TURRET, (tur_x, tur_y), tur_r)

                if self.game_status == "SHOOTING":
                    speed_x_per_sec = 25.0 
                    self.anim_distance += (speed_x_per_sec * dt / 1000.0)
                    drawn_points = self.get_drawn_points()
                    
                    if len(drawn_points) > 1:
                        pygame.draw.lines(self.screen, GRAPH_COLOR, False, drawn_points, max(2, int(3*self.zoom)))
                    
                    events_to_remove = []
                    for event in self.hit_events:
                        if self.anim_distance >= event['x_dist']:
                            tgt_idx = event['tgt_idx']
                            t_type = event['type']
                            target_list = self.targets if t_type == 'circle' else self.string_targets
                            if not target_list[tgt_idx]['hit']:
                                target_list[tgt_idx]['hit'] = True
                                all_hit = all(t['hit'] for t in self.targets) and all(st['hit'] for st in self.string_targets)
                                if all_hit: self.game_status = "WIN_POPUP"
                                else:
                                    rem = sum(1 for t in self.targets if not t['hit']) + sum(1 for st in self.string_targets if not st['hit'])
                                    self.message = f"Мишень сбита! Осталось: {rem}"
                            events_to_remove.append(event)
                            
                    for e in events_to_remove: self.hit_events.remove(e)
                    
                    if self.game_status == "SHOOTING" and self.anim_distance >= self.total_graph_length:
                        if self.pending_impact:
                            impact_type = self.pending_impact['type']
                            if impact_type == 'obstacle':
                                obs = self.pending_impact['obs']
                                pos = self.pending_impact['pos']
                                if obs.destructible:
                                    obs.add_hole(pos[0], pos[1], 0.5) 
                                    self.game_status = "INPUT"
                                    self.message = "Преграда пробита!"
                                else:
                                    self.game_status = "INPUT"
                                    self.message = "График разбился о синюю преграду!"
                            elif impact_type == 'wall':
                                self.game_status = "INPUT"
                                self.message = "График столкнулся с границей."
                            elif impact_type == 'angle':
                                self.game_status = "INPUT"
                                self.message = "График оборвался: превышен максимальный угол наклона!"
                        else:
                            self.game_status = "INPUT" 
                            self.message = "Промах! График закончился."
                            
                        if self.game_status == "INPUT":
                            self.ghost_points = list(self.graph_logical_points)
                            if self.pending_impact and self.pending_impact.get('type') in ['wall', 'obstacle', 'angle']:
                                self.ghost_crash_pos = self.graph_logical_points[-1]
                            else:
                                self.ghost_crash_pos = None

                elif self.game_status == "WIN_POPUP":
                    drawn_points = self.get_drawn_points()
                    if len(drawn_points) > 1:
                        pygame.draw.lines(self.screen, GRAPH_COLOR, False, drawn_points, max(2, int(3*self.zoom)))
                    
                    popup_surf = pygame.Surface((self.popup_rect.width, self.popup_rect.height), pygame.SRCALPHA)
                    pygame.draw.rect(popup_surf, UI_WIN_BG, popup_surf.get_rect(), border_radius=15)
                    pygame.draw.rect(popup_surf, (150, 150, 160, 255), popup_surf.get_rect(), width=3, border_radius=15)
                    self.screen.blit(popup_surf, self.popup_rect)
                    
                    win_text = title_font.render("Победа!", True, (30, 150, 50))
                    func_text = ui_font.render(f"y = {self.last_function}", True, TEXT_COLOR)
                    if func_text.get_width() > self.popup_rect.width - 20:
                        func_text = pygame.transform.scale(func_text, (self.popup_rect.width - 40, func_text.get_height()))
                    stats_text = ui_font.render(f"Ходов: {self.attempts}", True, TEXT_COLOR)
                    
                    self.screen.blit(win_text, win_text.get_rect(center=(self.popup_rect.centerx, self.popup_rect.y + 50)))
                    self.screen.blit(func_text, func_text.get_rect(center=(self.popup_rect.centerx, self.popup_rect.y + 110)))
                    self.screen.blit(stats_text, stats_text.get_rect(center=(self.popup_rect.centerx, self.popup_rect.y + 150)))
                    
                    self.btn_restart.update(mouse_pos); self.btn_restart.draw(self.screen)
                    self.btn_win_menu.update(mouse_pos); self.btn_win_menu.draw(self.screen)
                    if self.btn_copy:
                        self.btn_copy.update(mouse_pos); self.btn_copy.draw(self.screen)

                if self.game_status != "WIN_POPUP":
                    if self.is_tutorial:
                        template_surf = title_font.render("y = " + self.display_template, True, TEXT_COLOR)
                        self.screen.blit(template_surf, template_surf.get_rect(center=(WIDTH//2, HEIGHT - 150)))
                        
                        spacing = 20
                        total_width = sum(tb.rect.width for tb in self.textboxes) + spacing * (len(self.textboxes) - 1)
                        current_x = WIDTH // 2 - total_width // 2
                        
                        for tb in self.textboxes:
                            tb.rect.x = current_x
                            tb.draw(self.screen, dt)
                            current_x += tb.rect.width + spacing
                    else:
                        self.textboxes[0].rect.x = WIDTH // 2 - self.textboxes[0].rect.width // 2
                        self.textboxes[0].draw(self.screen, dt)

                if self.message and self.game_status != "WIN_POPUP":
                    msg_surf = ui_font.render(self.message, True, (200, 40, 40))
                    msg_y = self.textboxes[0].rect.y - 40 if not self.is_tutorial else HEIGHT - 180
                    self.screen.blit(msg_surf, (WIDTH // 2 - msg_surf.get_width() // 2, msg_y))

            pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    game.run()