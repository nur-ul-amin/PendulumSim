"""
main.py — App entry point, screen manager. Launches fullscreen.
PendulumSim | Made by Noor Ul Amin
"""
import sys, pygame
import assets as A
from menu import MenuScreen
from presets import PresetGallery, PresetSimScreen
from builder import BuilderScreen

def main():
    pygame.init()
    info = pygame.display.Info()
    SW, SH = info.current_w, info.current_h
    A.WINDOW_W, A.WINDOW_H = SW, SH

    screen = pygame.display.set_mode((SW, SH), pygame.FULLSCREEN)
    pygame.display.set_caption(A.TITLE)

    # Icon
    icon = pygame.Surface((32,32), pygame.SRCALPHA)
    pygame.draw.circle(icon, A.C.BLUE,   (16, 9),  7)
    pygame.draw.circle(icon, A.C.PURPLE, (16,23),  6)
    pygame.draw.line(icon, (180,180,210),(16,2),(16,29),2)
    pygame.display.set_icon(icon)

    clock = pygame.time.Clock()
    current = "menu"
    menu = MenuScreen()
    gallery = builder = preset_sim = None

    running = True
    while running:
        dt = min(clock.tick(A.FPS)/1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if current != "menu": current = "menu"; menu = MenuScreen()

            if   current == "menu"       and menu:        menu.handle_event(event)
            elif current == "gallery"    and gallery:     gallery.handle_event(event)
            elif current == "preset_sim" and preset_sim:  preset_sim.handle_event(event)
            elif current == "builder"    and builder:     builder.handle_event(event)

        # Update + transitions
        if current == "menu":
            menu.update(dt)
            act = menu.get_action()
            if act == "build":    builder = BuilderScreen(SW, SH); current = "builder"
            elif act == "presets": gallery = PresetGallery(); current = "gallery"
            elif act == "exit":    running = False
        elif current == "gallery" and gallery:
            gallery.update(dt)
            act = gallery.get_action()
            if act == "menu": current = "menu"
            elif isinstance(act, tuple) and act[0] == "run":
                preset_sim = PresetSimScreen(act[1]); current = "preset_sim"
        elif current == "preset_sim" and preset_sim:
            preset_sim.update(dt)
            act = preset_sim.get_action()
            if act == "presets": gallery = PresetGallery(); current = "gallery"
        elif current == "builder" and builder:
            builder.update(dt)
            act = builder.get_action()
            if act == "menu": current = "menu"

        # Draw
        if   current == "menu"       and menu:        menu.draw(screen)
        elif current == "gallery"    and gallery:     gallery.draw(screen)
        elif current == "preset_sim" and preset_sim:  preset_sim.draw(screen)
        elif current == "builder"    and builder:     builder.draw(screen)

        # FPS
        fps = pygame.font.Font(None,20).render(f"FPS {int(clock.get_fps())}",True,(50,50,70))
        screen.blit(fps,(8, SH-20))
        pygame.display.flip()

    pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()
