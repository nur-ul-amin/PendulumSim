"""
renderer.py — Drawing helpers
PendulumSim | Made by Noor Ul Amin
"""
import pygame, math
from assets import C

def draw_glow_circle(surface, color, pos, radius, glow_radius=0, alpha_max=180):
    if glow_radius <= 0: glow_radius = radius * 3
    gs = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
    for r in range(glow_radius, radius-1, -2):
        a = int(alpha_max * (1-(r-radius)/(glow_radius-radius+1))**2)
        pygame.draw.circle(gs, (*color[:3], a), (glow_radius, glow_radius), r)
    surface.blit(gs, (int(pos[0])-glow_radius, int(pos[1])-glow_radius),
                 special_flags=pygame.BLEND_RGBA_ADD)

def draw_trail_fast(surface, trail, color, max_width=3, rainbow=False):
    pts = list(trail)
    n = len(pts)
    if n < 2: return
    seg = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
    step = max(1, n//300)
    RAINBOW = [(255,0,0),(255,128,0),(255,255,0),(0,255,0),(0,128,255),(128,0,255)]
    for i in range(step, n, step):
        t = i/n
        alpha = int(220*t**1.5)
        width = max(1, int(max_width*t))
        if rainbow:
            col = RAINBOW[int(t*len(RAINBOW)) % len(RAINBOW)]
        else:
            col = color[:3]
        pygame.draw.line(seg, (*col, alpha),
                         (int(pts[i-step][0]), int(pts[i-step][1])),
                         (int(pts[i][0]),      int(pts[i][1])), width)
    surface.blit(seg, (0,0))

def draw_rod(surface, p1, p2, color=C.GRAY_LIGHT, width=2):
    pygame.draw.line(surface, color, (int(p1[0]),int(p1[1])), (int(p2[0]),int(p2[1])), width)

def draw_pivot(surface, pos, color=C.GRAY_LIGHT, radius=8):
    pygame.draw.circle(surface, C.BG_PANEL, (int(pos[0]),int(pos[1])), radius+3)
    pygame.draw.circle(surface, color,      (int(pos[0]),int(pos[1])), radius)
    pygame.draw.circle(surface, C.WHITE,    (int(pos[0]),int(pos[1])), radius-3)

def draw_bob(surface, pos, color, mass=1.0, glow=True, radius_override=None):
    r = radius_override if radius_override else int(8 + mass*4)
    if glow:
        draw_glow_circle(surface, color, pos, r, glow_radius=r*3)
    pygame.draw.circle(surface, color, (int(pos[0]),int(pos[1])), r)
    pygame.draw.circle(surface, C.WHITE, (int(pos[0])-r//3, int(pos[1])-r//3), max(2,r//3))

def gradient_text(surface, text, font, pos, color1, color2, center=True):
    base = font.render(text, True, color1)
    w, h = base.get_size()
    grad = pygame.Surface((w,h), pygame.SRCALPHA)
    for x in range(w):
        t = x/max(w-1,1)
        r = int(color1[0]+(color2[0]-color1[0])*t)
        g = int(color1[1]+(color2[1]-color1[1])*t)
        b = int(color1[2]+(color2[2]-color1[2])*t)
        pygame.draw.line(grad,(r,g,b,255),(x,0),(x,h))
    grad.blit(base,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    px,py = pos
    if center: px-=w//2; py-=h//2
    surface.blit(grad,(px,py))
