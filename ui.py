"""
ui.py — UI components: Button, Slider, Panel, Tooltip
PendulumSim | Made by Noor Ul Amin
"""
import pygame, math
from assets import C, Fonts

class Button:
    def __init__(self, x, y, w, h, text, color=None, hover_color=None,
                 text_color=None, font_size=20, radius=12):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color or C.BG_CARD
        self.hover_color = hover_color or C.BG_CARD_HOV
        self.text_color = text_color or C.WHITE
        self.font_size = font_size
        self.radius = radius
        self._hover_t = 0.0
        self._press_t = 0.0

    def update(self, dt, mouse_pos, mouse_pressed=False):
        hov = self.rect.collidepoint(mouse_pos)
        self._hover_t += ((1.0 if hov else 0.0) - self._hover_t) * min(1.0, dt*10)
        self._press_t = max(0.0, self._press_t - dt*4)

    def on_click(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._press_t = 1.0; return True
        return False

    def draw(self, surface, accent=None):
        t = self._hover_t
        sc = 1.0 + 0.025*t - 0.015*self._press_t
        w,h = int(self.rect.w*sc), int(self.rect.h*sc)
        r = pygame.Rect(self.rect.centerx-w//2, self.rect.centery-h//2, w, h)
        bg = tuple(int(self.color[i]+(self.hover_color[i]-self.color[i])*t) for i in range(3))
        pygame.draw.rect(surface, bg, r, border_radius=self.radius)
        if accent and t > 0.01:
            s = pygame.Surface((r.w,r.h), pygame.SRCALPHA)
            pygame.draw.rect(s, (*accent[:3],int(180*t)), s.get_rect(), width=2, border_radius=self.radius)
            surface.blit(s, r.topleft)
        txt = Fonts.get(self.font_size, bold=True).render(self.text, True, self.text_color)
        surface.blit(txt, txt.get_rect(center=r.center))

    @property
    def hovered(self): return self._hover_t > 0.3

class Slider:
    def __init__(self, x, y, w, mn, mx, val, label="", color=None):
        self.rect = pygame.Rect(x, y, w, 6)
        self.min_val, self.max_val, self.value = mn, mx, val
        self.label = label
        self.color = color or C.BLUE
        self._drag = False
        self.knob_r = 9

    @property
    def knob_x(self):
        t = (self.value-self.min_val)/(self.max_val-self.min_val)
        return int(self.rect.x + t*self.rect.w)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            kx,ky = self.knob_x, self.rect.centery
            if math.hypot(event.pos[0]-kx, event.pos[1]-ky) < self.knob_r+5:
                self._drag = True
        if event.type == pygame.MOUSEBUTTONUP: self._drag = False
        if event.type == pygame.MOUSEMOTION and self._drag:
            t = max(0.0, min(1.0, (event.pos[0]-self.rect.x)/self.rect.w))
            self.value = self.min_val + t*(self.max_val-self.min_val)

    def draw(self, surface):
        pygame.draw.rect(surface, C.GRAY_DARK, self.rect, border_radius=3)
        fill = pygame.Rect(self.rect.x, self.rect.y, self.knob_x-self.rect.x, self.rect.h)
        pygame.draw.rect(surface, self.color, fill, border_radius=3)
        pygame.draw.circle(surface, self.color, (self.knob_x, self.rect.centery), self.knob_r)
        pygame.draw.circle(surface, C.WHITE,   (self.knob_x, self.rect.centery), self.knob_r-3)
        if self.label:
            lbl = Fonts.render(f"{self.label}: {self.value:.1f}", 15, C.GRAY_LIGHT)
            surface.blit(lbl, (self.rect.x, self.rect.y-22))

def draw_panel(surface, rect, color=None, radius=16, border_color=None, alpha=230):
    color = color or C.BG_PANEL
    s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(s, (*color[:3], alpha), s.get_rect(), border_radius=radius)
    if border_color:
        pygame.draw.rect(s, (*border_color[:3], 90), s.get_rect(), width=1, border_radius=radius)
    surface.blit(s, rect.topleft)

def draw_tag(surface, text, x, y, color):
    font = Fonts.get(13, bold=True)
    txt = font.render(text, True, C.BG)
    w,h = txt.get_width()+12, txt.get_height()+6
    pygame.draw.rect(surface, color, (x,y,w,h), border_radius=4)
    surface.blit(txt, (x+6,y+3))
    return w+6
