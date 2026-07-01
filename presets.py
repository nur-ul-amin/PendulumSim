"""
presets.py — Preset pendulum gallery and simulation screens
PendulumSim | Made by Noor Ul Amin
"""
import pygame, math
from collections import deque
import assets as A
from assets import C, Fonts, MAX_TRAIL
from physics import PendulumNode, PendulumChain, DoublePendulum
from renderer import draw_rod,draw_bob,draw_pivot,draw_trail_fast,draw_glow_circle,gradient_text
from ui import Button,Slider,draw_panel,draw_tag

def SW(): return A.WINDOW_W
def SH(): return A.WINDOW_H

PRESETS=[
    {"id":"simple",     "name":"Simple Pendulum",    "desc":"Classic single-arm.\nPure periodic motion.",         "tags":[("Physics",C.BLUE),("Periodic",C.GREEN)],  "color":C.BLUE},
    {"id":"double",     "name":"Double Pendulum",     "desc":"Coupled arms with true\nchaotic behaviour (RK4).",   "tags":[("Chaos",C.PINK),("RK4",C.PURPLE)],        "color":C.PURPLE},
    {"id":"triple",     "name":"Triple Pendulum",     "desc":"Three arms — hyper-\nsensitive to initial state.",   "tags":[("Chaos",C.PINK),("Complex",C.GOLD)],       "color":C.GOLD},
    {"id":"coupled",    "name":"Coupled Pendulums",   "desc":"Two independent arms\nside-by-side.",               "tags":[("Coupled",C.CYAN),("Symmetric",C.GREEN)],   "color":C.CYAN},
    {"id":"harmonograph","name":"Harmonograph",       "desc":"Lissajous art patterns\nfrom two pendulums.",       "tags":[("Art",C.PINK),("Lissajous",C.GOLD)],        "color":C.PINK},
    {"id":"multi_chaos","name":"Chaos Garden",        "desc":"Five double pendulums\ndiverging together.",        "tags":[("Multi",C.PURPLE),("Chaos",C.PINK)],        "color":C.PINK},
]

COLS=3
def _card_rect(idx):
    W,H=SW(),SH()
    cw,ch=int(W*0.27),int(H*0.28)
    gap=int(W*0.018)
    total_w=COLS*cw+(COLS-1)*gap
    sx=(W-total_w)//2
    sy=int(H*0.16)
    col=idx%COLS; row=idx//COLS
    return pygame.Rect(sx+col*(cw+gap), sy+row*(ch+gap), cw, ch)

