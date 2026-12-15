"""Skyfold flight physics and pixel-art rendering."""
import math
import random
import pygame as pg

W, H = 480, 600
X, R = 116, 15
WIDTH, GAP = 78, 172
SPEED, GRAVITY, FLAP = 150, 950, -310
DT = 1 / 60
INK, WHITE = '#161931', '#fff6eb'


class Flight:
    def __init__(self):
        self.y, self.v = H / 2, 0
        self.score = 0
        self.scroll = 0
        self.alive = True
        self.passed = None
        self.gates = [[344, 278]]
        for _ in range(3):
            self.add_gate()

    def add_gate(self):
        x, center = self.gates[-1]
        self.gates.append([x + 266, random.randint(max(135, center - 135),
                                                   min(H - 135, center + 135))])

    def inputs(self):
        x, center = self.gates[0]
        return max(0, x - X), center - self.y, self.v

    def tick(self, flap):
        if not self.alive:
            return
        if flap:
            self.v = FLAP
        self.v = min(480, self.v + GRAVITY * DT)
        self.y += self.v * DT
        self.scroll += SPEED * DT
        if self.passed:
            self.passed[0] -= SPEED * DT
        for gate in self.gates:
            gate[0] -= SPEED * DT
        x, center = self.gates[0]
        if self.y <= R or self.y >= H - R:
            self.alive = False
        elif x <= X + R and x + WIDTH >= X - R and abs(self.y - center) >= GAP/2 - R:
            self.alive = False
        elif x + WIDTH < X - R:
            self.score += 1
            self.passed = self.gates.pop(0)
            self.add_gate()


def sky():
    s = pg.Surface((240,300))
    rng = random.Random(4)
    for y in range(300):
        s.fill(pg.Color('#58c7e4').lerp('#bbf6e6',y/300),(0,y,240,1))
    for x,y in [(14,80),(108,49),(178,121),(85,190),(212,67)]:
        for dx,dy,r in [(0,0,6),(9,-4,10),(19,-1,7),(26,1,4)]:
            pg.draw.circle(s,'#defcf2',(x+dx,y+dy),r)
        s.fill('#defcf2',(x-4,y,33,5))
    for x in range(0,265,13):
        pg.draw.circle(s,'#faffdc',(x,253),rng.randint(19,37))
    s.fill('#faffdc',(0,250,240,50))
    for x in range(-4,240,13):
        y = rng.randint(238,265)
        s.fill('#99d6c2',(x,y,16,50))
        s.fill('#c6edd2',(x+1,y+1,12,48))
        for i in range(x+3,x+12,4):
            for j in range(y+3,278,5):
                s.fill('#9edec9',(i,j,2,3))
    for base,color,shade in [(281,'#64cb90','#89e69c'),(296,'#36af83','#68d781')]:
        for x in range(0,260,12):
            r = rng.randint(10,20)
            pg.draw.circle(s,color,(x,base),r+1)
            pg.draw.circle(s,shade,(x,base),r-1)
            pg.draw.circle(s,color,(x,base+4),r-2)
    return pg.transform.scale(s,(W,H))


def gate(s,x,center):
    for upper in (True,False):
        edge = center + (-GAP//2 if upper else GAP//2)
        for rim in (False,True):
            left = x if rim else x+5
            w = WIDTH if rim else WIDTH-10
            h = 32 if rim else (edge if upper else H-edge)
            top = edge-h if upper else edge
            s.fill('#233e40',(left,top,w,h))
            for i,c in [(3,'#427d44'),(6,'#86c744'),(10,'#c9f969'),(15,'#e8ff9a'),
                        (19,'#b4eb50'),(25,'#9adb44'),(34,'#84c53a'),(w-20,'#65b039'),
                        (w-12,'#489442'),(w-6,'#83c742')]:
                s.fill(c,(left+i,top+3,w-i-3,h-6))
            if rim:
                s.fill('#dafa80',(left+4,top+3,w-8,3))
                s.fill('#477d3a',(left+4,top+h-6,w-8,3))
                s.fill('#315c3d',(x+8,top-4 if upper else top+h,WIDTH-16,4))


def bird(s,g):
    b=pg.Surface((24,20),pg.SRCALPHA)
    dark='#332548'
    def oval(x,y,w,h,color):
        pg.draw.ellipse(b,dark,(x,y,w,h))
        pg.draw.ellipse(b,color,(x+1,y+1,w-2,h-2))
    pg.draw.polygon(b,dark,[(7,10),(0,8),(2,14),(8,15)])
    pg.draw.polygon(b,'#f58b74',[(6,11),(1,9),(3,13),(6,14)])
    oval(8,1,5,7,'#ffd756')
    oval(5,2,6,6,'#ff9874')
    oval(4,4,17,15,'#9a65df')
    pg.draw.ellipse(b,'#c19aff',(6,5,12,8))
    pg.draw.ellipse(b,'#fff1ce',(9,10,10,7))
    oval(14,6,6,7,'white')
    b.fill(dark,(17,8,2,4))
    b.fill('white',(17,8,1,1))
    b.fill('#ff7880',(12,12,3,2))
    oval(17,11,7,4,'#ffb638')
    wing=9+round(2*math.sin(g.scroll/13))
    oval(2,wing,10,6,'#7452ba')
    b.fill('#dfbeff',(4,wing+1,5,2))
    b=pg.transform.rotate(pg.transform.scale(b,(54,45)), -g.v/13)
    s.blit(b,b.get_rect(center=(X,round(g.y))))


DIGITS=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717']


def draw(screen, bg, game):
    screen.blit(bg,(0,0))
    screen.set_clip((0,0,W,H))
    for x,y in ([game.passed] if game.passed else [])+game.gates:
        gate(screen,round(x),y)
    bird(screen,game)
    digits=str(game.score)
    for border,color in [(3,INK),(0,WHITE)]:
        for k,d in enumerate(digits):
            for j,row in enumerate(DIGITS[int(d)]):
                for i in range(3):
                    if int(row) & (4>>i):
                        screen.fill(color,(244-16*len(digits)+k*32+i*8-border,
                                           40+j*8-border,8+2*border,8+2*border))
    screen.set_clip(None)
    screen.fill('#f8df9a',(0,H,W,110))
    screen.fill('#2c4933',(0,H,W,23))
    screen.fill('#85c63e',(0,H+3,W,17))
    for i in range(-40,W+40,32):
        x=i-round(game.scroll)%32
        pg.draw.polygon(screen,'#caf467',[(x,H+3),(x+14,H+3),(x,H+19),(x-14,H+19)])
