import pygame
import sys
import math
import random
from config import *
from ui import Button, Slider, MenuTextBox, AdvancedTextBox
from obstacles import CircleObstacle, SegmentObstacle
from levels import LevelManager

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
        
        self.rnd_message = ""
        self.rnd_message_timer = 0
        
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
            Button(center_x, 260, 400, 60, "Туториал", "TUTORIAL_MENU"),
            Button(center_x, 340, 400, 60, "Уровни", "LEVELS_MENU"),
            Button(center_x, 420, 400, 60, "Случайный уровень", "RANDOM_MENU"),
            Button(center_x, 500, 400, 60, "Выход", "QUIT")
        ]
        self.slider = Slider(WIDTH//2 - 200, 600, 400)
        
        self.rnd_targets = 1
        self.rnd_strings = 0
        self.rnd_black = True
        self.rnd_blue = True
        self.rnd_path = True
        self.rnd_seed_box = MenuTextBox(WIDTH//2 - 150, 500, 300, 50, prefix="Сид: ")
        
        self.btn_rnd_targets = Button(WIDTH//2 - 320, 200, 300, 50, f"Мишени: {self.rnd_targets}", "RND_TGTS")
        self.btn_rnd_strings = Button(WIDTH//2 + 20, 200, 300, 50, f"Струны: {self.rnd_strings}", "RND_STRS")
        self.btn_rnd_black = Button(WIDTH//2 - 320, 280, 300, 50, "Черные преграды: ВКЛ", "RND_BLK")
        self.btn_rnd_blue = Button(WIDTH//2 + 20, 280, 300, 50, "Синие преграды: ВКЛ", "RND_BLU")
        self.btn_rnd_path = Button(WIDTH//2 - 150, 360, 300, 50, "Генератор пути: ВКЛ", "RND_PTH")
        
        self.btn_rnd_start = Button(WIDTH//2 - 150, 600, 300, 50, "Создать уровень", "START_RANDOM")
        self.btn_rnd_back = Button(WIDTH//2 - 150, 670, 300, 50, "Назад", "MAIN_MENU")
        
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

    def load_level(self, level_num, is_tutorial, is_random=False):
        self.current_level = level_num
        self.is_tutorial = is_tutorial
        self.is_random = is_random
        self.cam_x, self.cam_y, self.zoom = 0, 0, 1.0 
        self.turret_angle = 0.0
        
        if is_random:
            cfg = LevelManager.get_random_level(self.rnd_seed_box.text, self.rnd_targets, self.rnd_strings, self.rnd_black, self.rnd_blue, self.rnd_path)
        elif is_tutorial: cfg = LevelManager.get_tutorial_level(level_num)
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
            
        if is_random:
            back_action = "RANDOM_MENU"
        elif is_tutorial:
            back_action = "TUTORIAL_MENU"
        else:
            back_action = "LEVELS_MENU"
            
        self.btn_back = Button(20, 20, 120, 45, "Меню", back_action)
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
                    elif self.state == "RANDOM_MENU":
                        if self.btn_rnd_targets.rect.collidepoint(mouse_pos):
                            self.rnd_targets = (self.rnd_targets + 1) % 6
                            self.btn_rnd_targets.text = f"Мишени: {self.rnd_targets}"
                        elif self.btn_rnd_strings.rect.collidepoint(mouse_pos):
                            self.rnd_strings = (self.rnd_strings + 1) % 6
                            self.btn_rnd_strings.text = f"Струны: {self.rnd_strings}"
                        elif self.btn_rnd_black.rect.collidepoint(mouse_pos):
                            self.rnd_black = not self.rnd_black
                            self.btn_rnd_black.text = f"Черные преграды: {'ВКЛ' if self.rnd_black else 'ВЫКЛ'}"
                        elif self.btn_rnd_blue.rect.collidepoint(mouse_pos):
                            self.rnd_blue = not self.rnd_blue
                            self.btn_rnd_blue.text = f"Синие преграды: {'ВКЛ' if self.rnd_blue else 'ВЫКЛ'}"
                        elif self.btn_rnd_path.rect.collidepoint(mouse_pos):
                            self.rnd_path = not self.rnd_path
                            self.btn_rnd_path.text = f"Генератор пути: {'ВКЛ' if self.rnd_path else 'ВЫКЛ'}"
                        elif self.btn_rnd_start.rect.collidepoint(mouse_pos):
                            if self.rnd_targets == 0 and self.rnd_strings == 0:
                                self.rnd_message = "Ошибка: Должна быть хотя бы одна цель!"
                                self.rnd_message_timer = pygame.time.get_ticks()
                            else:
                                self.load_level(None, False, is_random=True)
                        elif self.btn_rnd_back.rect.collidepoint(mouse_pos):
                            self.state = "MAIN_MENU"
                            
                        self.rnd_seed_box.active = self.rnd_seed_box.rect.collidepoint(mouse_pos)

                    elif self.state == "LEVEL":
                        if self.game_status == "WIN_POPUP":
                            btns_to_check = [self.btn_restart, self.btn_win_menu]
                            if self.btn_copy: btns_to_check.append(self.btn_copy)
                            for btn in btns_to_check:
                                if btn.rect.collidepoint(mouse_pos):
                                    if btn.action == "RESTART": self.load_level(self.current_level, self.is_tutorial, self.is_random)
                                    elif btn.action == "MENU_FROM_WIN":
                                        if self.is_random: self.state = "RANDOM_MENU"
                                        elif self.is_tutorial: self.state = "TUTORIAL_MENU"
                                        else: self.state = "LEVELS_MENU"
                                    elif btn.action == "COPY_FUNC": pygame.scrap.put_text(self.last_function)
                        else:
                            if self.btn_back.rect.collidepoint(mouse_pos): 
                                if self.is_random: self.state = "RANDOM_MENU"
                                elif self.is_tutorial: self.state = "TUTORIAL_MENU"
                                else: self.state = "LEVELS_MENU"
                            if self.btn_pi.rect.collidepoint(mouse_pos): self.pi_mode = not self.pi_mode
                            if self.btn_dir.rect.collidepoint(mouse_pos):
                                self.x_dir *= -1
                                self.btn_dir.text = "Направление: X \u2192" if self.x_dir == 1 else "Направление: \u2190 X"
                            
                            for i, tb in enumerate(self.textboxes):
                                if tb.rect.collidepoint(mouse_pos):
                                    for t in self.textboxes: t.active = False
                                    tb.active = True

                if self.state == "MAIN_MENU": self.slider.handle_event(event)
                
                if self.state == "RANDOM_MENU":
                    self.rnd_seed_box.handle_event(event)
                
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

            elif self.state == "RANDOM_MENU":
                title_surf = title_font.render("Настройки случайного уровня", True, TEXT_COLOR)
                self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 100)))
                
                self.btn_rnd_targets.update(mouse_pos); self.btn_rnd_targets.draw(self.screen)
                self.btn_rnd_strings.update(mouse_pos); self.btn_rnd_strings.draw(self.screen)
                self.btn_rnd_black.update(mouse_pos); self.btn_rnd_black.draw(self.screen)
                self.btn_rnd_blue.update(mouse_pos); self.btn_rnd_blue.draw(self.screen)
                self.btn_rnd_path.update(mouse_pos); self.btn_rnd_path.draw(self.screen)
                
                self.rnd_seed_box.draw(self.screen, dt)
                self.btn_rnd_start.update(mouse_pos); self.btn_rnd_start.draw(self.screen)
                self.btn_rnd_back.update(mouse_pos); self.btn_rnd_back.draw(self.screen)
                
                if self.rnd_message and pygame.time.get_ticks() - self.rnd_message_timer < 3000:
                    msg_surf = ui_font.render(self.rnd_message, True, (200, 40, 40))
                    self.screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH // 2, 570)))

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