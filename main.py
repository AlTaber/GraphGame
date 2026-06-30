import pygame
import sys
import math

# --- Настройки ---
WIDTH, HEIGHT = 1600, 900
FPS = 120
PPU_BASE = 25  
MAP_W, MAP_H = 32, 18 

# Цвета
BG_COLOR = (250, 250, 250)
GRID_COLOR = (230, 230, 235)
AXIS_COLOR = (150, 150, 160)
TEXT_COLOR = (40, 40, 40)
BLUE_TURRET = (50, 100, 200)
RED_TARGET = (220, 50, 50)
GRAPH_COLOR = (220, 40, 40)
UI_BG = (240, 240, 245)

MATH_ENV = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "sqrt": math.sqrt, "abs": abs, "pi": math.pi, "e": math.e
}

pygame.init()

title_font = pygame.font.SysFont("segoeui", 72, bold=True)
btn_font = pygame.font.SysFont("segoeui", 28)
ui_font = pygame.font.SysFont("segoeui", 24)
axis_font = pygame.font.SysFont("segoeui", 16)
math_font = pygame.font.SysFont("consolas", 32)
math_font_bold = pygame.font.SysFont("consolas", 32, bold=True)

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
        
    def get_value(self):
        return self.values[self.index]
        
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
    def __init__(self, y_pos):
        self.y_pos = y_pos
        self.text = ""
        self.active = True
        self.cursor_idx = 0
        self.cursor_timer = 0
        self.cursor_visible = True
        self.limit = 45
        self.rect = pygame.Rect(0, y_pos, 300, 60)

    def handle_event(self, event):
        if not self.active: return
        if event.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            if mods & pygame.KMOD_CTRL:
                if event.key == pygame.K_c: pygame.scrap.put_text(self.text)
                elif event.key == pygame.K_v:
                    clip_text = pygame.scrap.get_text()
                    if clip_text:
                        clip_text = clip_text.strip('\x00\r\n')
                        free_space = self.limit - len(self.text)
                        to_insert = clip_text[:free_space]
                        self.text = self.text[:self.cursor_idx] + to_insert + self.text[self.cursor_idx:]
                        self.cursor_idx += len(to_insert)
                return
            if event.key == pygame.K_LEFT:
                self.cursor_idx = max(0, self.cursor_idx - 1); self.cursor_visible = True
            elif event.key == pygame.K_RIGHT:
                self.cursor_idx = min(len(self.text), self.cursor_idx + 1); self.cursor_visible = True
            elif event.key == pygame.K_BACKSPACE:
                if self.cursor_idx > 0:
                    self.text = self.text[:self.cursor_idx-1] + self.text[self.cursor_idx:]
                    self.cursor_idx -= 1
            elif event.key == pygame.K_DELETE:
                if self.cursor_idx < len(self.text):
                    self.text = self.text[:self.cursor_idx] + self.text[self.cursor_idx+1:]
            elif event.key != pygame.K_RETURN and event.unicode:
                if len(self.text) < self.limit:
                    self.text = self.text[:self.cursor_idx] + event.unicode + self.text[self.cursor_idx:]
                    self.cursor_idx += 1

    def draw(self, surface, dt):
        self.cursor_timer += dt
        if self.cursor_timer >= 500:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
        prefix_surf = math_font_bold.render("y = ", True, (20, 20, 20))
        text_surf = math_font.render(self.text if self.text else "sin(x)", True, TEXT_COLOR if self.text else (180,180,180))
        content_width = prefix_surf.get_width() + text_surf.get_width()
        self.rect.width = max(450, content_width + 60)
        self.rect.x = WIDTH // 2 - self.rect.width // 2
        pygame.draw.rect(surface, (255, 255, 255), self.rect, border_radius=8)
        color_border = (100, 100, 200) if self.active else (180, 180, 190)
        pygame.draw.rect(surface, color_border, self.rect, width=2, border_radius=8)
        start_x = self.rect.x + 20
        surface.blit(prefix_surf, (start_x, self.rect.y + 15))
        surface.blit(text_surf, (start_x + prefix_surf.get_width(), self.rect.y + 15))
        if self.active and self.cursor_visible:
            text_before_cursor = self.text[:self.cursor_idx]
            cursor_offset = math_font.render(text_before_cursor, True, (0,0,0)).get_width()
            cursor_x = start_x + prefix_surf.get_width() + cursor_offset
            pygame.draw.line(surface, TEXT_COLOR, (cursor_x, self.rect.y + 12), (cursor_x, self.rect.y + 45), 2)