class PresetGallery:
    def __init__(self):
        self._action=None
        self._hover_t=[0.0]*len(PRESETS)
        self._t=0.0
        self.btn_back=Button(30,22,120,44,"← Back",text_color=C.GRAY_LIGHT,font_size=19,radius=10)

    def handle_event(self,event):
        if self.btn_back.on_click(event): self._action="menu"
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            for i,p in enumerate(PRESETS):
                if _card_rect(i).collidepoint(event.pos):
                    self._action=("run",p["id"])

    def update(self,dt):
        self._t+=dt; m=pygame.mouse.get_pos()
        self.btn_back.update(dt,m)
        for i in range(len(PRESETS)):
            tgt=1.0 if _card_rect(i).collidepoint(m) else 0.0
            self._hover_t[i]+=(tgt-self._hover_t[i])*min(1.0,dt*8)

    def draw(self,surface):
        W,H=SW(),SH()
        surface.fill(C.BG)
        for x in range(0,W,55):
            for y in range(0,H,55):
                pygame.draw.circle(surface,(20,20,40),(x,y),1)
        tf=Fonts.get(52,bold=True)
        gradient_text(surface,"Preset Pendulums",tf,(W//2,int(H*0.07)),C.BLUE,C.PURPLE)
        sub=Fonts.render("Click a card to launch",20,C.GRAY)
        surface.blit(sub,sub.get_rect(centerx=W//2,top=int(H*0.11)))
        for i,p in enumerate(PRESETS): self._draw_card(surface,i,p)
        self.btn_back.draw(surface)
        ft=Fonts.render("Made by Noor Ul Amin  •  PendulumSim v2.0",15,C.GRAY)
        surface.blit(ft,ft.get_rect(centerx=W//2,bottom=H-10))

    def _draw_card(self,surface,idx,p):
        r=_card_rect(idx); t=self._hover_t[idx]; col=p["color"]
        lift=int(8*t)
        rr=pygame.Rect(r.x,r.y-lift,r.w,r.h)
        if t>0.05:
            sh=pygame.Surface((rr.w+24,rr.h+24),pygame.SRCALPHA)
            pygame.draw.rect(sh,(*col,int(45*t)),sh.get_rect(),border_radius=20)
            surface.blit(sh,(rr.x-12,rr.y+10))
        bg=tuple(int(C.BG_CARD[i]+(C.BG_CARD_HOV[i]-C.BG_CARD[i])*t) for i in range(3))
        draw_panel(surface,rr,color=bg,radius=18,border_color=col if t>0.05 else C.GRAY_DARK,alpha=225+int(30*t))
        # Accent bar
        if t>0.01:
            bs=pygame.Surface((4,int(rr.h*0.6*t)),pygame.SRCALPHA)
            bs.fill((*col,int(220*t)))
            surface.blit(bs,(rr.x+2,rr.y+(rr.h-bs.get_height())//2))
        # Icon
        draw_glow_circle(surface,col,(rr.x+42,rr.y+44),16,32,int(80*t+30))
        pygame.draw.circle(surface,col,(rr.x+42,rr.y+44),16)
        # Name
        nf=Fonts.get(22,bold=True)
        surface.blit(nf.render(p["name"],True,C.WHITE),(rr.x+70,rr.y+28))
        # Tags
        tx=rr.x+70
        for tt,tc in p["tags"]: tx+=draw_tag(surface,tt,tx,rr.y+60,tc)
        # Desc
        df=Fonts.get(16)
        for li,line in enumerate(p["desc"].split("\n")):
            surface.blit(df.render(line,True,C.GRAY_LIGHT),(rr.x+24,rr.y+100+li*22))
        if t>0.5:
            hint=Fonts.render("Click to launch →",15,col)
            hs=pygame.Surface((hint.get_width(),hint.get_height()),pygame.SRCALPHA)
            hs.blit(hint,(0,0)); hs.set_alpha(int(255*(t-0.5)*2))
            surface.blit(hs,(rr.right-hint.get_width()-18,rr.bottom-30))

    def get_action(self):
        a=self._action; self._action=None; return a


class PresetSimScreen:
    def __init__(self,pid):
        self.pid=pid
        self.preset=next(p for p in PRESETS if p["id"]==pid)
        self._t=0.0; self._action=None; self._paused=False; self._trail=True
        self._pends=[]; self._chains=[]; self._extra={}
        self._build(pid)
        W,H=SW(),SH()
        cx=W-260
        self.btn_back  = Button(30,22,110,42,"← Back",  text_color=C.GRAY_LIGHT,font_size=18,radius=9)
        self.btn_pause = Button(cx,H-160,220,44,"⏸ Pause", text_color=C.BLUE,  font_size=18,radius=10)
        self.btn_reset = Button(cx,H-105,220,44,"↺ Reset",  text_color=C.GOLD,  font_size=18,radius=10)
        self.btn_trail = Button(cx,H-50, 220,44,"◉ Trail: ON",text_color=C.GREEN,font_size=16,radius=10)
        self.sl_gravity= Slider(cx,H-230,220,100,2500,980,"Gravity",C.BLUE)
        self.sl_damping= Slider(cx,H-295,220,0.0,0.02,0.002,"Damping",C.PURPLE)

    def _build(self,pid):
        W,H=SW(),SH(); cx,cy=W//2,H//2-60
        if pid=="simple":
            n=PendulumNode(angle=math.pi*0.7,length=int(H*0.32),mass=2.0,damping=0.003,color=C.BLUE)
            self._chains=[PendulumChain(cx,int(H*0.15),[n])]
        elif pid=="double":
            L=int(H*0.26)
            self._pends=[DoublePendulum(cx,int(H*0.18),L1=L,L2=L,m1=1.5,m2=1.0,
                                        a1=math.pi*0.6,a2=math.pi*0.6+0.01,
                                        damping=0.0005,color1=C.BLUE,color2=C.PURPLE)]
        elif pid=="triple":
            L=int(H*0.19)
            n1=PendulumNode(angle=math.pi/2,     length=L,mass=1.5,damping=0.001,color=C.BLUE)
            n2=PendulumNode(angle=math.pi/2+0.1, length=int(L*0.85),mass=1.2,damping=0.001,color=C.PURPLE)
            n3=PendulumNode(angle=math.pi/2+0.2, length=int(L*0.7), mass=1.0,damping=0.001,color=C.GOLD)
            n1.children=[n2]; n2.children=[n3]
            self._chains=[PendulumChain(cx,int(H*0.12),[n1])]
            self._extra["nodes"]=[n1,n2,n3]
        elif pid=="coupled":
            L=int(H*0.3)
            n1=PendulumNode(angle=math.pi/3, length=L,mass=2.0,damping=0.005,color=C.BLUE)
            n2=PendulumNode(angle=-math.pi/4,length=L,mass=1.5,damping=0.003,color=C.CYAN)
            self._chains=[PendulumChain(cx-int(W*0.14),int(H*0.15),[n1]),
                          PendulumChain(cx+int(W*0.14),int(H*0.15),[n2])]
        elif pid=="harmonograph":
            L=int(H*0.26)
            n1=PendulumNode(angle=math.pi/2.3,length=L,mass=1.0,damping=0.001,color=C.PINK)
            n2=PendulumNode(angle=math.pi/3,  length=int(L*0.88),mass=1.0,damping=0.0015,color=C.GOLD)
            self._chains=[PendulumChain(cx,int(H*0.14),[n1]),
                          PendulumChain(cx,int(H*0.14),[n2])]
            self._extra["harmo"]=True; self._extra["dtrl"]=deque(maxlen=MAX_TRAIL)
        elif pid=="multi_chaos":
            L=int(H*0.24)
            cols=[(C.BLUE,C.PURPLE),(C.CYAN,C.PINK),(C.GOLD,C.GREEN),(C.PINK,C.BLUE),(C.PURPLE,C.GOLD)]
            for i in range(5):
                off=i*0.007
                c1,c2=cols[i]
                self._pends.append(DoublePendulum(cx,int(H*0.18),L1=L,L2=L,m1=1,m2=1,
                                                   a1=math.pi/2+off,a2=math.pi/2+off*1.3,
                                                   damping=0.0002,color1=c1,color2=c2))

    def handle_event(self,event):
        if self.btn_back.on_click(event):  self._action="presets"
        if self.btn_pause.on_click(event):
            self._paused=not self._paused
            self.btn_pause.text="▶ Resume" if self._paused else "⏸ Pause"
        if self.btn_reset.on_click(event): self._reset()
        if self.btn_trail.on_click(event):
            self._trail=not self._trail
            self.btn_trail.text="◉ Trail: ON" if self._trail else "○ Trail: OFF"
            self.btn_trail.text_color=C.GREEN if self._trail else C.GRAY
        self.sl_gravity.handle_event(event); self.sl_damping.handle_event(event)

    def _reset(self):
        pid=self.pid; W,H=SW(),SH(); cx=W//2
        if pid=="simple":    self._chains[0].reset([math.pi*0.7])
        elif pid=="double":  self._pends[0].reset()
        elif pid=="triple":
            for n in self._extra.get("nodes",[]): n.angle_vel=0.0; n.trail.clear()
        elif pid=="coupled": self._chains[0].reset([math.pi/3]); self._chains[1].reset([-math.pi/4])
        elif pid=="harmonograph":
            self._chains[0].reset([math.pi/2.3]); self._chains[1].reset([math.pi/3])
            self._extra["dtrl"].clear()
        elif pid=="multi_chaos":
            for i,dp in enumerate(self._pends):
                off=i*0.007; dp.reset(math.pi/2+off,math.pi/2+off*1.3)

    def update(self,dt):
        self._t+=dt
        m=pygame.mouse.get_pos()
        for btn in [self.btn_back,self.btn_pause,self.btn_reset,self.btn_trail]: btn.update(dt,m)
        if not self._paused:
            A.GRAVITY=self.sl_gravity.value; damp=self.sl_damping.value
            for c in self._chains:
                def _sd(n): n.damping=damp; [_sd(ch) for ch in n.children]
                for n in c.nodes: _sd(n)
                c.step(dt)
            for dp in self._pends: dp.damping=damp; dp.step(dt)
            if self._extra.get("harmo") and len(self._chains)>=2:
                x=self._chains[0].nodes[0].x; y=self._chains[1].nodes[0].y
                self._extra["dtrl"].append((x,y))

    def draw(self,surface):
        W,H=SW(),SH()
        surface.fill(C.BG)
        for x in range(0,W,55):
            for y in range(0,H,55):
                pygame.draw.circle(surface,(20,20,40),(x,y),1)
        for c in self._chains: self._draw_chain(surface,c)
        for dp in self._pends: self._draw_dp(surface,dp)
        if self._extra.get("harmo") and self._trail:
            draw_trail_fast(surface,self._extra["dtrl"],C.PINK,max_width=2)
        self._draw_panel(surface)
        for btn in [self.btn_back,self.btn_pause,self.btn_reset,self.btn_trail]: btn.draw(surface,accent=C.BLUE)
        self.sl_gravity.draw(surface); self.sl_damping.draw(surface)
        if self._paused:
            bd=Fonts.render("  ⏸  PAUSED  ",24,C.GOLD,bold=True)
            bw,bh=bd.get_width()+10,bd.get_height()+8
            pygame.draw.rect(surface,C.BG_CARD,(W//2-bw//2,18,bw,bh),border_radius=8)
            pygame.draw.rect(surface,C.GOLD,(W//2-bw//2,18,bw,bh),width=1,border_radius=8)
            surface.blit(bd,(W//2-bw//2+5,21))
        ft=Fonts.render("Made by Noor Ul Amin  •  PendulumSim v2.0",14,C.GRAY)
        surface.blit(ft,ft.get_rect(centerx=W//2,bottom=H-8))

    def _draw_chain(self,surface,chain):
        def rec(node,px,py):
            bx,by=node.bob_pos(px,py)
            if self._trail and len(node.trail)>1: draw_trail_fast(surface,node.trail,node.color,3)
            draw_rod(surface,(px,py),(bx,by),color=C.GRAY_LIGHT,width=2)
            draw_bob(surface,(bx,by),node.color,node.mass,glow=True)
            for ch in node.children: rec(ch,bx,by)
        draw_pivot(surface,(chain.pivot_x,chain.pivot_y))
        for n in chain.nodes: rec(n,chain.pivot_x,chain.pivot_y)

    def _draw_dp(self,surface,dp):
        if self._trail:
            draw_trail_fast(surface,dp.trail1,dp.color1,2)
            draw_trail_fast(surface,dp.trail2,dp.color2,3)
        draw_pivot(surface,(dp.pivot_x,dp.pivot_y))
        draw_rod(surface,(dp.pivot_x,dp.pivot_y),(dp.x1,dp.y1),color=C.GRAY_LIGHT,width=2)
        draw_bob(surface,(dp.x1,dp.y1),dp.color1,mass=1.5,glow=True)
        draw_rod(surface,(dp.x1,dp.y1),(dp.x2,dp.y2),color=C.GRAY_LIGHT,width=2)
        draw_bob(surface,(dp.x2,dp.y2),dp.color2,mass=1.0,glow=True)

    def _draw_panel(self,surface):
        W,H=SW(),SH()
        pr=pygame.Rect(W-280,60,260,H-80)
        draw_panel(surface,pr,color=C.BG_PANEL,radius=18,border_color=self.preset["color"],alpha=215)
        tf=Fonts.get(22,bold=True)
        surface.blit(tf.render(self.preset["name"],True,self.preset["color"]),(pr.x+16,pr.y+16))
        df=Fonts.get(16)
        for li,line in enumerate(self.preset["desc"].split("\n")):
            surface.blit(df.render(line,True,C.GRAY_LIGHT),(pr.x+16,pr.y+50+li*22))
        sf=Fonts.get(15)
        stats=[("Time",f"{self._t:.1f}s"),("Gravity",f"{self.sl_gravity.value:.0f}"),
               ("Damping",f"{self.sl_damping.value:.4f}"),("Trail","ON" if self._trail else "OFF")]
        y=pr.y+100
        for lbl,val in stats:
            surface.blit(sf.render(lbl,True,C.GRAY),(pr.x+16,y))
            v=sf.render(val,True,C.WHITE); surface.blit(v,(pr.right-v.get_width()-16,y))
            pygame.draw.line(surface,C.GRAY_DARK,(pr.x+16,y+20),(pr.right-16,y+20)); y+=30

    def get_action(self):
        a=self._action; self._action=None; return a
