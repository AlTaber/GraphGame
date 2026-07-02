import pygame
from config import *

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

class MenuTextBox:
    def __init__(self, x, y, width, height, prefix=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.prefix = prefix
        self.text = ""
        self.active = False
        self.cursor_timer = 0
        self.cursor_visible = True
        self.limit = 15

    def handle_event(self, event):
        if not self.active: return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.unicode.isprintable() and len(self.text) < self.limit:
                self.text += event.unicode

    def draw(self, surface, dt):
        self.cursor_timer += dt
        if self.cursor_timer >= 500:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
            
        pygame.draw.rect(surface, (255, 255, 255), self.rect, border_radius=8)
        border_color = (100, 100, 200) if self.active else (180, 180, 190)
        border_width = 3 if self.active else 2
        pygame.draw.rect(surface, border_color, self.rect, width=border_width, border_radius=8)
        
        text_surf = btn_font.render(self.prefix + self.text, True, TEXT_COLOR)
        surface.blit(text_surf, (self.rect.x + 15, self.rect.y + 10))
        
        if self.active and self.cursor_visible:
            cursor_x = self.rect.x + 15 + text_surf.get_width() + 2
            pygame.draw.line(surface, TEXT_COLOR, (cursor_x, self.rect.y + 10), (cursor_x, self.rect.y + 40), 2)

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