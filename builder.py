"""
builder.py — Pendulum builder with zoom/pan canvas, drag-drop, color picker
PendulumSim | Made by Noor Ul Amin
"""
import pygame, math
from collections import deque
from assets import C, Fonts, GRAVITY, MAX_TRAIL
from renderer import draw_rod, draw_bob, draw_pivot, draw_trail_fast, draw_glow_circle
from ui import Button, Slider, draw_panel

SW, SH = 0, 0   # set by screen at runtime

TRAIL_MODES = ["Off", "Short", "Long", "Rainbow"]

class BNode:
    _col_idx = 0
    def __init__(self, wx, wy, parent=None):
        self.wx, self.wy = wx, wy          # world coords
        self.sx, self.sy = wx, wy          # simulated world coords
        self.parent = parent
        self.children = []
        self.color = C.BOB_COLORS[BNode._col_idx % len(C.BOB_COLORS)]
        BNode._col_idx += 1
        self.mass = 1.0
        self.bob_r = 12
        self.damping = 0.003
        self.is_pivot = parent is None
        self.trail = deque(maxlen=MAX_TRAIL)
        # angle from parent
        if parent:
            dx, dy = wx-parent.wx, wy-parent.wy
            self.length = max(40, math.hypot(dx, dy))
            self.angle = math.atan2(dx, dy)
        else:
            self.length = 150.0
            self.angle = math.pi/2
        self.angle_vel = 0.0

    def reset_sim(self):
        self.angle_vel = 0.0
        self.trail.clear()
        self.sx, self.sy = self.wx, self.wy
        if self.parent:
            dx, dy = self.wx-self.parent.wx, self.wy-self.parent.wy
            self.angle = math.atan2(dx, dy)
        for c in self.children: c.reset_sim()

    def step(self, px, py, dt, grav):
        alpha = -(grav/max(self.length,1))*math.sin(self.angle) - self.damping*self.angle_vel
        self.angle_vel += alpha*dt
        self.angle += self.angle_vel*dt
        self.sx = px + self.length*math.sin(self.angle)
        self.sy = py + self.length*math.cos(self.angle)
        self.trail.append((self.sx, self.sy))
        for c in self.children:
            c.step(self.sx, self.sy, dt, grav)


