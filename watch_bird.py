"""Watch the trained Skyfold neuron fly with live sensor guides."""
import argparse
import importlib.util
import math
from pathlib import Path
import webbrowser
import pygame as pg
import main as game
import brain

DARK, WHITE = "#172039", "#f5f9ff"
BLUE, PINK, GOLD = "#51d9ff", "#ff85b8", "#ffd055"


def connect(folder):
    if folder is None:
        return None
    path = folder.expanduser().resolve()
    try:
        if not all((path / f).is_file() for f in ("neuronscope.py", "NeuronScope.html")):
            raise FileNotFoundError
        spec = importlib.util.spec_from_file_location("neuronscope", path / "neuronscope.py")
        ns = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ns)
        layer = ns.dense([[brain.w1, brain.w2, brain.w3]], [brain.bias],
                         "sigmoid", ["Flap score"], "Flight")
        model = dict(name=f"Skyfold · Flap at {brain.threshold:.0%}",
                     inputs=["Distance / 300", "Offset / 600", "Velocity / 480"],
                     layers=[layer], decision="none")
        return ns.Inspector(model, open_browser=False)
    except Exception as exc:
        print(f"NeuronScope unavailable ({type(exc).__name__}). Continuing with game sensors.")


def open_scope(view):
    if view is not None:
        try:
            if webbrowser.open(view.url):
                return
        except (OSError, webbrowser.Error):
            pass
        print("Could not open NeuronScope in a browser. Press I to try again.")


def observe(flight, view):
    raw = flight.inputs()
    # Only brain.decide controls flight. Check the displayed score against it.
    flap = brain.decide(*raw)
    x1, x2, x3 = raw[0]/300, raw[1]/600, raw[2]/480
    z = x1*brain.w1 + x2*brain.w2 + x3*brain.w3 + brain.bias
    score = 1/(1+math.exp(-z))
    if type(flap) is not bool or flap != (score >= brain.threshold):
        raise ValueError("The inspector calculation disagrees with brain.decide(). Check brain.py.")
    if view is not None:
        view.capture([x1, x2, x3], [[score]])
    return flap, score


def guides(screen, flight):
    x, y = game.X, round(flight.y)
    d, off, v = flight.inputs()
    edge = x + round(d)
    center = flight.gates[0][1]
    # Move the offset guide beside the bird when the pipe is directly overhead.
    ox = max(x+36, edge)
    vx = x-36
    def line(a,b,color):
        pg.draw.line(screen,DARK,a,b,5)
        pg.draw.line(screen,color,a,b,3)
    def dot(pos,color):
        pg.draw.circle(screen,DARK,pos,6)
        pg.draw.circle(screen,color,pos,4)
    def arrow(ax, end, color):
        if abs(y-end)<10:
            dot((ax,end),color)
            return
        sign = 1 if end>y else -1
        for size,ink in [(7,DARK),(5,color)]:
            pg.draw.polygon(screen,ink,[(ax,end-sign*(0 if size==7 else 2)),(ax-size,end-sign*(13 if size==7 else 11)),
                                        (ax+size,end-sign*(13 if size==7 else 11))])
    # Horizontal distance to the leading edge, zero inside the pipe.
    if d>0:
        line((x,y),(edge,y),BLUE)
        dot((edge,y),BLUE)
    if ox>edge:
        pg.draw.line(screen,DARK,(x,y),(ox,y),2)
    # Vertical displacement to opening center.
    line((ox,y),(ox,center),PINK)
    line((ox-8,center),(ox+8,center),PINK)
    arrow(ox,center,PINK)
    # Vertical velocity: 1 screen pixel per 4 px/s, positive down.
    end = max(4,min(game.H-4,y+round(v/4)))
    line((x-18,y),(vx,y),GOLD)
    line((vx,y),(vx,end),GOLD)
    arrow(vx,end,GOLD)
    game.bird(screen,flight)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scope", type=Path, help="Load NeuronScope from a trusted directory")
    p.add_argument("--seed", type=int, help="Repeat a course on reset")
    p.add_argument("--spacing", action="store_true", help="Randomize spacing too")
    p.add_argument("--classic", action="store_true", help="Use original pipe rules")
    args = p.parse_args()
    if args.classic and args.spacing:
        p.error("Choose --classic or --spacing.")
    if not args.classic:
        from random_pipes import RandomFlight

    def new_flight():
        if args.classic:
            if args.seed is not None:
                game.random.seed(args.seed)
            return game.Flight()
        return RandomFlight(args.seed, args.spacing)

    pg.display.init()
    pg.font.init()
    screen = pg.display.set_mode((game.W,game.H+138))
    pg.display.set_caption("Skyfold")
    fonts = {n:pg.font.Font(None,n) for n in (17,18,20,23,24)}
    clock, bg = pg.time.Clock(), game.sky()
    view = connect(args.scope)

    def text(value,x,y,size=20,color=WHITE):
        label = fonts[size].render(value,True,color)
        screen.blit(label,label.get_rect(center=(x,y)))

    try:
        flight = new_flight()
        paused, lines, best = True, True, 0
        flap,score = observe(flight,view)
        open_scope(view)
        while True:
            step = False
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    return
                if event.type != pg.KEYDOWN:
                    continue
                key = event.key
                if key == pg.K_ESCAPE:
                    return
                if key == pg.K_r:
                    flight = new_flight()
                    flap,score = observe(flight,view)
                    paused = True
                elif key in (pg.K_SPACE,pg.K_p):
                    paused = not paused
                elif key == pg.K_s:
                    paused,step = True,True
                elif key == pg.K_l:
                    lines = not lines
                elif key == pg.K_i:
                    open_scope(view)
            if flight.alive and (step or not paused):
                flight.tick(flap)
                best = max(best,flight.score)
                if flight.alive:
                    flap,score = observe(flight,view)

            game.draw(screen,bg,flight)
            if lines:
                screen.set_clip((0,0,game.W,game.H))
                guides(screen,flight)
                screen.set_clip(None)
            status = "GAME OVER" if not flight.alive else ("PAUSED" if paused else "LIVE")
            pg.draw.rect(screen,DARK,(10,10,102,26),border_radius=7)
            text(status,61,24,18,GOLD if status!="LIVE" else BLUE)
            pg.draw.rect(screen,DARK,(369,10,101,26),border_radius=7)
            text(f"BEST  {best}",419,24,18)
            base=game.H+23
            screen.fill(DARK,(0,base,game.W,115))
            for i,(name,val,c) in enumerate(zip(("DISTANCE","OFFSET","VELOCITY"),
                                                  flight.inputs(),(BLUE,PINK,GOLD))):
                cx=80+160*i
                text(name,cx,base+15,18,c)
                text(f"{val:+.1f} px/s" if i==2 else (f"{val:+.1f} px" if i else f"{val:.1f} px"),
                     cx,base+38,24)
            screen.fill("#273652",(0,base+54,game.W,33))
            if flight.alive:
                text(f"Flap score  {score:.2%}",92,base+71)
                text(f"Threshold  {brain.threshold:.0%}",260,base+71)
                text("FLAP" if flap else "GLIDE",409,base+71,23,GOLD if flap else BLUE)
            else:
                text("R to restart",240,base+71,18)
            scope_key = "    I Scope" if view is not None else ""
            text(f"Space Play/pause    S Step    L Lines{scope_key}    R Reset    Esc Quit",
                 240,base+101,17,"#c5d6eb")
            pg.display.flip()
            clock.tick(60)
    finally:
        if view is not None:
            view.close()
        pg.quit()


if __name__=="__main__":
    main()
