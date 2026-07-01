"""
assets.py — Global constants, colors, fonts
PendulumSim | Made by Noor Ul Amin
"""
import pygame

WINDOW_W = 1920
WINDOW_H = 1080
FPS = 60
TITLE = "PendulumSim"
GRAVITY = 980.0
PHYSICS_SUBSTEPS = 8
MAX_TRAIL = 800

class C:
    BG          = (6,   6,  16)
    BG_PANEL    = (12,  12, 26)
    BG_CARD     = (22,  22, 44)
    BG_CARD_HOV = (32,  32, 60)
    BLUE        = (79,  195, 247)
    PURPLE      = (124,  77, 255)
    CYAN        = (0,   229, 255)
    PINK        = (240,  98, 146)
    GOLD        = (255, 214,   0)
    GREEN       = (105, 240, 174)
    ORANGE      = (255, 152,   0)
    RED         = (255,  82,  82)
    WHITE       = (255, 255, 255)
    GRAY_LIGHT  = (200, 200, 230)
    GRAY        = (120, 120, 155)
    GRAY_DARK   = ( 38,  38,  60)
    DANGER      = (255,  82,  82)
    SUCCESS     = (105, 240, 174)
    BOB_COLORS  = [
        (79,  195, 247), (124,  77, 255), (0,  229, 255),
        (240,  98, 146), (255, 214,   0), (105, 240, 174),
        (255, 152,   0), (255,  82,  82),
    ]

class Fonts:
    _cache: dict = {}
    @classmethod
    def get(cls, size: int, bold: bool = False) -> pygame.font.Font:
        key = (size, bold)
        if key not in cls._cache:
            for name in ["Inter","Segoe UI","Ubuntu","DejaVu Sans","Arial"]:
                try:
                    cls._cache[key] = pygame.font.SysFont(name, size, bold=bold); break
                except: pass
            else:
                cls._cache[key] = pygame.font.Font(None, size)
        return cls._cache[key]
    @classmethod
    def render(cls, text, size, color, bold=False):
        return cls.get(size, bold).render(text, True, color)
