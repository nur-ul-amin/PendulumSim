"""
menu.py — Animated main menu
PendulumSim | Made by Noor Ul Amin
"""
import pygame, math, random
import assets as A
from assets import C, Fonts
from ui import Button, draw_panel
from renderer import gradient_text, draw_glow_circle

def SW(): return A.WINDOW_W
def SH(): return A.WINDOW_H

class Particle:
    def __init__(self):
        self.reset()
    def reset(self):
        self.x = random.uniform(0, SW())
        self.y = random.uniform(0, SH())
        self.vx = random.uniform(-18,18)
        self.vy = random.uniform(-35,-8)
        self.r  = random.uniform(1.2,3.5)
        self.alpha = random.uniform(30,130)
        self.color = random.choice([C.BLUE,C.PURPLE,C.CYAN])
        self.life  = 1.0
        self.decay = random.uniform(0.08,0.25)
    def update(self,dt):
        self.x+=self.vx*dt; self.y+=self.vy*dt; self.life-=self.decay*dt
        if self.life<=0 or self.y<-10: self.reset(); self.y=SH()+5
    def draw(self,surface):
        a=int(self.alpha*self.life)
        s=pygame.Surface((int(self.r*2+2),int(self.r*2+2)),pygame.SRCALPHA)
        pygame.draw.circle(s,(*self.color,a),(int(self.r+1),int(self.r+1)),int(self.r))
        surface.blit(s,(int(self.x-self.r),int(self.y-self.r)))

class DemoPend:
    def __init__(self,cx,cy,arms):
        self.cx,self.cy=cx,cy; self.arms=arms
        self.angles=[math.pi/2+i*0.3 for i in range(len(arms))]
        self.vels=[0.0]*len(arms)
    def update(self,dt):
        for i,(L,_) in enumerate(self.arms):
            a=-(200/L)*math.sin(self.angles[i])-0.002*self.vels[i]
            self.vels[i]+=a*dt; self.angles[i]+=self.vels[i]*dt
    def draw(self,surface):
        px,py=self.cx,self.cy
        for i,(L,col) in enumerate(self.arms):
            bx=px+L*math.sin(self.angles[i]); by=py+L*math.cos(self.angles[i])
            s=pygame.Surface((SW(),SH()),pygame.SRCALPHA)
            pygame.draw.line(s,(*col,55),(int(px),int(py)),(int(bx),int(by)),2)
            surface.blit(s,(0,0))
            draw_glow_circle(surface,col,(bx,by),6,18,65)
            px,py=bx,by

class MenuScreen:
    def __init__(self):
        self._t=0.0
        self._parts=[Particle() for _ in range(80)]
        W,H=SW(),SH()
        self._demos=[
            DemoPend(int(W*0.12),int(H*0.25),[(130,C.BLUE),(110,C.PURPLE)]),
            DemoPend(int(W*0.88),int(H*0.25),[(120,C.CYAN),(95,C.PINK)]),
            DemoPend(W//2,       int(H*0.12),[(85,C.GOLD)]),
        ]
        cx=W//2; bw,bh=360,64
        self.btn_build  = Button(cx-bw//2, H//2+10, bw,bh,"⚙   Build Your Own",
                                 text_color=C.BLUE,  font_size=24,radius=15)
        self.btn_preset = Button(cx-bw//2, H//2+90, bw,bh,"✦   Preset Pendulums",
                                 text_color=C.PURPLE,font_size=24,radius=15)
        self.btn_exit   = Button(cx-bw//2, H//2+170,bw,bh,"✕   Exit",
                                 text_color=C.DANGER,font_size=24,radius=15)
        self._action=None

    def handle_event(self,event):
        if self.btn_build.on_click(event):  self._action="build"
        if self.btn_preset.on_click(event): self._action="presets"
        if self.btn_exit.on_click(event):   self._action="exit"

    def update(self,dt):
        self._t+=dt
        m=pygame.mouse.get_pos()
        for btn in [self.btn_build,self.btn_preset,self.btn_exit]: btn.update(dt,m)
        for p in self._parts: p.update(dt)
        for d in self._demos: d.update(dt)

    def draw(self,surface):
        W,H=SW(),SH()
        surface.fill(C.BG)
        for x in range(0,W,55):
            for y in range(0,H,55):
                pygame.draw.circle(surface,C.BG_CARD,(x,y),1)
        for p in self._parts: p.draw(surface)
        for d in self._demos: d.draw(surface)

        # Title panel
        pr=pygame.Rect(W//2-400,H//2-240,800,210)
        draw_panel(surface,pr,color=C.BG_PANEL,radius=28,border_color=C.BLUE,alpha=210)
        tf=Fonts.get(76,bold=True)
        gradient_text(surface,"PendulumSim",tf,(W//2,H//2-170),C.BLUE,C.PURPLE)
        sub=Fonts.render("Interactive Physics Simulator  •  Made by Noor Ul Amin",24,C.GRAY_LIGHT)
        surface.blit(sub,sub.get_rect(centerx=W//2,top=H//2-100))
        # pulse dots
        p=abs(math.sin(self._t*2))
        for ox in [-320,320]:
            draw_glow_circle(surface,C.CYAN,(W//2+ox,H//2-170),
                             int(5+3*p),22,int(130*p))

        for btn,acc in [(self.btn_build,C.BLUE),(self.btn_preset,C.PURPLE),(self.btn_exit,C.DANGER)]:
            btn.draw(surface,accent=acc)

        ver=Fonts.render("v2.0  •  F11 = Fullscreen  •  ESC = Back to menu",15,C.GRAY)
        surface.blit(ver,ver.get_rect(centerx=W//2,bottom=H-12))

    def get_action(self):
        a=self._action; self._action=None; return a