class BuilderScreen:
    SUBSTEPS = 8

    def __init__(self, sw, sh):
        global SW, SH
        SW, SH = sw, sh
        self._action = None
        # Canvas
        self.sidebar_w = 270
        self.canvas_rect = pygame.Rect(0, 0, sw - self.sidebar_w, sh)
        # Camera
        self.cam_x, self.cam_y = 0.0, 0.0
        self.zoom = 1.0
        # Nodes
        self.roots = []
        self.all_nodes = []
        self.selected = None
        # Interaction
        self.simulating = False
        self.paused = False
        self.trail_mode = 1   # index into TRAIL_MODES
        self.show_grid = True
        # Drag states
        self._dragging_pivot = False     # dragging pivot icon from sidebar
        self._pivot_drag_pos = (0,0)
        self._wire_from = None
        self._wire_end = (0,0)
        self._panning = False
        self._pan_start = (0,0)
        self._pan_cam_start = (0.0,0.0)
        self._moving_node = None
        self._move_offset = (0,0)
        # Sliders (sidebar coords)
        sx = sw - self.sidebar_w + 20
        self.sl_length  = Slider(sx, sh-390, self.sidebar_w-40, 40, 500, 150, "Length",  C.BLUE)
        self.sl_mass    = Slider(sx, sh-320, self.sidebar_w-40, 0.2, 5.0, 1.0, "Mass",   C.PURPLE)
        self.sl_damping = Slider(sx, sh-250, self.sidebar_w-40, 0.0, 0.02, 0.003, "Damping",C.CYAN)
        self.sl_gravity = Slider(sx, sh-180, self.sidebar_w-40, 100, 2500, 980, "Gravity",C.GOLD)
        self.sl_bobsize = Slider(sx, sh-110, self.sidebar_w-40, 6, 24, 12, "Bob Size",  C.GREEN)
        # Buttons
        bx = sw - self.sidebar_w + 15
        self.btn_back   = Button(15, 15, 110, 40, "← Back",   text_color=C.GRAY_LIGHT, font_size=17, radius=9)
        self.btn_sim    = Button(bx, 70,  self.sidebar_w-30, 44, "▶  Simulate", text_color=C.GREEN,  font_size=18, radius=11)
        self.btn_pause  = Button(bx, 70,  self.sidebar_w-30, 44, "⏸  Pause",   text_color=C.GOLD,   font_size=18, radius=11)
        self.btn_reset  = Button(bx, 125, self.sidebar_w-30, 44, "↺  Reset",    text_color=C.GOLD,   font_size=16, radius=10)
        self.btn_del    = Button(bx, 180, self.sidebar_w-30, 44, "✕  Delete Node", text_color=C.DANGER, font_size=16, radius=10)
        self.btn_clear  = Button(bx, sh-55, self.sidebar_w-30, 40, "⊘  Clear All",  text_color=C.DANGER, font_size=15, radius=9)
        self.btn_trail  = Button(bx, 235, self.sidebar_w-30, 44, f"Trail: {TRAIL_MODES[self.trail_mode]}", text_color=C.CYAN, font_size=16, radius=10)
        # Pivot drag icon rect in sidebar
        self.pivot_icon_rect = pygame.Rect(bx, 295, self.sidebar_w-30, 60)
        # Color picker swatches (8 colors, 2 rows)
        self._color_swatches = []
        for i, col in enumerate(C.BOB_COLORS):
            cx2 = bx + (i%4)*(40+6)
            cy2 = sh - 510 + (i//4)*46
            self._color_swatches.append((pygame.Rect(cx2, cy2, 38, 38), col))

    # ── Transforms ──────────────────────────────────────────────────────────
    def w2s(self, wx, wy):
        cx, cy = self.canvas_rect.center
        return (cx+(wx-self.cam_x)*self.zoom, cy+(wy-self.cam_y)*self.zoom)

    def s2w(self, sx, sy):
        cx, cy = self.canvas_rect.center
        return ((sx-cx)/self.zoom+self.cam_x, (sy-cy)/self.zoom+self.cam_y)

    # ── Node helpers ─────────────────────────────────────────────────────────
    def _node_at_screen(self, sx, sy):
        for n in reversed(self.all_nodes):
            nx, ny = (n.sx, n.sy) if self.simulating else (n.wx, n.wy)
            px, py = self.w2s(nx, ny)
            if math.hypot(sx-px, sy-py) < max(n.bob_r+6, 14)/self.zoom*self.zoom:
                return n
        return None

    def _delete_node(self, node):
        if node.parent:
            node.parent.children = [c for c in node.parent.children if c is not node]
        else:
            self.roots = [r for r in self.roots if r is not node]
        def rem(n):
            for c in n.children: rem(c)
            if n in self.all_nodes: self.all_nodes.remove(n)
        rem(node)

    def _add_pivot(self, wx, wy):
        n = BNode(wx, wy, parent=None)
        n.is_pivot = True
        self.roots.append(n)
        self.all_nodes.append(n)
        self.selected = n
        return n

    def _add_bob(self, parent, wx, wy):
        n = BNode(wx, wy, parent=parent)
        n.bob_r = int(self.sl_bobsize.value)
        parent.children.append(n)
        self.all_nodes.append(n)
        self.selected = n
        return n

    # ── Events ───────────────────────────────────────────────────────────────
    def handle_event(self, event):
        for sl in [self.sl_length,self.sl_mass,self.sl_damping,self.sl_gravity,self.sl_bobsize]:
            sl.handle_event(event)
        if self.btn_back.on_click(event):   self._action = "menu"
        if self.btn_clear.on_click(event):
            self.roots.clear(); self.all_nodes.clear()
            self.selected = None; self.simulating = False
        if self.btn_del.on_click(event) and self.selected:
            self._delete_node(self.selected); self.selected = None
        if self.btn_trail.on_click(event):
            self.trail_mode = (self.trail_mode+1) % len(TRAIL_MODES)
            self.btn_trail.text = f"Trail: {TRAIL_MODES[self.trail_mode]}"
            for n in self.all_nodes: n.trail.clear()
        if not self.simulating and self.btn_sim.on_click(event) and self.all_nodes:
            self.simulating = True; self.paused = False
        if self.simulating:
            if self.btn_pause.on_click(event):
                self.paused = not self.paused
                self.btn_pause.text = "▶  Resume" if self.paused else "⏸  Pause"
        if self.btn_reset.on_click(event):
            self.simulating = False; self.paused = False
            for r in self.roots: r.reset_sim()
            self.btn_pause.text = "⏸  Pause"

        # Color swatches
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.selected:
            for rect, col in self._color_swatches:
                if rect.collidepoint(event.pos):
                    self.selected.color = col; return

        # Pivot drag from sidebar
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.pivot_icon_rect.collidepoint(event.pos) and not self.simulating:
                self._dragging_pivot = True
                self._pivot_drag_pos = event.pos; return

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._dragging_pivot:
                self._dragging_pivot = False
                if self.canvas_rect.collidepoint(event.pos):
                    wx, wy = self.s2w(*event.pos)
                    self._add_pivot(wx, wy)
                return
            if self._wire_from:
                pos = event.pos
                if self.canvas_rect.collidepoint(pos):
                    wx, wy = self.s2w(*pos)
                    target = self._node_at_screen(*pos)
                    if not target or target is self._wire_from:
                        self._add_bob(self._wire_from, wx, wy)
                self._wire_from = None; return
            if self._moving_node:
                self._moving_node = None; return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if not self.canvas_rect.collidepoint(pos): return
            if self.simulating: return
            node = self._node_at_screen(*pos)
            if node:
                self.selected = node
                self._wire_from = node
                self._wire_end = pos
            else:
                self.selected = None

        if event.type == pygame.MOUSEMOTION:
            self._pivot_drag_pos = event.pos
            self._wire_end = event.pos
            if self._moving_node and not self.simulating:
                wx,wy = self.s2w(*event.pos)
                ox,oy = self._move_offset
                self._moving_node.wx = wx+ox
                self._moving_node.wy = wy+oy

        # Pan: right-click drag
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            if self.canvas_rect.collidepoint(event.pos):
                self._panning = True
                self._pan_start = event.pos
                self._pan_cam_start = (self.cam_x, self.cam_y)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            self._panning = False
        if event.type == pygame.MOUSEMOTION and self._panning:
            dx = (event.pos[0]-self._pan_start[0])/self.zoom
            dy = (event.pos[1]-self._pan_start[1])/self.zoom
            self.cam_x = self._pan_cam_start[0]-dx
            self.cam_y = self._pan_cam_start[1]-dy

        # Zoom: scroll wheel
        if event.type == pygame.MOUSEWHEEL and self.canvas_rect.collidepoint(pygame.mouse.get_pos()):
            factor = 1.1 if event.y > 0 else 0.9
            self.zoom = max(0.2, min(4.0, self.zoom*factor))

        # Delete key
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DELETE and self.selected:
                self._delete_node(self.selected); self.selected = None
            if event.key == pygame.K_ESCAPE:
                self._wire_from = None; self._dragging_pivot = False
            if event.key == pygame.K_SPACE and self.simulating:
                self.paused = not self.paused

    # ── Update ────────────────────────────────────────────────────────────────
    def update(self, dt):
        mouse = pygame.mouse.get_pos()
        for btn in [self.btn_back,self.btn_sim,self.btn_pause,self.btn_reset,
                    self.btn_del,self.btn_clear,self.btn_trail]:
            btn.update(dt, mouse)
        # Sync sliders to selected node
        if self.selected and not self.selected.is_pivot:
            self.selected.length  = self.sl_length.value
            self.selected.mass    = self.sl_mass.value
            self.selected.damping = self.sl_damping.value
            self.selected.bob_r   = int(self.sl_bobsize.value)
        # Physics
        if self.simulating and not self.paused:
            grav = self.sl_gravity.value
            sub_dt = dt / self.SUBSTEPS
            for _ in range(self.SUBSTEPS):
                for root in self.roots:
                    for child in root.children:
                        child.step(root.wx, root.wy, sub_dt, grav)
        # Trail length
        trail_maxlen = {0:0, 1:200, 2:MAX_TRAIL, 3:MAX_TRAIL}[self.trail_mode]
        for n in self.all_nodes:
            if n.trail.maxlen != trail_maxlen:
                n.trail = deque(n.trail, maxlen=trail_maxlen)

    # ── Draw ─────────────────────────────────────────────────────────────────
    def draw(self, surface):
        surface.fill(C.BG)
        self._draw_canvas(surface)
        self._draw_sidebar(surface)
        self.btn_back.draw(surface, accent=C.BLUE)
        # Footer
        ft = Fonts.render("Made by Noor Ul Amin  •  PendulumSim v2.0  •  Scroll=Zoom  RightDrag=Pan", 14, C.GRAY)
        surface.blit(ft, ft.get_rect(centerx=self.canvas_rect.centerx, bottom=SH-6))

    def _draw_canvas(self, surface):
        # Clip to canvas area
        surface.set_clip(self.canvas_rect)
        # Grid
        if self.show_grid:
            spacing = max(20, int(60*self.zoom))
            ox = int(self.canvas_rect.centerx - self.cam_x*self.zoom) % spacing
            oy = int(self.canvas_rect.centery  - self.cam_y*self.zoom) % spacing
            for x in range(ox, self.canvas_rect.w, spacing):
                for y in range(oy, SH, spacing):
                    pygame.draw.circle(surface, (20,20,42), (x,y), 1)

        # Trails
        if self.trail_mode > 0:
            trail_surf = pygame.Surface((self.canvas_rect.w, SH), pygame.SRCALPHA)
            for n in self.all_nodes:
                if not n.is_pivot and len(n.trail)>1:
                    pts_s = [self.w2s(wx,wy) for wx,wy in n.trail]
                    rainbow = (self.trail_mode == 3)
                    draw_trail_fast(trail_surf, pts_s, n.color, max_width=3, rainbow=rainbow)
            surface.blit(trail_surf,(0,0))

        # Nodes
        for root in self.roots:
            self._draw_tree(surface, root)

        # Wire being drawn
        if self._wire_from and not self.simulating:
            nx,ny = (self._wire_from.sx,self._wire_from.sy) if self.simulating else (self._wire_from.wx,self._wire_from.wy)
            sp = self.w2s(nx,ny)
            ws = pygame.Surface((self.canvas_rect.w, SH), pygame.SRCALPHA)
            pygame.draw.line(ws, (*C.BLUE,160), (int(sp[0]),int(sp[1])),
                             (int(self._wire_end[0]),int(self._wire_end[1])), 2)
            surface.blit(ws,(0,0))
            draw_glow_circle(surface, C.BLUE, self._wire_end, 10, 22, 90)

        # Dragging pivot ghost
        if self._dragging_pivot:
            draw_pivot(surface, self._pivot_drag_pos, C.BLUE, radius=10)

        # Selection ring
        if self.selected:
            nx,ny = (self.selected.sx,self.selected.sy) if self.simulating else (self.selected.wx,self.selected.wy)
            sp = self.w2s(nx,ny)
            s2 = pygame.Surface((50,50),pygame.SRCALPHA)
            pygame.draw.circle(s2,(*self.selected.color,80),(25,25),22)
            pygame.draw.circle(s2,(*self.selected.color,220),(25,25),22,2)
            surface.blit(s2,(int(sp[0])-25,int(sp[1])-25))

        # Zoom label
        zl = Fonts.render(f"Zoom {self.zoom:.1f}×", 15, C.GRAY)
        surface.blit(zl,(12, SH-30))

        surface.set_clip(None)

    def _draw_tree(self, surface, node):
        sim = self.simulating
        nx,ny = (node.sx,node.sy) if sim else (node.wx,node.wy)
        sp = self.w2s(nx,ny)
        if node.is_pivot:
            draw_pivot(surface, sp, node.color, radius=max(6,int(9*self.zoom)))
        if node.parent:
            pnx,pny = (node.parent.sx,node.parent.sy) if sim else (node.parent.wx,node.parent.wy)
            pp = self.w2s(pnx,pny)
            draw_rod(surface, pp, sp, color=C.GRAY_LIGHT, width=max(1,int(2*self.zoom)))
            draw_bob(surface, sp, node.color, node.mass, glow=True,
                     radius_override=max(5,int(node.bob_r*self.zoom)))
        for child in node.children:
            self._draw_tree(surface, child)

    def _draw_sidebar(self, surface):
        bx = SW - self.sidebar_w
        sr = pygame.Rect(bx, 0, self.sidebar_w, SH)
        draw_panel(surface, sr, color=C.BG_PANEL, radius=0, border_color=C.GRAY_DARK, alpha=245)
        # Divider line
        pygame.draw.line(surface, C.GRAY_DARK, (bx,0),(bx,SH))

        # Title
        t = Fonts.render("Builder", 28, C.WHITE, bold=True)
        surface.blit(t,(bx+16, 18))
        cnt = Fonts.render(f"{len(self.all_nodes)} nodes · {len(self.roots)} pivots", 15, C.GRAY)
        surface.blit(cnt,(bx+16,50))

        # ── Pivot icon (draggable) ──
        pr = self.pivot_icon_rect
        draw_panel(surface, pr, color=C.BG_CARD, radius=12, border_color=C.BLUE, alpha=220)
        draw_pivot(surface, pr.center, C.BLUE, radius=10)
        lbl = Fonts.render("Drag to canvas →", 14, C.BLUE)
        surface.blit(lbl, lbl.get_rect(centerx=pr.centerx, top=pr.bottom+6))

        # ── Buttons ──
        if self.simulating:
            self.btn_pause.draw(surface, accent=C.GOLD)
        else:
            self.btn_sim.draw(surface, accent=C.GREEN)
        self.btn_reset.draw(surface, accent=C.GOLD)
        self.btn_del.draw(surface,   accent=C.DANGER)
        self.btn_trail.draw(surface, accent=C.CYAN)
        self.btn_clear.draw(surface, accent=C.DANGER)

        # ── Color picker ──
        sep_y = SH - 565
        pygame.draw.line(surface, C.GRAY_DARK,(bx+10,sep_y),(SW-10,sep_y))
        col_lbl = Fonts.render("Bob Color", 16, C.GRAY_LIGHT, bold=True)
        surface.blit(col_lbl,(bx+16, sep_y+8))
        for rect, col in self._color_swatches:
            selected_col = self.selected and self.selected.color == col
            pygame.draw.rect(surface, col, rect, border_radius=8)
            if selected_col:
                pygame.draw.rect(surface, C.WHITE, rect, width=3, border_radius=8)

        # ── Sliders ──
        sep2 = SH - 420
        pygame.draw.line(surface, C.GRAY_DARK,(bx+10,sep2),(SW-10,sep2))
        prop_lbl = Fonts.render("Node Properties" if self.selected else "Select a node", 16,
                                 C.GRAY_LIGHT if self.selected else C.GRAY, bold=True)
        surface.blit(prop_lbl,(bx+16, sep2+8))
        if self.selected and not self.selected.is_pivot:
            # Sync slider display to selected node
            self.sl_length.value  = self.selected.length
            self.sl_mass.value    = self.selected.mass
            self.sl_damping.value = self.selected.damping
            self.sl_bobsize.value = float(self.selected.bob_r)
        for sl in [self.sl_length,self.sl_mass,self.sl_damping,self.sl_gravity,self.sl_bobsize]:
            sl.draw(surface)

        # ── Help text ──
        sep3 = SH - 75
        pygame.draw.line(surface, C.GRAY_DARK,(bx+10,sep3),(SW-10,sep3))
        hints = ["Drag pivot icon → place on canvas",
                 "Click node → drag to add bob",
                 "Right-drag / Scroll = pan / zoom",
                 "Del key = delete selected"]
        for i,h in enumerate(hints):
            hs = Fonts.render(h,13,C.GRAY)
            surface.blit(hs,(bx+14, sep3+8+i*17))

        # Sim badge
        if self.simulating:
            badge = Fonts.render("  SIMULATING  " if not self.paused else "  PAUSED  ",
                                  16, C.GREEN if not self.paused else C.GOLD, bold=True)
            bw,bh = badge.get_width()+8,badge.get_height()+6
            br = pygame.Rect(bx+(self.sidebar_w-bw)//2, SH-self.sidebar_w+bh, bw, bh)
            pygame.draw.rect(surface, C.BG_CARD, br, border_radius=6)
            pygame.draw.rect(surface, C.GREEN if not self.paused else C.GOLD, br, width=1, border_radius=6)
            surface.blit(badge,(br.x+4,br.y+3))

    def get_action(self):
        a = self._action; self._action = None; return a