class Obstacle:
    def __init__(self, color, destructible):
        self.color = color
        self.destructible = destructible
        self.holes = []

    def add_hole(self, x, y, r=0.5):
        if self.destructible:
            self.holes.append((x, y, r))

    def in_hole(self, x, y):
        for hx, hy, hr in self.holes:
            if (x - hx)**2 + (y - hy)**2 <= hr**2:
                return True
        return False

    def collide(self, x, y):
        return False

class CircleObstacle(Obstacle):
    def __init__(self, cx, cy, r, color, destructible):
        super().__init__(color, destructible)
        self.cx, self.cy, self.r = cx, cy, r
        
    def collide(self, x, y):
        if (x - self.cx)**2 + (y - self.cy)**2 <= self.r**2:
            return not self.in_hole(x, y)
        return False

class SegmentObstacle(Obstacle):
    def __init__(self, x1, y1, x2, y2, thickness, color, destructible):
        super().__init__(color, destructible)
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2
        self.thickness = thickness
        
    def collide(self, x, y):
        l2 = (self.x2 - self.x1)**2 + (self.y2 - self.y1)**2
        if l2 == 0: 
            dist = math.hypot(x - self.x1, y - self.y1)
        else:
            t = max(0, min(1, ((x - self.x1)*(self.x2 - self.x1) + (y - self.y1)*(self.y2 - self.y1)) / l2))
            px, py = self.x1 + t*(self.x2 - self.x1), self.y1 + t*(self.y2 - self.y1)
            dist = math.hypot(x - px, y - py)
        if dist <= self.thickness / 2:
            return not self.in_hole(x, y)
        return False

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("GraphGame")
        self.clock = pygame.time.Clock()
        self.state = "MAIN_MENU" 
        
        self.cam_x = 0; self.cam_y = 0; self.zoom = 1.0
        self.is_panning = False; self.pan_start = (0, 0)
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
        center_x = WIDTH // 2 - 175
        self.main_menu_btns = [
            Button(center_x, 300, 350, 60, "Пак уровней", "LEVELS_MENU"),
            Button(center_x, 380, 350, 60, "Выход", "QUIT")
        ]
        self.slider = Slider(WIDTH//2 - 200, 500, 400)
        self.levels_menu_btns = [
            Button(center_x, 250, 350, 60, "Уровень 1: Основы", "LOAD_LEVEL", 1),
            Button(center_x, 330, 350, 60, "Уровень 2: 5 Мишеней", "LOAD_LEVEL", 2),
            Button(center_x, 410, 350, 60, "Уровень 3: Преграды", "LOAD_LEVEL", 3),
            Button(center_x, 490, 350, 60, "Назад", "MAIN_MENU")
        ]

    def load_level(self, level_num):
        self.current_level = level_num
        self.cam_x, self.cam_y, self.zoom = 0, 0, 1.0 
        self.turret_angle = 0.0
        self.x_dir = 1 
        
        self.textbox = AdvancedTextBox(HEIGHT - 90)
        self.btn_back = Button(20, 20, 150, 40, "Меню", "LEVELS_MENU")
        self.btn_pi = Button(190, 20, 60, 40, "\u03C0", "TOGGLE_PI") 
        self.btn_dir = Button(WIDTH - 220, HEIGHT - 85, 200, 50, "Направление: X \u2192", "TOGGLE_DIR")
        
        self.popup_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 150, 500, 300)
        self.btn_restart = Button(WIDTH//2 - 230, HEIGHT//2 + 50, 140, 50, "Заново", "RESTART")
        self.btn_copy = Button(WIDTH//2 - 70, HEIGHT//2 + 50, 180, 50, "Скопировать", "COPY_FUNC")
        self.btn_win_menu = Button(WIDTH//2 + 130, HEIGHT//2 + 50, 110, 50, "В меню", "LEVELS_MENU")
        
        self.graph_logical_points = []
        self.hit_events = [] # Регистрация попаданий по мишеням во время полета
        self.total_graph_length = 0.0
        self.anim_distance = 0.0 
        self.game_status = "INPUT" 
        self.message = ""
        self.attempts = 0
        self.last_function = ""
        self.pending_impact = None
        
        self.turret_radius = 0.7
        self.obstacles = []
        
        if level_num == 1:
            self.turret_pos = (-20, -10)
            self.targets = [{'pos': (15, 8), 'radius': 1.0, 'hit': False}]
            
        elif level_num == 2:
            self.turret_pos = (-28, 14)
            self.targets = [
                {'pos': (10, 10), 'radius': 1.0, 'hit': False},
                {'pos': (25, -2), 'radius': 1.0, 'hit': False},
                {'pos': (15, -12), 'radius': 1.0, 'hit': False},
                {'pos': (-10, -5), 'radius': 1.0, 'hit': False},
                {'pos': (0, 5), 'radius': 1.0, 'hit': False}
            ]
            
        elif level_num == 3:
            self.turret_pos = (-25, -5)
            self.targets = [{'pos': (22, 10), 'radius': 1.0, 'hit': False}]
            c_black = (40, 40, 40) 
            c_blue = (50, 80, 180)  
            self.obstacles = [
                CircleObstacle(-5, 0, 4, c_black, True),
                CircleObstacle(10, -8, 3.5, c_blue, False),
                SegmentObstacle(-15, 12, 0, 12, 2.0, c_black, True),
                SegmentObstacle(8, 2, 8, 15, 1.5, c_blue, False)
            ]
            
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

    def calculate_graph(self):
        formula = self.textbox.text.replace("^", "**")
        step_size = self.slider.get_value()
        
        if step_size <= 0.001:
            msg_surf = title_font.render("Идет просчет, подождите...", True, (100, 100, 200))
            self.screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH//2, HEIGHT//2 - 100)))
            pygame.display.flip() 

        self.graph_logical_points.clear()
        self.hit_events.clear()
        self.anim_distance = 0.0
        self.total_graph_length = 0.0
        self.pending_impact = None
        targets_hit_now = set()
        
        try:
            MATH_ENV['x'] = 0
            y0 = eval(formula, {"__builtins__": {}}, MATH_ENV)
        except Exception:
            self.game_status = "ERROR"
            self.message = "Ошибка: Функция не определена в x=0"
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
                    
                    # Проверка мишеней: график проходит насквозь, но записывает событие попадания!
                    for tgt_idx, tgt in enumerate(self.targets):
                        if not tgt['hit'] and tgt_idx not in targets_hit_now:
                            if math.hypot(ix - tgt['pos'][0], iy - tgt['pos'][1]) <= tgt['radius']:
                                targets_hit_now.add(tgt_idx)
                                self.hit_events.append({
                                    'x_dist': abs(ix - self.turret_pos[0]),
                                    'tgt_idx': tgt_idx
                                })
                
                if collision_found:
                    break 
                    
                self.graph_logical_points.append((global_x, global_y))
                prev_x, prev_y = global_x, global_y
                
            except Exception:
                break 
                
        if len(self.graph_logical_points) < 2:
            self.game_status = "ERROR"
            self.message = "Ошибка: Невозможно построить кривую"
            return
            
        self.game_status = "SHOOTING"
        self.message = ""
        self.attempts += 1
        self.last_function = self.textbox.text
        
        # Дистанция анимации теперь считается исключительно по оси X!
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
            dist = abs(p2[0]-p1[0]) # Анимация зависит только от длины по X
            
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
                            self.is_panning = True
                            self.pan_start = mouse_pos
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
                    elif self.state == "LEVELS_MENU": 
                        for btn in self.levels_menu_btns:
                            if btn.rect.collidepoint(mouse_pos):
                                if btn.action == "MAIN_MENU": self.state = "MAIN_MENU"
                                elif btn.action == "LOAD_LEVEL": self.load_level(btn.param)
                    elif self.state == "LEVEL":
                        if self.game_status == "WIN_POPUP":
                            for btn in [self.btn_restart, self.btn_copy, self.btn_win_menu]:
                                if btn.rect.collidepoint(mouse_pos):
                                    if btn.action == "RESTART": self.load_level(self.current_level)
                                    elif btn.action == "LEVELS_MENU": self.state = "LEVELS_MENU"
                                    elif btn.action == "COPY_FUNC": pygame.scrap.put_text(self.last_function)
                        else:
                            if self.btn_back.rect.collidepoint(mouse_pos): self.state = "LEVELS_MENU"
                            if self.btn_pi.rect.collidepoint(mouse_pos): self.pi_mode = not self.pi_mode
                            if self.btn_dir.rect.collidepoint(mouse_pos):
                                self.x_dir *= -1
                                self.btn_dir.text = "Направление: X \u2192" if self.x_dir == 1 else "Направление: \u2190 X"

                if self.state == "MAIN_MENU":
                    self.slider.handle_event(event)
                
                if self.state == "LEVEL" and self.game_status in ["INPUT", "ERROR"]:
                    self.textbox.handle_event(event)
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                        if self.textbox.text.strip(): self.calculate_graph()

            self.draw_grid()

            if self.state == "MAIN_MENU":
                title_surf = title_font.render("GraphGame", True, TEXT_COLOR)
                self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 180)))
                for btn in self.main_menu_btns:
                    btn.update(mouse_pos); btn.draw(self.screen)
                self.slider.draw(self.screen)

            elif self.state == "LEVELS_MENU":
                title_surf = title_font.render("Выбор уровня", True, TEXT_COLOR)
                self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 180)))
                for btn in self.levels_menu_btns:
                    btn.update(mouse_pos); btn.draw(self.screen)

            elif self.state == "LEVEL":
                self.draw_obstacles()
                
                self.btn_back.update(mouse_pos); self.btn_back.draw(self.screen)
                self.btn_pi.update(mouse_pos); self.btn_pi.draw(self.screen)
                self.btn_dir.update(mouse_pos); self.btn_dir.draw(self.screen)
                
                turns_surf = ui_font.render(f"Ходы: {self.attempts}", True, TEXT_COLOR)
                self.screen.blit(turns_surf, (270, 25))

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

                tur_x, tur_y = self.to_screen(*self.turret_pos)
                tur_r = int(self.turret_radius * PPU_BASE * self.zoom)
                display_angle = self.turret_angle if self.game_status != "INPUT" else (0 if self.x_dir == 1 else math.pi)
                end_x = tur_x + math.cos(display_angle) * (tur_r + 15 * self.zoom)
                end_y = tur_y - math.sin(display_angle) * (tur_r + 15 * self.zoom)
                pygame.draw.line(self.screen, (30, 30, 30), (tur_x, tur_y), (end_x, end_y), max(2, int(6*self.zoom)))
                pygame.draw.circle(self.screen, BLUE_TURRET, (tur_x, tur_y), tur_r)

                if self.game_status == "SHOOTING":
                    # Скорость по оси X (клеток в секунду)
                    speed_x_per_sec = 25.0 
                    self.anim_distance += (speed_x_per_sec * dt / 1000.0)
                    drawn_points = self.get_drawn_points()
                    
                    if len(drawn_points) > 1:
                        pygame.draw.lines(self.screen, GRAPH_COLOR, False, drawn_points, max(2, int(3*self.zoom)))
                    
                    # Проверка событий пробития мишеней во время полета
                    events_to_remove = []
                    for event in self.hit_events:
                        if self.anim_distance >= event['x_dist']:
                            tgt_idx = event['tgt_idx']
                            if not self.targets[tgt_idx]['hit']:
                                self.targets[tgt_idx]['hit'] = True
                                if all(t['hit'] for t in self.targets):
                                    self.game_status = "WIN_POPUP"
                                else:
                                    self.message = f"Мишень сбита! Осталось: {sum(1 for t in self.targets if not t['hit'])}"
                            events_to_remove.append(event)
                            
                    for e in events_to_remove:
                        self.hit_events.remove(e)
                    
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
                        else:
                            self.game_status = "INPUT" 
                            self.message = "Промах! График закончился."

                elif self.game_status == "WIN_POPUP":
                    drawn_points = self.get_drawn_points()
                    if len(drawn_points) > 1:
                        pygame.draw.lines(self.screen, GRAPH_COLOR, False, drawn_points, max(2, int(3*self.zoom)))
                    
                    popup_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    popup_surface.fill((255, 255, 255, 180))
                    self.screen.blit(popup_surface, (0, 0))
                    pygame.draw.rect(self.screen, UI_BG, self.popup_rect, border_radius=15)
                    pygame.draw.rect(self.screen, (150, 150, 160), self.popup_rect, width=3, border_radius=15)
                    
                    win_text = title_font.render("Уровень пройден!", True, (30, 150, 50))
                    func_text = ui_font.render(f"Победная функция: y = {self.last_function}", True, TEXT_COLOR)
                    stats_text = ui_font.render(f"Использовано ходов: {self.attempts}", True, TEXT_COLOR)
                    
                    self.screen.blit(win_text, win_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 90)))
                    self.screen.blit(func_text, func_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))
                    self.screen.blit(stats_text, stats_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 15)))
                    
                    self.btn_restart.update(mouse_pos); self.btn_restart.draw(self.screen)
                    self.btn_copy.update(mouse_pos); self.btn_copy.draw(self.screen)
                    self.btn_win_menu.update(mouse_pos); self.btn_win_menu.draw(self.screen)

                if self.game_status != "WIN_POPUP":
                    self.textbox.draw(self.screen, dt)

                if self.message and self.game_status != "WIN_POPUP":
                    msg_surf = ui_font.render(self.message, True, (200, 40, 40))
                    self.screen.blit(msg_surf, (WIDTH // 2 - msg_surf.get_width() // 2, self.textbox.rect.y - 40))

            pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    game.run()