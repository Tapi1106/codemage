"""Vedlejší filmové postavy: stařešina, učitel, pekařka, kovář, kupec, strážný, vesničan, měšťanka a námořník.

Stavebnice (tělo, hábit, hlava, hůl) je v people_sculpt.py. Tady jsou další oděvy (kalhoty, zástěra, vesta, plášť, zbroj,
pokrývky hlavy, vousy) a hlavně lidé: každý má vlastní průřez trupu (Person.build), lebku (Head, odchylky od SKULL) a tvář
(slovník, který čte film/people.py). Barvy a znaky jsou podle spritů, viz LOOKS v tools/art/characters.py.

Vesničan a měšťanka jsou přebarvitelní: kresba používá místa *cloth, *trim, *hair, *skin, *under a *hat a díly oblečení patří
do skupin (st.group). Podoby (looks) vybírají barvy a skupiny; podoba 0 je postava ze hry, další jsou obyvatelé v pozadí.
"""
from __future__ import annotations

import numpy as np

from people_sculpt import (COLS, INK, TAU, Bench, Clay, Head, Person, belt, bind, boot, capelet, collar, gauss, hand, hat, hood, put,
                           robe, skirt, sleeve, smooth, spline, staff, tone, torso_weights, unit, waist)

FRONT = np.pi/2


# ============================================================================================================ oděvy
def on_torso(p, a, z, out):
    """Bod nad povrchem trupu: úhel (π/2 = vpředu, 0 = k ruce a), výška, odstup."""
    wide, deep, fore = waist(p)
    c, s = np.cos(a), np.sin(a)
    c, s = np.sign(c)*abs(c)**.92, np.sign(s)*abs(s)**.92
    return np.stack(np.broadcast_arrays(c*(wide(z)+out), z, s*(deep(z)+out)+fore(z)), -1)


def angle_on(p, x, z, d):
    wide, deep, fore = waist(p)
    return np.arctan2((d-fore(z))/deep(z), x/wide(z))


def off_front(a):
    """Odchylka úhlu od předku (0 … π)."""
    return abs(np.angle(np.exp(1j*(a-FRONT))))


def waisted(p):
    """Výška opasku."""
    return p.bones["belly"][2]+4.2


def trousers(st, p, tag, cloth, low=12., thigh=4.3, knee=5.1, hem=4.6, cuff=None):
    """Nohavice od boků po botu: u kolene se láme, nad botou se skládá. hem = šířka dole. Stehno (thigh) kryje suknice, je
    užší než koleno, aby v sedu a kleku neprošlo látkou."""
    s = 1 if tag == "a" else -1
    x0, zh, zk = s*p.dims["hip_w"], p.dims["hips"]-1, p.dims["hips"]-1-p.dims["thigh"]
    n = 24
    a = np.arange(n)*TAU/n
    zs = np.concatenate((np.linspace(zh+3, zk+4, 7), np.linspace(zk+2.5, zk-3, 4), np.linspace(zk-5.5, low, 8)))

    def crease(a, z):
        bend, stack = gauss((z-zk, 4)), smooth(low+8, low, z)
        return (np.sin(a*3+z*.12)*(1-bend)*(1-stack)*.7+np.sin((z-zk)*1.3+np.sin(a))*bend*(.5-.5*np.sin(a))
                + np.sin(z*1.35+1.2*np.sin(a+s))*stack)
    rows = []
    for z in zs:
        r = np.interp(z, (low, zk-6, zk, zh-6, zh+3), (hem, (hem+knee)/2+.2, knee, thigh, thigh*.98))+.5*crease(a, z)
        rows.append(np.stack((x0+np.cos(a)*r, np.full(n, z), np.interp(z, (low, zk, zh), (-1.6, .3, 0))+np.sin(a)*r*1.04), 1))

    def paint(x, z, d):
        a = np.arctan2(d, x-x0)
        ink = tone(cloth, 1.55+.7*crease(a, z)+.35*np.sin(a)-.5*smooth(4, 7, -(x-x0)*s)-.5*smooth(low+1.5, low, z), x+.6*d, z)
        return put(z < low+2.4, tone(cuff, 1.9+.6*crease(a, z), x+d, z), ink) if cuff else ink
    keys = [(-(zh+3), "pelvis"), (-(zh-5), f"thigh_{tag}"), (-(zk+4.5), f"thigh_{tag}"), (-zk, f"knee_{tag}"), (-(zk-4.5), f"shin_{tag}"),
            (-low, f"shin_{tag}")]
    st.ring(lambda q: bind(keys, -q[..., 1]), paint, np.array(rows))


def rolled(st, p, tag, cloth, size=1.0, low=2.0):
    """Vyhrnutý rukáv: nabraná hlavice a silná rolka nad loktem (low = o kolik nad loktem končí)."""
    s = 1 if tag == "a" else -1
    x0, z0, end = s*p.arm_x, p.shoulder, p.elbow+low
    n = 36
    a = np.arange(n)*TAU/n
    k = size*p.dims["upper"][0]/9
    prof = [(z0+3.0, .6), (z0+2.5, 3.2), (z0+1.6, 4.7), (z0, 5.4), (z0-2.5, 5.7), (z0-5, 5.7), (end+5.5, 5.5), (end+4.2, 5.2),
            (end+4.0, 5.9), (end+3.2, 6.3), (end+2.2, 6.0), (end+2.0, 5.7), (end+1.7, 6.1), (end+.8, 6.2), (end, 5.6)]

    def shift(z):
        return -s*2.2*smooth(z0-10, z0+4, z)

    def fold(a, z):
        return np.sin(a*5+.9*np.sin(a*2+1)+z*.2)
    rows = []
    for z, r in prof:
        wave = .45*fold(a, z)*smooth(z0+3, z0, z)
        rows.append(np.stack((x0+shift(z)+np.cos(a)*(r*k+wave), np.full(n, z), np.sin(a)*(r*k*1.05+wave)), 1))

    def paint(x, z, d):
        a = np.arctan2(d, x-x0-shift(z))
        roll = 1.9+.5*np.sin(a*7+z)-1.1*gauss((z-end-2.05, .35))-.6*smooth(end+.8, end, z)
        arm = 1.65+.6*fold(a, z)-.6*gauss((z-end-4.6, .7))-.35*smooth(.4, -.9, np.cos(a)*s)
        return tone(cloth, np.where(z < end+4.1, roll, arm), x+.6*d, z)
    keys = [(-(z0+4.5), f"sh_{tag}"), (-(z0-5), f"upper_{tag}"), (-(end+3), f"upper_{tag}"), (-(end-3), f"el_{tag}")]
    st.cover(lambda q: bind(keys, -q[..., 1]), paint, np.array(rows), .8*k, lambda x, z, d: tone(cloth, .4, x+d, z))


def layer(st, p, paint, z0, z1, gap, out=1.0, n=64, rows=16, thick=.7):
    """Druhá vrstva na trupu (vesta, svrchník): od okraje k okraji dokola přes záda. gap(t) = půlúhel rozevření vpředu
    pro t = 0 nahoře … 1 dole."""
    grid = []
    for t in np.linspace(0, 1, rows):
        a = np.linspace(FRONT+gap(t), FRONT+TAU-gap(t), n)
        grid.append(on_torso(p, a, z0+(z1-z0)*t, out))
    st.cloth(torso_weights(p), paint, np.array(grid), thick)


def bib(st, p, paint, z0, z1, half, out=1.2, n=16, rows=12, thick=.7):
    """Náprsní díl zástěry: half(t) = půlúhel přední plochy, t = 0 nahoře."""
    grid = [on_torso(p, np.linspace(FRONT-half(t), FRONT+half(t), n), z0+(z1-z0)*t, out) for t in np.linspace(0, 1, rows)]
    st.cloth(torso_weights(p), paint, np.array(grid), thick)


def strap(st, p, paint, spots, wide=1.3, out=1.4, count=26):
    """Popruh přes trup: spots = (úhel ve stupních, výška od ramen); leží na povrchu."""
    path = spline([(a, z, 0) for a, z in spots], count)
    centre = on_torso(p, np.radians(path[:, 0]), p.top+path[:, 1], out)
    normal = unit(on_torso(p, np.radians(path[:, 0]), p.top+path[:, 1], out+1)-centre)
    way = unit(np.gradient(centre, axis=0))
    side = unit(np.cross(way, normal))
    ring = [centre+side*wide*a+normal*b for a, b in ((-1, -.3), (-.9, .35), (0, .5), (.9, .35), (1, -.3), (0, -.5))]
    st.ring(torso_weights(p), paint, np.stack(ring, 1))


def lap_panel(st, paint, u0, u1, s0, s1, out=2.0, thick=.6, rows=14, cols=18, wave=.5, corner=.0):
    """Díl visící přes sukni od pasu (zástěra, šos): u0..u1 po obvodu (2 = vpředu), s0..s1 shora dolů, corner zaoblí rohy."""
    t = np.linspace(0, 1, cols)
    u = np.concatenate((u0+(u1-u0)*t, (u0+(u1-u0)*t)[::-1]))
    uu, qq = np.meshgrid(u, np.linspace(0, 1, rows))
    side = (uu-(u0+u1)/2)/((u1-u0)/2)
    ss = s0+(s1-corner*abs(side)**4-s0)*qq
    back = np.concatenate((np.zeros(cols), np.ones(cols)))[None]
    st.drape(paint, uu, ss, out*smooth(-.3, .35, qq)+wave*np.sin(uu*4.1+1)*qq-thick*back, closed=True)


def ring_on(st, bone, paint, p, prof, z0, n=48, soft=True):
    """Prstenec kolem trupu z profilu (výška, odstup)."""
    a = np.arange(n)*TAU/n
    st.ring(bone, paint, np.array([on_torso(p, a, z0+z, o) for z, o in prof]), soft=soft)


# ============================================================================================================ hlava: vousy a pokrývky
def beard(st, h, ramp, long, wide=1.0, level=1.6, rows=3, point=.35, mouth=(4.7, 2.7), wave=0., fall=0., tache=1.0):
    """Plnovous: hmota podél čelisti s otvorem pro ústa a prameny, které se sbíhají ke špičce (z = −long v osách hlavy).
    point = jak úzký je konec, fall = kolik špička přepadne dopředu, tache = velikost kníru (0 bez kníru)."""
    clay, q = Clay(), h.skull
    cx, cz, cd = q["cheek"][:3]
    jaw, both = {"jaw": .75, "head": .25}, {"jaw": .3, "head": .7}
    for s in (-1, 1):
        h.mass(clay, both, (s*(cx+2.4)*wide, cz-1.6, cd-3.2), (3.6, 5.2, 5.2), 3)
        h.mass(clay, both, (s*(cx+4.2)*wide, cz+2.4, cd-6.6), (2.2, 4.4, 2.6), 3)
        h.mass(clay, jaw, (s*4.0*wide, 1.6, cd+2.0), (4.2, 3.6, 4.0), 3)
    h.mass(clay, jaw, (0, .4, cd+3.0), (5.2*wide, 3.0, 4.2), 3)
    mw, mh = mouth

    def lips(x, y, d):
        a, b, c = h.local(x, -y, d)
        return (np.sqrt((a/mw)**2+((b-4.6)/mh)**2+((c-14)/8)**2)-1)*2.6
    clay.cut(lips, .8)

    def paint(x, z, d):
        a, b, c = h.local(x, z, d)
        inner = np.sqrt((a/mw)**2+((b-4.6)/mh)**2) < 1.12
        return tone(ramp, level+.28*np.sin(np.arctan2(a, 14-b)*30+np.sin(b*.7))-.5*smooth(2, 9, b)-1.0*inner, x+d, z)
    clay.sculpt(st, st.ink(paint), step=1.0)
    z0 = h.z0

    def soft(q):
        return bind([(-(z0+1), "jaw"), (-(z0-6), "neck"), (-(z0-15), "chest")], -q[..., 1])
    centre = h.at(0, -long*.4, cd-8)
    k = 0
    for row in range(rows):
        t = row/max(1, rows-1)
        for x in np.linspace(-1, 1, 9-row*2):
            k += 1
            x0 = x*(8.6-2.6*t)*wide
            tip = -long*(1-.42*abs(x)**1.4)*(1-.24*t)+.9*np.sin(k*2.3)
            start = np.array((x0, 3.2-.9*t+2.2*abs(x)-2.6*(1-abs(x)), cd+5.6*np.sqrt(max(0, 1-(.86*x)**2))-1.6+.9*t))
            end = np.array((x0*point+wave*np.sin(k*1.7), tip, cd+4.4-1.6*abs(x)+.8*t+fall))
            mid = start*.55+end*.45+np.array((x0*.1, 0, 1.0+.3*fall))
            path = (start, start*.8+mid*.2+(0, 0, .7), mid, mid*.35+end*.65+(wave*.8*np.cos(k), 0, .3), end)
            st.strand(soft, ramp, [h.at(*v) for v in path], (2.5-.5*t)*h.k, 1.0, centre, level+.12*t, 12, seed=k*1.3)
    if tache:
        moustache(st, h, ramp, tache, level+.15)


def moustache(st, h, ramp, size=1.0, level=1.8, drop=1.0):
    """Knír: na každé straně dva prameny od nosu přes koutek dolů."""
    for s in (-1, 1):
        for k, (knots, w) in enumerate((([(.3, 6.2), (2.6, 6.5), (5.0, 5.3), (6.9, 3.0-drop), (7.6, .9-1.6*drop)], 1.35),
                                        ([(.2, 6.9), (2.6, 7.3), (5.6, 6.2), (8.2, 4.0-.5*drop)], 1.1))):
            path = []
            for (x, z), up in zip(knots, (.9, 1.5, 1.6, 1.2, .7)):
                x, z = x*(.6+.4*size), 6.4+(z-6.4)*size
                path.append(h.at(s*x, z, max(float(h.surface(s*x, z)), h.skull["cheek"][2]+2)+up*size))
            st.strand("head", ramp, path, w*size*h.k, .85*size, h.at(0, 6, 2), level, 11, seed=k+s, root=.7)


def chef(st, p, h, cloth, band):
    """Kuchařská čepice: pevný pás a nabraná nadýchaná hlavice, lehce sesedlá na stranu."""
    n = 72
    a = np.arange(n)*TAU/n
    g = h.grow

    def puff(a):
        return abs(np.sin(a*4.5+.4*np.sin(a*2)))**.7
    rows = []
    for t, (r, z) in enumerate(((13.2, 22.4), (14.1, 22.2), (14.3, 23.4), (14.2, 27.6), (13.7, 30.0), (14.8, 31.6), (17.6, 34.0), (19.0, 37.6), (18.6, 41.2),
                                (16.4, 44.4), (12.4, 46.6), (7.0, 47.7), (1.0, 47.9))):
        f = smooth(3.5, 7, t)
        lean = 2.6*smooth(30, 47, z)
        q = r*(1+.09*f*(puff(a)-.55)*(1-.5*smooth(10, 12, t)))
        rows.append(np.stack((np.cos(a)*q*g[0]+lean, p.head+z+f*(.9*np.sin(a+2)+.7*np.sin(3*a)), np.sin(a)*q*g[2]+h.d0-.6-.6*lean), 1))

    def paint(x, z, d):
        z = z-p.head
        a = np.arctan2(d-h.d0+.6, x)
        high = smooth(29.5, 32, z)
        ink = tone(cloth, 1.15+1.35*puff(a)*high-.7*gauss((z-30.4, 1.2))+.35*smooth(40, 46, z)+.8*(1-high), x+.6*d, z)
        return put(z < 24.2, tone(band, 2.0+.3*np.sin(a*6), x+d, z), ink)
    st.ring("head", paint, np.array(rows))


def bonnet(st, p, h, cloth, band, peak, size=1.0, tall=6.5, flop=(2.4, -1.5), ridge=.6):
    """Měkká čepice (kupecký baret, námořnická čapka): pás kolem hlavy, vyboulená hlavice sesedlá na stranu a krátký štítek."""
    n = 72
    a = np.arange(n)*TAU/n
    g = h.grow
    c, s = np.cos(a), np.sin(a)
    z0, tilt = 21.6, 1.6                                               # vpředu výš, vzadu níž

    def fold(a):
        return np.sin(a*8+1.3*np.sin(a*3))
    rows = []
    for t, (r, z) in enumerate(((13.4, 0), (14.4, -.1), (14.7, 1.2), (14.5, 3.4), (14.2, 4.0), (15.6*size, 4.9), (17.6*size, 6.3), (18.0*size, 8.2),
                                (16.4*size, 6.6+tall*.55), (12.0*size, 6.8+tall*.85), (6.0*size, 7.2+tall), (.8, 7.2+tall))):
        f = smooth(4, 7, t)
        wave = ridge*f*fold(a)*(t < 10)
        rows.append(np.stack((c*(r*g[0]+wave)+flop[0]*f, p.head+z0+z+tilt*s+f*(-.13*r*c*np.sign(flop[0])+.4*fold(a)),
                              s*(r*g[2]+wave)+h.d0-.9+flop[1]*f), 1))

    def paint(x, z, d):
        a = np.arctan2(d-h.d0+.9, x)
        q = z-p.head-z0-tilt*np.sin(a)
        ink = tone(cloth, 1.75+.55*fold(a)*smooth(4, 6, q)+.4*smooth(7, 13, q)-.7*smooth(6.2, 4.2, q), x+.6*d, z)
        under = (q < 4.0) & (np.hypot(x/g[0], (d-h.d0+.9)/g[2]) < 14.9)
        return put(under, tone(band, 1.9+.35*np.sin(a*5)-.8*smooth(3.1, 4.0, q)-.4*smooth(.8, 0, q), x+d, z), ink)
    st.ring("head", paint, np.array(rows))
    if peak:
        b = np.linspace(FRONT-1.02, FRONT+1.02, 22)
        grid = []
        for t in np.linspace(0, 1, 6):
            reach = 14.2+6.4*t*np.maximum(0, np.cos((b-FRONT)*1.35))**.7
            grid.append(np.stack((np.cos(b)*reach*g[0], p.head+z0+tilt*np.sin(b)+1.3-2.6*t**1.4*np.cos(b-FRONT), np.sin(b)*reach*g[2]+h.d0-.9), 1))
        st.cloth("head", lambda x, z, d: tone(peak, 1.6+.5*np.cos(np.arctan2(x, d)*3)+.5*smooth(18, 21, np.hypot(x, d-h.d0)), x, d), np.array(grid), .9)


def kettle(st, p, h, metal="steel"):
    """Železný klobouk strážného: zvon s hřebenem, obruč s nýty a široká skloněná krempa."""
    n = 64
    a = np.arange(n)*TAU/n
    g = h.grow
    prof = ((12.6, 21.2), (13.6, 20.9), (22.4, 18.6), (23.2, 18.5), (23.3, 19.3), (22.4, 19.9), (15.0, 22.6), (14.7, 23.2), (15.1, 23.5), (15.1, 25.6), (14.6, 26.0),
            (14.2, 29.0), (12.9, 32.4), (10.2, 35.2), (6.2, 37.0), (2.2, 37.7), (.3, 37.8))
    rows = [np.stack((np.cos(a)*r*g[0], np.full(n, p.head+z), np.sin(a)*r*g[2]*1.02+h.d0-.6), 1) for r, z in prof]

    def paint(x, z, d):
        a, r = np.arctan2(d-h.d0+.6, x), np.hypot(x, d-h.d0+.6)
        q = z-p.head
        level = 2.1+.8*np.cos(a-2.2)+.55*np.cos(3*(a-1.9))*smooth(24, 30, q)-.5*smooth(33, 26, q)*(q > 25.8)
        level = np.where(q < 21.5, 1.6+.9*np.cos(a-2.2)+.5*smooth(20, 23, r), level)
        ink = tone(metal, level, x+d, z+.3*r, .5)
        rivet = (abs((a/TAU*14) % 1-.5) < .09) & (abs(q-24.5) < .5)
        ink = put((q > 23.3) & (q < 25.8), tone(metal, 1.35+.7*np.cos(a-2.2), x+d, z), ink)
        ink = put(rivet, INK["white"], ink)
        return put((q < 19.4) & (r > 21), tone(metal, 3.1, x+d, z), ink)
    st.ring("head", paint, np.array(rows))
    t = np.linspace(0, np.pi, 15)                                      # hřeben zepředu dozadu
    st.rod("head", lambda x, z, d: tone(metal, 2.6+.6*np.sin(d*.4), x+d, z),
           [(0, p.head+25.5+12.4*np.sin(q)**.85, np.cos(q)*15.0*g[2]+h.d0-.6, .95) for q in t], 30, 6, guide=(1, 0, 0))


def kerchief(st, p, h, cloth, edge):
    """Šátek přes vlasy: přiléhá k hlavě, pod bradou uzel se dvěma cípy, vzadu trojúhelník."""
    clay = Clay()
    g = h.grow[0]
    h.mass(clay, "head", (0, 17.4, -2.9), (14.9*g, 12.4, 13.9), 4)
    h.mass(clay, "head", (0, 9.6, -5.6), (13.4*g, 9.0, 9.6), 5)
    h.mass(clay, {"head": .5, "neck": .5}, (0, 2.4, -6.4), (9.0, 6.4, 6.2), 4)
    h.tube(clay, "tail1", [(0, 11, -14, 4.6), (0, 4, -15.6, 4.2), (0, -3.5, -15.4, 2.6), (0, -9, -14.2, .8)], 4)
    for s in (-1, 1):                                                  # okraje podél tváří k uzlu
        h.tube(clay, "head", [(s*9.8*g, 23.4, 6.8, 1.2), (s*13.2*g, 17.5, 4.8, 1.6), (s*13.3*g, 10.5, 3.6, 2.0), (s*10.0*g, 4.4, 4.6, 2.2),
                              (s*4.6, .3, 8.2, 2.0), (0, -.9, 9.6, 1.9)], 2.2, 22)
        h.tube(clay, "head", [(s*12, 20, 2, .8), (s*14.2*g, 15, -4, 1.1), (s*9.5, 9, -13, .6)], 3, 12, belly=(0, 1, 0))
    h.tube(clay, "head", [(-9.8*g, 23.4, 6.4, 1.1), (-5.4, 26.0, 6.4, 1.0), (0, 27.0, 6.2, 1.0), (5.4, 26.0, 6.4, 1.0), (9.8*g, 23.4, 6.4, 1.1)], 3, 20)

    def hollow(x, z, d):
        return np.sqrt((x/(11.9*g))**2+((z-12.2)/14.6)**2+((d-12)/15.6)**2)-1
    clay.cut(lambda x, y, d: hollow(*h.local(x, -y, d))*11, 1.0)

    def paint(x, z, d):
        a, b, c = h.local(x, z, d)
        q = hollow(a, b, c)
        back = smooth(-8, -13, c)
        pull = np.sin(np.arctan2(b-1, abs(a)+.1)*9+c*.22+.6*np.sin(b*.3))
        nape = np.sin(np.arctan2(a, b+14)*22)*back
        ink = tone(cloth, 2.15+.45*pull*(1-back)+.45*nape-.4*smooth(8, 0, b)-.25*smooth(-6, -15, c), x+.6*d, z)
        ink = put((q > .06) & (q < .19) & (c > 0), tone(edge, 1.9+.4*np.sin(b*1.7), x+d, z), ink)
        return put(q < .03, tone(cloth, .4, x+d, z), ink)
    clay.sculpt(st, st.ink(paint), step=.95)
    st.smooth_last()
    st.stone("neck", lambda x, z, d: tone(cloth, 2.1+.6*np.sin((x+z)*1.4), x+d, z), h.at(0, -2.4, 11.4), (2.3, 1.8, 1.7), sides=12)
    for s in (-1, 1):
        st.strand("neck" if s > 0 else {"neck": .6, "chest": .4}, cloth, [h.at(s*.8, -2.6, 11.6), h.at(s*3.4, -4.4, 12.4), h.at(s*5.4, -7.6, 12.0),
                  h.at(s*6.2, -11, 11.0)], 2.2, .5, h.at(0, -5, 2), 2.0, 9, tip=.5, seed=s)


def straw(st, p, h):
    """Slaměný klobouk (podoba obyvatele)."""
    n = 64
    a = np.arange(n)*TAU/n
    prof = ((13.0, 21.4), (14.2, 21.0), (19, 20.2), (24.0, 19.4), (24.6, 19.9), (19, 21.2), (14.8, 22.4), (14.4, 26), (13.2, 29.6), (9.5, 31.2), (.5, 31.4))
    rows = [np.stack((np.cos(a)*r, p.head+z+(1.1*np.sin(2*a+.4)+.6*np.sin(3*a))*smooth(15, 24, r), np.sin(a)*r+h.d0-.8), 1) for r, z in prof]

    def paint(x, z, d):
        a, r = np.arctan2(d-h.d0+.8, x), np.hypot(x, d-h.d0+.8)
        q = z-p.head
        ink = tone("rust gold yellow cream", 1.6+.9*np.sin(a*46)*np.sin(r*1.7+q*1.7), a*20, r+z, .6)
        return put((q > 22.4) & (q < 25.2) & (r < 15.6), tone("*hat", 1.8+.4*np.sin(a*5), x+d, z), ink)
    st.ring("head", paint, np.array(rows))


def bun(st, h, ramp, z, d, level):
    """Drdol ze stočených pramenů v týle."""
    for a in range(0, 360, 60):
        q = np.radians(a)
        st.strand("head", ramp, [h.at(np.cos(q+t)*r, z+np.sin(q+t)*r*.9, d-deep) for t, r, deep in ((0, 5.4, 0), (.5, 5.2, 3.4), (1.1, 3.6, 5.8), (1.9, .8, 6.6))],
                  2.7, 1.5, h.at(0, z, d+1.5), level, 10, seed=a)


# ============================================================================================================ lidé
def elder(p):
    """Stařešina: shrbený, úzká ramena, hluboká mechová kápě s pláštíkem, plnovous až k pasu, sukovitá hůl s limetkovým kamenem."""
    st = Bench(p)
    p.build = [(-28, 11.8, 9.4), (-23.5, 12.0, 9.4), (-17, 13.2, 10.6, -.8), (-10, 14.6, 12.0, -1.4), (-5, 15.2, 12.2, -1.6), (-2.5, 15.0, 11.4, -1.2),
               (-.6, 13.2, 10, -.4), (1.2, 10, 8.4, .8), (3, 6.6, 6.6, 1.8)]
    robe(st, p, "slate", "amber")
    belt(st, p, "amber", "amber", buckle=False)
    skirt(st, p, "slate", "amber", full=1.15)
    for tag in "ab":
        sleeve(st, p, tag, "slate", "amber", 1.22, .92)
        hand(st, p, tag)
        boot(st, p, tag)
    # Propadlé tváře, úzká brada, nadočnicové oblouky: obličej drží nos a obočí.
    h = Head(st, p, cran=(0, 16.8, -1.4, 12.8, 11.2, 12.2), mid=(0, 11, 2.8, 10.7, 9.4, 9.2), cheek=(6.2, 9.2, 5.6, 4.0, 2.7, 4.2), jaw=(3.8, 5.6, .4, 4.4, 4.6, 5.8),
             chin=(0, 2.2, 7.0, 3.4, 2.7, 3.6), brow=1.5, blush=(7.6, 9.2, 1.9, 1.0))
    h.face(ears=False, shade=.7)
    for s in (-1, 1):
        for k, (a0, a1, low, w) in enumerate(((44, 62, 14.5, 2.2), (56, 78, 9.0, 2.6), (66, 86, 5.0, 2.6))):
            h.lock("mist", s*a0, s*a1, 40, low, w, .9, k*1.7+s, 1.6, 1+.012*k)
    beard(st, h, "mist", 25, rows=4, point=.22, wave=.7, fall=.2, tache=1.12)
    hood(st, p, h, "moss", "leaf")
    capelet(st, p, "moss", rim="leaf", drop=9.0, wave=.8)
    return st, staff(p, "black umber bark clay", "amber", "lime", fork=True), dict(
        brow="mist", iris=("night", "slate", "dusk"), lash="umber", lash_k=.75, flick=0, brow_size=1.75, bush=1.0, brow_len=1.12, brow_tilt=7, brow_z=-.6,
        lid=.72, eye_size=.82, eye_w=1.0, eye_h=.85, tilt=-.7, lines=("bag", "crow", "fore"), mouth_w=.9,
        nose=dict(top=14.2, tip=7.2, w0=1.25, w1=2.35, h0=1.0, h1=2.9, round=.5, wing=.4))


def teacher(p):
    """Učitel: vysoký a štíhlý, tmavý talár se zlatem, úzký klobouk, delší šedé vlasy a zastřižený špičatý vous, v ruce kniha."""
    st = Bench(p)
    p.build = [(-34, 12.0, 8.4), (-29.5, 12.0, 8.4), (-20, 13.4, 9.4), (-12, 15.2, 10.2), (-6, 16.2, 10.0), (-2.5, 16.0, 9.2), (-.6, 14.2, 8.2), (1.2, 10, 7), (3, 6.2, 6)]
    robe(st, p, "black", "gold", calm=.8)
    belt(st, p, "gold", "gold")
    skirt(st, p, "black", "gold", full=.95)
    for tag in "ab":
        sleeve(st, p, tag, "black", "gold", 1.42, .92)
        hand(st, p, tag)
        boot(st, p, tag, "leather", "umber")
    # Dlouhý obličej: vysoké čelo, protažená čelist, rovný dlouhý nos.
    h = Head(st, p, cran=(0, 17.4, -1.6, 12.3, 11.2, 12.4), mid=(0, 11, 2.8, 10.2, 10.0, 9.4), cheek=(5.8, 8.6, 5.6, 4.0, 3.4, 4.4), jaw=(3.7, 4.8, .4, 4.3, 4.8, 6.0),
             chin=(0, 1.0, 7.0, 3.2, 2.6, 3.6), brow=1.1, blush=(7.2, 8.4, 1.9, 1.1))
    h.face(ears=False)
    h.scalp("mist", back=1, level=1.2)
    k = 0
    for a in np.arange(104, 262, 19):
        x = np.sin(np.radians(a))
        k += 1
        h.lock("mist", a, a, 46, 11, 3.4, .95, k*1.3, 1.6, 1.0, hang=(x*12.6, -1.6+1.2*np.sin(k*2.1)+2*abs(x), -12.6+5*x*x), count=11)
    for s in (-1, 1):
        for a0, a1, low, w, drop in ((84, 94, 13, 3.0, (12.8, 0, -3.2)), (70, 82, 13, 2.8, (12.6, 1.5, 1.6))):
            k += 1
            h.lock("mist", s*a0, s*a1, 42, low, w, .95, k*1.7, 1.6, 1.02, hang=(s*drop[0], *drop[1:]), count=11)
        for a0, a1, low, w in ((4, 56, 15.0, 2.5), (3, 42, 19.4, 2.6), (2, 24, 22.0, 2.5)):
            k += 1
            h.lock("mist", s*a0, s*a1, 34, low, w, .8, k*1.9, 1.6, 1.0+.012*(k % 3))
    beard(st, h, "mist", 11, .86, rows=3, point=.2, mouth=(4.5, 2.5))
    collar(st, p, "black", "gold", 1.2)
    hat(st, p, h, "black night night slate", "gold", brim=.9, star=(-1.2, 1.6),
        cone=[(0, 26.6, 0, 12.8), (0, 34, -.2, 10.2), (-.3, 42, -.6, 7.8), (-1.0, 49.5, -1.2, 5.8), (-1.2, 56, -2.4, 4.2), (1.0, 61.5, -3.6, 3.0), (5.4, 64, -4.4, 1.8), (9.6, 63, -5.0, .4)],
        folds=((16, .6, 1.4), (25, .9, 4.6), (32, .8, 2.0), (38, .6, 5.0)))
    return st, None, dict(brow="ash", iris=("black", "night", "slate"), lash="black", lash_k=.75, flick=0, brow_size=1.15, brow_arch=1.5, bush=.45, brow_tilt=-5,
                          lid=.84, eye_size=.92, eye_h=.92, lines=("fold", "bag", "fore"), mouth_w=.86, nose=dict(top=14.4, tip=7.0, w0=.95, w1=1.6, h0=1.1, h1=2.5, wing=.3),
                          tool=(book(p), .8))


def book(p):
    """Kniha ve vínové vazbě se zlatými rohy. Hřbet sedí v dlani, výška knihy jde podél prstů."""
    st = Bench(Person(p.rig+"_tool", p.look, p.dims))
    w, t, tall = 13.0, 2.3, 17.0                                       # šířka desek dopředu, půltloušťka, výška

    def cover(x, z, d):
        corner = abs(z)-tall/2+d-w > -3.2
        frame = (abs(abs(z)-tall/2+1.6) < .3) & (d < w-1.2) | (abs(d-w+1.6) < .3) & (abs(z) < tall/2-1.2)
        star = np.sqrt(abs(z)/3.4)+np.sqrt(abs(d-w/2)/2.8) < 1
        ink = tone("umber wine red", 1.0+.4*np.sin(z*.9)*np.sin(d*.8), d, z)
        return put(corner | frame | star, tone("rust gold yellow", 1.1+.6*np.sin(z+d), d, z), ink)
    for s in (-1, 1):
        st.cloth("pelvis", cover, np.array([[(s*t, z, d) for d in np.linspace(-1.2, w, 9)] for z in np.linspace(tall/2, -tall/2, 11)]), .45)
    ring = [(-t+.2, 0), (-t+.2, w*.5), (-t+.2, w-.8), (0, w-1.1), (t-.2, w-.8), (t-.2, w*.5), (t-.2, 0), (0, -.8)]
    st.ring("pelvis", lambda x, z, d: tone("tan cream white", 1.2+.8*np.sin(x*9), x*3, z),
            np.array([[(x, z, d) for x, d in ring] for z in np.linspace(tall/2-.7, .7-tall/2, 5)]), soft=False)
    arc = np.linspace(np.pi/2, -np.pi/2, 9)
    spine = np.array([[(np.sin(q)*(t+.4), z, -1.2-np.cos(q)*1.2) for q in arc] for z in np.linspace(tall/2, -tall/2, 11)])
    st.cloth("pelvis", lambda x, z, d: put(abs(abs(z)-5) < .5, INK["gold"], tone("umber wine red", 1.0+.5*np.sin(x), x, z)), spine, .4)
    return st


def baker(p):
    """Pekařka: kulatá a malá, smetanové šaty, bílá zástěra, vyhrnuté rukávy, vysoká čepice, hnědý drdol."""
    st = Bench(p)
    p.build = [(-29, 16.0, 13.6), (-24.5, 16.2, 13.8), (-19.5, 17.4, 15.0, .2), (-14, 17.6, 15.6, 1.2), (-10, 17.3, 15.4, 1.6), (-5.5, 16.6, 12.6, .6), (-2.5, 15.6, 10.4, -.3),
               (-.6, 13.6, 9, -.6), (1.2, 10.4, 7.6), (3, 6.6, 6.4)]
    robe(st, p, "cream", "leather", stripe=False, calm=.8)
    skirt(st, p, "cream", "leather", stripe=False, reach=.9)
    z0 = waisted(p)

    def linen(x, z, d):
        dust = np.sin(x*.9+2)*np.sin(z*.7)+np.sin(x*.37-z*.51)
        return tone("white", 2.0+.5*np.sin(x*.9+.5*np.sin(z*.2))*smooth(z0, z0-12, z)-.3*(dust > 1.15), x+.6*d, z)

    def apron(x, z, d):
        u, s = st.lap.where(x, z, d)
        pocket = (abs(u-2) < 1.0) & (s > .26) & (s < .5)
        edge = pocket & ((abs(u-2) > .92) | (s > .485) | (s < .285))
        return put(edge, tone("white", .7, x, z), put(s > .715, tone("white", 1.2, x, z), linen(x, z, d)))
    lap_panel(st, apron, -.35, 4.35, 0, .76, 2.0, corner=.1)
    bib(st, p, lambda x, z, d: put(z > p.top-8.4, tone("white", 1.1, x, z), linen(x, z, d)), p.top-7.6, z0-1, lambda t: .52+.34*t, 1.1)
    for s in (-1, 1):
        strap(st, p, linen, [(90-s*26, -8.4), (90-s*35, -4), (90-s*62, 0), (90-s*118, .2), (90-s*150, -6), (90-s*168, -16), (90-s*176, -22)], 1.5, 1.2)
    belt(st, p, "leather", "gold", buckle=False)
    q = on_torso(p, -FRONT, z0, 2.0)                                   # mašle na zádech
    for s in (-1, 1):
        st.strand("belly", "white", [q, q+(s*4, 2.6, -1.6), q+(s*7.2, 1.2, -1.2), q+(s*5, -1.6, -.8), q+(s*.6, -.4, 0)], 1.6, .5, q+(0, 0, 9), 2.0, 13, tip=.7, seed=s)
        st.strand("pelvis", "white", [q, q+(s*2, -4, -1.4), q+(s*3.6, -10, -2.8)], 1.6, .4, q+(0, 0, 9), 1.8, 9, tip=.8, seed=s)
    for tag in "ab":
        rolled(st, p, tag, "cream", 1.0, 2.5)
        hand(st, p, tag, bare=True)
        boot(st, p, tag)
    # Kulatá tvář s měkkou druhou bradou a malým zvednutým nosem.
    h = Head(st, p, cran=(0, 16.4, -1.4, 13.6, 11.0, 12.5), mid=(0, 10.4, 3.0, 12.2, 9.4, 9.8), cheek=(6.6, 7.4, 6.0, 5.8, 4.8, 5.4), jaw=(4.6, 4.8, .2, 6.6, 4.8, 7.0),
             chin=(0, 2.8, 7.4, 3.2, 2.2, 3.4), blush=(8.6, 7.4, 2.8, 1.8), extra=(("head", 0, 1.0, 4.4, 6.2, 2.8, 4.6),))
    h.face()
    h.scalp("brown", level=1.3)
    for k, (a0, a1, low, w) in enumerate(((6, 38, 19.5, 2.6), (4, 60, 15.6, 2.6), (-6, -36, 19.0, 2.6), (-4, -62, 14.8, 2.6), (74, 84, 9.0, 2.0), (-74, -86, 8.0, 2.0))):
        h.lock("brown", a0, a1, 36, low, w, .8, k*1.7, 1.6, 1.0+.01*(k % 3))
    bun(st, h, "brown", 9.4, -14.5, 1.6)
    chef(st, p, h, "white", "cream")
    return st, None, dict(brow="umber", iris=("black", "umber", "clay"), lash="black", brow_size=.72, brow_arch=1.5, brow_len=.86, eye_size=.98, eye_h=.95, lid=.94, flick=1.3,
                          mouth_w=1.05, nose=dict(top=11.4, tip=8.8, w0=.8, w1=1.9, h0=.1, h1=1.7, round=.45, drop=.9, wing=.2))


def smith(p):
    """Kovář: podsaditý, široká ramena, holá předloktí, černý plnovous, kožená zástěra s kapsou, v ruce kladivo."""
    st = Bench(p)
    p.skin = "swarthy"
    p.build = [(-31, 15.0, 11.2), (-27.5, 15.2, 11.4), (-20, 18.4, 13.0), (-13, 20.8, 14.0, 0), (-7, 21.8, 13.4, 0), (-3, 21.4, 11.8), (-.6, 18.6, 10.2), (1.4, 13.4, 9), (3, 8.6, 8)]
    robe(st, p, "rust", "steel", stripe=False)
    skirt(st, p, "rust", "steel", stripe=False, reach=.56, band=.9)
    z0 = waisted(p)

    def hide(x, z, d):
        scar = np.sin(x*1.9+z*.8+2*np.sin(z*.23)) > .965
        return put(scar, tone("umber clay", .6, x, z), tone("umber bark bark clay", 1.45+.45*np.sin(x*.5+z*.16+np.sin(z*.4))+.3*smooth(9, 2, abs(x)), x+.6*d, z))

    def apron(x, z, d):
        u, s = st.lap.where(x, z, d)
        pocket = (abs(u-2) < .95) & (s > .16) & (s < .36)
        ink = put(pocket, tone("clay rust tan peach", 1.5+.4*np.sin(x*.8), x, z), hide(x, z, d))
        seam = pocket & ((abs(u-2) > .84) | (s > .345)) | (s > .665)
        return put(seam, tone("umber clay", .5+.8*(np.sin((x+z)*3) > 0), x, z), ink)
    lap_panel(st, apron, -.2, 4.2, 0, .7, 1.9, .8, wave=.35, corner=.08)
    bib(st, p, lambda x, z, d: put(z > p.top-7.4, tone("umber clay", .8, x, z), hide(x, z, d)), p.top-6.4, z0-1, lambda t: .46+.42*t, 1.2, thick=.9)
    for s in (-1, 1):
        strap(st, p, hide, [(90-s*23, -7), (90-s*31, -3.6), (90-s*52, -.6), (90-s*118, -.4), (90-s*142, -7), (90-s*200, -20), (90-s*214, -26)], 1.4, .9)
        st.stone("chest", lambda x, z, d: tone("steel", 2.6+x*.2, x, z), on_torso(p, FRONT-s*.42, p.top-7.6, 2.4), (.6, 1.1, 1.1), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), sides=10)
    belt(st, p, "slate dusk ash mist", "steel")
    for tag in "ab":
        rolled(st, p, tag, "rust", 1.06, 3.0)
        hand(st, p, tag, bare=2)
        trousers(st, p, tag, "brown", 14, 4.8, 5.6, 5.4)
        boot(st, p, tag, "leather", "umber", 16.5, 1.15)
    # Hranatá lebka, široká čelist, zlomený tlustý nos.
    h = Head(st, p, cran=(0, 16.2, -1.6, 13.4, 10.8, 12.4), mid=(0, 11, 2.8, 12.2, 9.4, 9.6), cheek=(6.6, 8.6, 5.8, 4.8, 3.8, 4.8), jaw=(6.4, 4.8, .8, 5.6, 5.0, 7.0),
             chin=(0, 1.8, 7.4, 5.4, 3.0, 4.2), brow=2.0, blush=(7.8, 8.8, 2.0, 1.1))
    h.face(blush="rust")
    h.scalp("black night slate", back=-2, level=.9)
    k = 0
    for a in np.arange(-170, 178, 23):
        k += 1
        h.lock("black night slate dusk", a, a+14*np.sin(k*1.7), 20, np.interp(abs(a), (0, 40, 70, 110, 180), (22.6, 21.4, 16, 9.5, 5.6))+np.sin(k*2.1), 3.3, .9, k*1.3, 1.2, 1.0, flick=.5)
    for a in range(0, 360, 60):
        k += 1
        h.lock("black night slate dusk", a, a+40, 3, 24.8, 3.3, .9, k*1.7, 1.35, 1.03)
    beard(st, h, "black night slate dusk", 11.5, 1.12, 1.2, rows=4, point=.52, mouth=(4.6, 2.5), wave=.5, tache=1.2)
    return st, None, dict(brow="black", iris=("black", "umber", "bark"), lash="black", lash_k=.7, flick=0, brow_size=1.8, bush=.8, brow_arch=.5, brow_tilt=-3, brow_len=1.12, brow_z=-1.0,
                          eye_size=.88, eye_h=.88, lid=.84, skin="tan", crease="rust", nostril="umber", lines=("fore",), line_ink="clay",
                          nose=dict(top=13.0, tip=8.2, w0=1.5, w1=2.8, h0=1.1, h1=2.3, round=.6, wing=.5, drop=1.0), tool=(hammer(p), .92))


def hammer(p):
    """Kovářské kladivo: jasanová násada v dlani, kovaná hlava s nosem."""
    st = Bench(Person(p.rig+"_tool", p.look, p.dims))
    st.rod("pelvis", lambda x, z, d: tone("umber bark clay rust", 1.6+.6*np.sin(np.arctan2(z, x)*3+d*.3), x*3, d),
           [(0, 0, -9, 1.9), (0, 0, -7.5, 1.55), (0, 0, 2, 1.45), (0, 0, 12, 1.35), (0, 0, 21.5, 1.6)], 20, 10, guide=(0, 1, 0), flat=1.2)
    ring = np.arange(16)*TAU/16

    def square(q):
        return np.sign(q)*abs(q)**.5

    def iron(x, z, d):
        return tone("steel", 1.7+.8*square(np.sin((d-17)*.5+x*.1))-.4*(abs(z) > 5.6)+.5*(abs(abs(x)-3.0) < .4), x+z, d, .5)
    prof = ((-9.2, 3.6), (-8.8, 4.1), (-5.6, 4.1), (-4.8, 3.3), (-3.4, 3.2), (-2.8, 4.0), (2.8, 4.0), (3.4, 3.2), (5.0, 3.0), (8.4, 1.8), (9.6, .9))
    rows = [np.stack((square(np.cos(ring))*r*(1 if z < 3.5 else 1+.06*z), np.full(16, z), 17.5+square(np.sin(ring))*r), 1) for z, r in prof[::-1]]
    st.ring("pelvis", iron, np.array(rows), soft=False)
    return st


def merchant(p):
    """Kupec: břichatý, vínový kabátec se zlatým lemem a řadou knoflíků, zlatý baret se štítkem, řetěz, měšec u pasu."""
    st = Bench(p)
    p.build = [(-31, 16.0, 13.6), (-26.5, 16.2, 13.8), (-21.5, 18.0, 15.8, .8), (-15.5, 18.4, 16.4, 1.4), (-9.5, 17.6, 14.2, .8), (-5, 17.0, 11.4, 0), (-2.5, 16.4, 10), (-.6, 14.6, 8.8),
               (1.2, 10.8, 7.6), (3, 7, 6.6)]
    top, z0 = p.top, waisted(p)

    def buttons(x, z, d, a, ink):
        near = np.round((z-top+6)/4.2)*4.2+top-6
        ink = put((abs(x) < .28) & (d > 0), tone("wine", .2, x, z), ink)
        return put((np.hypot(x, z-near) < 1.0) & (d > 0) & (z < top-3), tone("gold", 2.6+(z-near), x, z), ink)
    robe(st, p, "wine", "gold", stripe=False, deco=buttons, calm=.7)
    skirt(st, p, "wine", "gold", stripe=False, full=.9, reach=.86, deco=lambda u, s, x, z, ink: put(abs(u-2) < .06, tone("wine", .1, x, z), ink))
    belt(st, p, "gold", "gold")
    # Rozevřený svrchník: tmavší samet s kožešinovým límcem přes ramena.
    velvet = "black umber wine red"

    def coat(x, z, d):
        a = angle_on(p, x, z, d)
        edge = np.interp(z, (z0, top+1), (1.0, .62))
        return put(off_front(a) < edge+.1, tone("gold", 1.9+.5*np.sin(z*.9), x+d, z), tone(velvet, 1.45+.5*np.sin(a*7+.6*np.sin(z*.2)), x+.6*d, z))
    layer(st, p, coat, top+1.0, z0+1.6, lambda t: .62+.38*t, 1.1)

    def tails(x, z, d):
        u, s = st.lap.where(x, z, d)
        q = (u-3.65) % COLS                                            # 0 … 8,7 od okraje k okraji
        return put((q < .22) | (q > 8.48) | (s > .76), tone("gold", 1.8+.5*np.sin((x+z)*.8), x+d, z), tone(velvet, 1.3+.6*np.sin(u*6.2)*smooth(0, .4, s), x+.6*d, z))
    lap_panel(st, tails, 3.65, 12.35, 0, .8, 2.3, .7, 16, 60, wave=.9)
    n = 64                                                             # límec: klopy od prsou přes ramena za krk
    t = np.linspace(-1, 1, n)
    edge = np.interp(abs(t), (0, .35, .62, .8, 1), (np.pi, 2.2, 1.05, .62, .8))
    high = np.interp(abs(t), (0, .35, .62, .8, 1), (2.4, 1.6, .6, -4.5, -18))
    spots = on_torso(p, FRONT+edge*np.where(t < 0, -1, 1), top+high, 1.6)
    rows = np.column_stack((spots, (2.3+.3*np.sin(np.arange(n)*2.1))*np.interp(abs(t), (0, .6, 1), (1, .95, .35))))
    st.rod(lambda q, r: torso_weights(p)(st.up(q)), lambda x, z, d: tone("clay rust tan cream", 1.7+.8*np.sin(x*2.1+np.sin(z*1.7)*2)*np.sin(z*1.9+d*1.6), x+d, z, .8),
           rows, 90, 10, guide=(0, 1, 0), flat=1.25)
    a = np.linspace(FRONT-.78, FRONT+.78, 15)                          # řetěz přes prsa s medailí
    for q in on_torso(p, a, top-3.6-5.4*np.cos((a-FRONT)*2.0), 1.5):
        st.stone("chest", lambda x, z, d: tone("gold", 2.6+np.sin(x*2+z), x, z), q, (.95, .95, .6), sides=8)
    m = on_torso(p, FRONT, top-10.6, 1.5)
    st.stone("chest", lambda x, z, d: put(np.hypot(x, z-m[1]) < 1.1, tone("wine red salmon", 1.2, x, z), tone("gold", 2.2+.4*np.sin(x*2), x, z)), m, (.8, 2.3, 2.3),
             ((0, 0, 1), (1, 0, 0), (0, 1, 0)), sides=14)
    q = on_torso(p, .72, z0-4.6, 3.4)                                  # měšec
    st.stone("pelvis", lambda x, z, d: tone("leather", 1.9+.7*np.sin(x*2.2)*smooth(q[1]+3, q[1]-1, z), x+d, z), q, (4.2, 3.5, 2.9), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), sides=14)
    st.stone("pelvis", lambda x, z, d: tone("gold", 1.8, x, z), q+(0, 3.4, 0), (.7, 1.7, 1.6), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), sides=10)
    for tag in "ab":
        sleeve(st, p, tag, "wine", "gold", 1.08, 1.08)
        hand(st, p, tag)
        boot(st, p, tag, "leather", "gold")
    # Buclatý, ale jinak než pekařka: těžké tváře dole, dvojitá brada, dlouhý kulatý nos.
    h = Head(st, p, cran=(0, 16.6, -1.6, 12.9, 11.0, 12.3), mid=(0, 11, 2.8, 11.2, 9.4, 9.6), cheek=(6.4, 6.0, 5.4, 5.4, 4.8, 5.4), jaw=(5.6, 3.8, .4, 6.2, 5.0, 6.8),
             chin=(0, 2.2, 7.6, 3.6, 2.2, 3.4), blush=(8.0, 6.6, 2.3, 1.4), extra=(("head", 0, .2, 4.6, 7.0, 3.0, 5.0),))
    h.face()
    h.scalp("brown", level=1.2)
    for k, a in enumerate(np.arange(66, 296, 20)):                     # krátce střižené, u uší licousy
        h.lock("brown", a, a+6, 44, np.interp(abs(180-a), (0, 60, 96, 114), (6.5, 8.0, 6.0, 5.0)), 3.0, 1.0, k*1.3, 1.5, 1.02, flick=.8)
    bonnet(st, p, h, "gold", "rust", "rust", 1.12, 6.0, (3.4, -1.0))
    return st, None, dict(brow="umber", iris=("black", "umber", "bark"), lash="black", lash_k=.75, flick=0, brow_size=1.25, brow_arch=1.6, bush=.3, brow_len=1.0, brow_tilt=-4,
                          eye_size=.82, eye_w=1.05, eye_h=.84, lid=.86, tilt=.3, mouth_w=1.12, lines=("fold", "crow"), line_k=.8,
                          nose=dict(top=13.2, tip=7.6, w0=1.1, w1=2.2, h0=.6, h1=2.9, round=.8, wing=.35, drop=1.1))


def guard(p):
    """Strážný: vysoký a rozložitý, prošívaná modrá suknice, ocelové rameno, náramky a železný klobouk, rudý plášť a kopí."""
    st = Bench(p)
    p.build = [(-34, 15.2, 10.4), (-29.5, 15.4, 10.4), (-21, 17.6, 12.0), (-13, 20.4, 13.4, -.2), (-7, 21.4, 12.8, -.2), (-3, 20.8, 11.2), (-.6, 17.8, 9.6), (1.4, 12.6, 8.2), (3, 7.4, 7)]
    top = p.top

    def quilt(x, z, d, a, ink):
        line = np.minimum(abs(np.sin(a*7.2+z*.28)), abs(np.sin(a*7.2-z*.28))) < .1
        return put(line, tone("denim", .55, x+d, z), ink)
    robe(st, p, "denim", "gold", stripe=False, deco=quilt, calm=.35)
    skirt(st, p, "denim", "gold", stripe=False, reach=.53, band=.9, full=.7)

    def mail(x, z, d):
        u, s = st.lap.where(x, z, d)
        return tone("slate dusk ash mist", 1.2+1.1*np.sin(u*26)*np.sin(z*2.6), x+d, z)
    u, s = np.meshgrid(np.arange(96)*COLS/96, np.array((.44, .52, .56, .6, .602, .55, .46)))
    out = np.array((.2, .4, .5, .5, -.2, -.3, -.4))[:, None]+.25*np.sin(u*6.5)*np.linspace(0, 1, 7)[:, None]
    st.drape(mail, u, s, out, closed=True, caps=False)
    belt(st, p, "gold", "gold")

    def gorget(x, z, d):
        steel = tone("steel", 2.0+.9*np.sin(np.arctan2(d+4, x)*2+1.1)+.3*np.sin(z*.8), x+d, z, .5)
        return put(abs(z-top-1.1) < .3, INK["dusk"], steel)
    ring_on(st, {"chest": .75, "neck": .25}, gorget, p, ((-3.6, 1.0), (-3.4, 2.0), (-1.4, 2.2), (.6, 1.7), (2.4, 1.6), (3.6, 1.9), (3.7, .8)), top, 56)
    for tag, s in (("a", 1), ("b", -1)):
        sleeve(st, p, tag, "denim", "denim", .74, 1.08, loose=False)
        hand(st, p, tag)
        x0, zs, ze, zw, n = s*p.arm_x, p.shoulder, p.elbow, p.wrist, 28
        a = np.arange(n)*TAU/n
        for bone, prof in ((f"sh_{tag}", ((6.4, .6), (5.8, 3.6), (4.2, 5.9), (1.4, 7.4), (-1.6, 8.0), (-2.6, 8.3), (-2.8, 7.6))),
                           ({f"sh_{tag}": .5, f"upper_{tag}": .5}, ((-1.6, 6.8), (-4.0, 7.5), (-5.8, 7.8), (-6.0, 7.1))),
                           (f"upper_{tag}", ((-5.0, 6.4), (-7.4, 7.0), (-9.2, 7.3), (-9.4, 6.6)))):
            def plate(x, z, d, low=zs+prof[-1][0]):
                steel = tone("steel", 2.0+1.1*np.cos(np.arctan2(d, (x-x0)*s)*1.5-.8)+.25*np.sin(z*2), x+d, z, .5)
                return put(z < low+.75, tone("gold", 1.9+.4*np.sin(d), x+d, z), steel)
            st.ring(bone, plate, np.array([np.stack((x0-s*.9+np.cos(a)*r, zs+z-.5*abs(np.sin(a)), np.sin(a)*r*1.06), 1) for z, r in prof]), caps=False)

        def bracer(x, z, d):
            steel = tone("steel", 1.9+1.0*np.sin(np.arctan2(d, x-x0)*2+.6), x+d, z, .5)
            return put((abs(z-ze+7.4) < .4) | (abs(z-zw-3.2) < .4), INK["dusk"], steel)
        prof = ((ze-5.5, 5.0), (ze-5.3, 5.7), (ze-6.4, 5.8), (ze-10, 5.4), (zw+2.6, 4.7), (zw+1.6, 4.9), (zw+1.5, 4.2))
        st.ring(f"fore_{tag}", bracer, np.array([np.stack((x0+np.cos(a)*r, np.full(n, z), np.sin(a)*r*1.06), 1) for z, r in prof]), caps=False)
        trousers(st, p, tag, "black", 18, 4.6, 5.4, 5.2)
        boot(st, p, tag, "slate", "steel", 21, 1.1)
    cloak(st, p, "umber wine red red", "black umber wine red")
    # Dlouhá hranatá tvář, silná brada, zlomené obočí.
    h = Head(st, p, cran=(0, 16.6, -1.6, 12.9, 11.0, 12.3), mid=(0, 11, 2.8, 11.2, 9.8, 9.4), cheek=(6.0, 9.0, 5.8, 4.3, 3.4, 4.6), jaw=(5.6, 4.4, .8, 4.8, 5.0, 6.6),
             chin=(0, .8, 7.6, 4.4, 2.8, 3.8), brow=1.7, blush=(7.4, 9.0, 1.7, 1.0))
    h.face()
    h.scalp("brown", level=1.3)
    for k, a in enumerate(np.arange(72, 290, 21)):
        h.lock("brown", a, a+5, 50, np.interp(abs(180-a), (0, 60, 108), (3.0, 5.0, 8.5)), 3.0, 1.0, k*1.3, 1.5, 1.02)
    beard(st, h, "umber bark bark clay", 8.0, .98, 1.45, rows=3, point=.5, mouth=(4.6, 2.5), tache=1.1)
    kettle(st, p, h)
    return st, spear(p), dict(brow="umber", iris=("black", "navy", "denim"), lash="black", lash_k=.7, flick=0, brow_size=1.35, brow_arch=.4, bush=.4, brow_tilt=-5, brow_z=-1.3,
                              eye_size=.86, eye_h=.84, lid=.8, tilt=.25, mouth_w=.95, lines=("fore",), nose=dict(top=13.8, tip=7.6, w0=1.4, w1=2.0, h0=1.3, h1=2.5, round=.2, wing=.3))


def cloak(st, p, cloth, trim):
    """Plášť: šerpa přes hruď od pravého ramene, spona, látka splývá po zádech až pod kolena."""
    top, belly = p.top, p.bones["belly"][2]
    hang = torso_weights(p)
    t = np.linspace(-1, 1, 40)

    def wave(t, k):
        return 1.15*np.sin(t*9.5+.7*np.sin(t*4))*k

    def paint(x, z, d):
        fold = np.sin(np.arctan2(x, 2-d)*6.7+.7*np.sin(np.arctan2(x, 2-d)*4))
        return put(z < p.dims["hips"]*.16+5.6, tone(trim, 1.2+.7*fold, x+d, z), tone(cloth, 1.35+.95*fold, x+.6*d, z))
    # Horní polovina drží trup, od pasu leží látka na mřížce hábitu; v pase se kousek překrývají.
    high = []
    for q in np.linspace(0, 1, 11):
        z = top+2.4+(belly-4-top-2.4)*q
        high.append(on_torso(p, -FRONT+t*(1.42+.12*q), z-1.6*(1-abs(t))*(1-q), 3.1+.5*q-.9*smooth(.88, 1, q)+wave(t, q)))
    st.cloth(hang, paint, np.array(high), .8)
    uu, ss = np.meshgrid(8-t*2.95, np.linspace(.01, .84, 18))
    out = 3.7+1.9*smooth(0, .7, ss)+wave(-(uu-8)/2.95, .8+1.1*ss)
    uu = 8+(uu-8)*(1+.1*ss)
    st.drape(paint, np.concatenate((uu, uu[:, ::-1]), 1), np.concatenate((ss, ss), 1), np.concatenate((out, out[:, ::-1]-.8), 1), closed=True)
    # Šerpa zepředu a límec kolem krku.
    grid = []
    for q in np.linspace(0, 1, 20):
        a0, zc, w = np.radians(90+62-118*q), -1.0-24.5*q**1.05, 4.6-1.0*q
        grid.append([on_torso(p, a0-dx*.042*w, top+zc+dx*w*.72, 1.75+.45*np.sin(dx*8)) for dx in np.linspace(1, -1, 13)])
    st.cloth(hang, lambda x, z, d: tone(cloth, 1.6+.8*np.sin((x*.72+z*.68)*1.5+.5*np.sin(x*.3)), x+.6*d, z), np.array(grid), .8)
    a = np.linspace(0, TAU, 41)
    rows = np.column_stack((on_torso(p, a, top+1.2+1.0*np.sin(-a), 2.6), 2.5+.5*np.sin(a*5)))
    st.rod("chest", lambda x, z, d: tone(cloth, 1.7+.9*np.sin(np.arctan2(d, x)*7+z*1.1), x+d, z), rows, 64, 10, guide=(0, 1, 0))
    q = on_torso(p, np.radians(90+44), top-3.6, 3.4)
    st.stone("chest", lambda x, z, d: tone("gold", 2.3+.7*np.sin(np.hypot(x-q[0], z-q[1])*3), x, z), q, (1.1, 2.6, 2.6), ((-.45, .1, 1), (1, 0, .4), (0, 1, 0)), sides=14)


def spear(p):
    """Kopí: jasanové ratiště, tulej a listový hrot s vystouplým žebrem."""
    st = Bench(Person(p.rig+"_staff", p.look, p.dims))
    low, high = p.dims["staff"]

    def wood(x, z, d):
        a = np.arctan2(d, x)
        return put(abs(z) < 6, tone("umber clay rust", 1.1+np.sin(z*3+a), x*3, z), tone("umber bark clay rust", 1.7+.6*np.sin(a*3+z*.1), x*3+d, z))
    st.rod("pelvis", wood, [(.25*np.sin(z*.07), z, .2*np.sin(z*.05), 1.45) for z in np.linspace(low+3, high, 26)], 26, 10)
    ring = np.arange(12)*TAU/12

    def steel(x, z, d):
        return tone("steel", 2.1+.65*np.sign(x+.01)*np.sign(d+.01)+.4*np.sin(z*.6), x+d, z, .4)
    st.ring("pelvis", steel, np.array([np.stack((np.cos(ring)*r, np.full(12, z), np.sin(ring)*r), 1) for z, r in
                                       ((high+3, 1.2), (high+2.4, 2.0), (high-4, 2.15), (high-4.6, 2.5), (high-5.6, 2.5), (high-6, 1.4))]), soft=False)
    blade = ((high+2, 1.5, 1.4), (high+5, 2.0, 1.2), (high+8.5, 4.4, 1.15), (high+12, 4.0, 1.05), (high+17, 2.3, .8), (high+21.5, .15, .1))
    shape = ((1, 0), (.45, .45), (0, 1), (-.45, .45), (-1, 0), (-.45, -.45), (0, -1), (.45, -.45))
    st.ring("pelvis", steel, np.array([[(a*w, z, b*t) for a, b in shape] for z, w, t in blade[::-1]]), soft=False)
    st.rod("pelvis", steel, [(0, low, 0, .5), (0, low+1.5, 0, 1.5), (0, low+5, 0, 1.8)], 5, 10, soft=False)
    st.gem = st.count
    return st


HAIR = {"blond": "clay rust gold yellow cream", "brown": "black umber bark clay rust", "black": "black night slate dusk dusk", "red": "umber clay brick rust tan",
        "grey": "slate dusk ash mist white", "chestnut": "black umber clay rust tan"}
#: Rampa kůže, poslední barva jsou zarudlé tváře.
SKIN = {"fair": "clay rust tan peach peach salmon", "tan": "umber clay rust tan tan salmon", "brown": "black umber clay rust rust brick"}
CREAM, BRICK = "tan cream cream white", "umber wine brick salmon"


def outfit(cloth, trim, hair, skin, under, hat_, show, **face):
    """Podoba obyvatele: barvy míst, viditelné skupiny dílů a odchylky tváře."""
    return dict(ink=dict(cloth=cloth, trim=trim, hair=HAIR[hair], skin=SKIN[skin], under=under, hat=hat_), show=show.split(), face=face)


def villager(p):
    """Vesničan: mladý, šlachovitý, mechová halena po kolena s rozhalenkou, kalhoty, delší plavé vlasy. Základ pro obyvatele v pozadí."""
    st = Bench(p)
    p.skin = "*skin"
    p.build = [(-31, 12.6, 8.8), (-26.5, 12.6, 8.8), (-19, 14.2, 10.0), (-11, 16.0, 11.2, -.3), (-6, 16.8, 10.8, -.4), (-2.5, 16.6, 9.8), (-.6, 14.6, 8.6), (1.2, 10.4, 7.2), (3, 6.4, 6.2)]
    cloth, trim, z0, top = "*cloth", "*trim", waisted(p), p.top

    def neckline(x, z, d, a, ink):
        """Rozhalenka: košile v klínu výstřihu a šněrování."""
        q = (top+1-z)/9
        half = 4.4*(1-q)
        gap = (abs(x) < half) & (q < 1) & (d > 0)
        ink = put(gap, tone("white", 1.9+.5*np.sin(x*2.2), x, z), ink)
        ink = put(gap & (abs(((z-top)*.42+abs(x)*.24) % 1-.5) < .13), tone("umber clay", .7, x, z), ink)
        return put((abs(abs(x)-half) < .55) & (q < 1.04) & (d > 0), tone(cloth, .5, x, z), ink)
    robe(st, p, cloth, trim, stripe=False, deco=neckline)
    skirt(st, p, cloth, trim, stripe=False, reach=.54, band=.89, full=.85)
    belt(st, p, "leather", "gold")
    for tag in "ab":
        sleeve(st, p, tag, cloth, trim, .78, .98, loose=False)
        hand(st, p, tag)
        trousers(st, p, tag, "*under", 13, 4.0, 4.7, 4.5)
        boot(st, p, tag, "umber", "bark", 15.2)
    st.group = "vest"

    def vest(x, z, d):
        edge = off_front(angle_on(p, x, z, d)) < np.interp(z, (z0, top+1), (.52, .4))
        return tone("leather", np.where(edge, 1.0, 1.9+.4*np.sin(x*.7+z*.2)), x+.6*d, z)
    layer(st, p, vest, top+1.2, z0+1.8, lambda t: .3+.14*t, 1.0)
    st.group = "satchel"

    def hide(x, z, d):
        return tone("leather", 2.0+.4*np.sin(x*.8+z*.5), x+d, z)
    strap(st, p, hide, [(148, 1.0), (120, -7), (70, -17), (28, -25), (0, -28)], 1.3, 1.5)
    strap(st, p, hide, [(148, 1.0), (200, 1.0), (260, -8), (310, -20), (352, -28)], 1.3, 1.5)
    q = on_torso(p, -.1, z0-7.5, 4.4)
    st.stone("pelvis", lambda x, z, d: put(abs(z-q[1]-.4) < .5, INK["umber"], hide(x, z, d)), q, (4.6, 5.4, 2.4), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), power=.6, sides=16)
    st.group = ""
    # Úzký dlouhý obličej, výrazná brada.
    h = Head(st, p, cran=(0, 16.8, -1.4, 12.6, 11.2, 12.2), mid=(0, 11, 3.0, 10.4, 9.6, 9.4), cheek=(5.0, 7.8, 5.8, 4.5, 4.0, 4.8), jaw=(4.4, 4.8, .6, 4.5, 4.6, 6.2),
             chin=(0, 1.6, 7.4, 3.8, 2.7, 3.9), brow=.8, blush=(7.0, 7.6, 1.9, 1.2))
    h.face(blush="skin5")
    ramp = "*hair"
    h.scalp(ramp, level=2.0)
    k = 0
    st.group = "parted"
    for a in np.arange(78, 288, 19):                                   # vlasy po límec, pěšinka na straně
        k += 1
        h.lock(ramp, a, a+7*np.sin(k*1.7), 34, np.interp(abs(180-a), (0, 60, 102), (0, 2.6, 6.0)), 3.2, 1.0, k*1.3, 2.3, 1.02, flick=1.8)
    for a0, a1, low, w in ((-20, 40, 19.0, 3.0), (-22, 60, 16.0, 3.0), (-24, 76, 10.5, 2.8), (-24, -48, 18.2, 2.6), (-28, -66, 14.4, 2.8), (-34, -80, 9.0, 2.8), (-20, 14, 21.0, 2.8)):
        k += 1
        h.lock(ramp, a0, a1, 26, low, w, .9, k*1.9, 2.5, 1.02+.012*(k % 3))
    st.group = "short"
    for a in np.arange(-172, 178, 22):
        k += 1
        h.lock(ramp, a, a+16*np.sin(k*1.7), 20, np.interp(abs(a), (0, 40, 70, 110, 180), (21.4, 20.2, 14.6, 9.5, 4.6))+np.sin(k*2.1), 3.3, .95, k*1.3, 2.2, 1.01, flick=.6)
    for a in range(0, 360, 60):
        k += 1
        h.lock(ramp, a, a+40, 3, 24.6, 3.4, .9, k*1.7, 2.5, 1.045)
    st.group = "beard"
    beard(st, h, ramp, 7.0, .96, 1.9, rows=3, point=.5, mouth=(4.5, 2.5))
    st.group = "tache"
    moustache(st, h, ramp, 1.05, 2.1, drop=.5)
    st.group = "straw"
    straw(st, p, h)
    st.group = "cap"
    bonnet(st, p, h, "*hat", "leather", None, 1.02, 4.4, (-2.4, -1.0))
    looks = [outfit("moss", "rust tan tan peach", "blond", "fair", "brown", "rust", "parted"),
             outfit("rust", CREAM, "brown", "fair", "slate", "bark clay rust tan", "short vest", iris=("black", "umber", "clay")),
             outfit("slate", CREAM, "black", "tan", "brown", BRICK, "short beard cap", iris=("black", "umber", "clay"), brow_size=1.5, eye_size=.9),
             outfit("abyss teal teal mint", CREAM, "red", "fair", "leather", "navy", "parted tache", iris=("black", "ocean", "sky"), tilt=.4),
             outfit("rust gold gold yellow", "umber clay clay rust", "chestnut", "tan", "moss", "wine", "straw short", iris=("black", "umber", "clay"), lid=.8),
             outfit(BRICK, CREAM, "grey", "fair", "slate", "slate", "short beard vest", iris=("black", "slate", "ash"), lines=("bag", "crow"), lid=.78, brow_size=1.4),
             outfit("umber bark clay rust", "moss leaf leaf lime", "blond", "fair", "moss", "moss", "parted cap satchel", eye_size=1.02),
             outfit("abyss ocean sky cyan", CREAM, "black", "brown", "slate", CREAM, "short satchel", iris=("black", "umber", "clay"), eye_size=.98),
             outfit("dusk ash mist white", "umber clay clay rust", "red", "fair", "brown", "rust", "short beard straw", brow_size=1.3)]
    return st, None, dict(brow="hair1", iris=("black", "forest", "leaf"), lash="umber", lash_k=.8, flick=0, brow_size=.95, brow_arch=.8, eye_size=.96, eye_h=.95, lid=.92,
                          skin="skin3", crease="skin2", nostril="skin1", mouth_w=1.05, nose=dict(top=12.8, tip=8.2, w0=.95, w1=1.7, h0=.5, h1=2.3, round=.25), looks=looks)


def townswoman(p):
    """Měšťanka: štíhlý pas, široká cihlová sukně, šněrovaný živůtek, smetanový šátek, zrzavé vlasy. Základ pro ženy v pozadí."""
    st = Bench(p)
    p.skin = "*skin"
    p.build = [(-29.5, 11.2, 8.2), (-25, 10.8, 8.0), (-20.5, 11.6, 8.8, -.3), (-14.5, 13.8, 11.0, .3), (-11, 14.4, 11.4, .4), (-6.5, 14.4, 10.0, -.2), (-2.5, 14.0, 8.8), (-.6, 12.4, 7.8),
               (1.2, 9.2, 6.6), (3, 5.8, 5.6)]
    cloth, trim, top = "*cloth", "*trim", p.top

    def bodice(x, z, d, a, ink):
        q = np.clip((top-4-z)/18, 0, 1)
        half = 3.4-1.7*q
        low = (d > 0) & (z < top-4)
        lace = abs(abs(((z-top)*.34) % 1-.5)*2-abs(x)/half) < .17
        ink = put(low & (abs(x) < half), tone(trim, 1.9+.3*np.sin(z), x, z), ink)
        ink = put(low & (abs(x) < half) & lace, tone("umber wine", .8, x, z), ink)
        ink = put(low & (abs(abs(x)-half) < .4), tone(cloth, .5, x, z), ink)
        neck = (np.hypot(x/8.2, (z-top-1.5)/6.2) < 1) & (d > 0)
        return put(neck, tone(trim, 1.8+.6*np.sin(np.arctan2(x, z-top-1.5)*11), x, z), ink)
    robe(st, p, cloth, trim, stripe=False, deco=bodice, calm=.6)
    skirt(st, p, cloth, trim, stripe=False, full=1.35, band=.94)
    belt(st, p, trim, "gold", buckle=False)
    st.group = "apron"

    def apron(x, z, d):
        u, s = st.lap.where(x, z, d)
        linen = tone("*under", 1.9+.55*np.sin(x*.75+.5*np.sin(z*.2)), x+.6*d, z)
        return put((s > .66) & (s < .7), tone(cloth, 1.4, x, z), put(s > .735, tone("*under", 1.0+np.sin(u*30), x, z), linen))
    lap_panel(st, apron, .1, 3.9, 0, .78, 2.5, wave=.8, corner=.06)
    st.group = "shawl"
    capelet(st, p, "*hat", .9, "*trim", drop=3.0, wave=.7)
    st.group = ""
    for tag in "ab":
        sleeve(st, p, tag, cloth, trim, .92, .92)
        hand(st, p, tag)
        boot(st, p, tag)
    # Srdčitý obličej: široké lícní kosti, malá brada, velké oči.
    h = Head(st, p, cran=(0, 16.8, -1.4, 12.8, 11.0, 12.2), mid=(0, 11.2, 3.0, 10.8, 9.2, 9.5), cheek=(5.6, 8.2, 5.8, 4.6, 3.8, 4.7), jaw=(3.8, 5.8, .4, 4.4, 4.2, 6.0),
             chin=(0, 2.2, 7.4, 2.9, 2.2, 3.4), blush=(7.6, 7.8, 2.2, 1.3))
    h.face(ears=False, blush="skin5")
    ramp = "*hair"
    h.scalp(ramp, level=1.7)
    k = 0
    for s in (-1, 1):
        for a0, a1, low, w in ((4, 50, 18.4, 2.6), (3, 66, 13.0, 2.6), (2, 30, 21.0, 2.5)):
            k += 1
            h.lock(ramp, s*a0, s*a1, 32, low, w, .85, k*1.9, 2.3, 1.0+.012*(k % 3))
    st.group = "scarf"
    kerchief(st, p, h, "*hat", "*trim")
    for s in (-1, 1):                                                  # prameny u spánků
        for st.group in ("bun", "long"):
            h.ear(s)
            h.lock(ramp, s*66, s*80, 40, 12, 1.9, .8, s+2, 2.2, 1.02, hang=(s*12.2, 2.0, 5.0))
    st.group = "bun"
    for a in np.arange(84, 280, 21):                                   # vyčesané dozadu a stočené v týle
        k += 1
        h.lock(ramp, a, 180+(a-180)*.3, 30, 9.0, 3.4, .95, k*1.3, 2.1, 1.02)
    bun(st, h, ramp, 13.0, -13.2, 2.2)
    st.group = "long"
    for a in np.arange(82, 284, 20):
        x = np.sin(np.radians(a))
        k += 1
        h.lock(ramp, a, a, 40, 13, 3.6, 1.0, k*1.3, 2.1, 1.02, hang=(x*12.4, -9.0+1.6*np.sin(k*2.1)+4*x*x, -13.6+5.5*x*x), count=12)
    looks = [outfit("brick", CREAM, "red", "fair", "white", "tan peach cream white", "scarf"),
             outfit("abyss teal teal mint", "white", "brown", "fair", "white", "moss", "bun apron", iris=("black", "umber", "clay")),
             outfit("slate dusk ash mist", CREAM, "grey", "fair", "white", "plum violet violet orchid", "bun shawl", iris=("black", "slate", "ash"), lines=("fold", "bag", "crow"), lid=.82),
             outfit("abyss ocean sky cyan", "white", "blond", "fair", "white", "wine", "long", iris=("black", "ocean", "sky")),
             outfit("rust gold gold yellow", "umber clay clay rust", "black", "tan", CREAM, BRICK, "scarf apron", iris=("black", "umber", "clay")),
             outfit("umber bark clay rust", CREAM, "chestnut", "tan", "white", "navy", "long apron shawl", iris=("black", "umber", "clay")),
             outfit("forest moss leaf lime", CREAM, "black", "brown", "white", "rust gold gold yellow", "scarf shawl", iris=("black", "umber", "clay"), eye_size=1.03)]
    return st, None, dict(brow="hair1", iris=("black", "forest", "moss"), lash="black", brow_size=.62, brow_arch=1.5, flick=1.5, eye_size=1.0, tilt=.35, lid=.93, mouth_w=.92,
                          skin="skin3", crease="skin2", nostril="skin1", nose=dict(top=12.0, tip=8.6, w0=.75, w1=1.35, h0=.3, h1=1.85), looks=looks)


def sailor(p):
    """Námořník: rozkročený, hruď jako sud, tmavomodrá halena s bílými lemy, pruhované tričko, červený šátek a čapka, rezavý plnovous."""
    st = Bench(p)
    p.build = [(-31.5, 15.2, 10.8), (-27.5, 15.4, 11.0), (-20, 17.8, 12.8, .2), (-12, 19.4, 13.6, .3), (-6, 19.4, 12.0), (-2.5, 18.6, 10.4), (-.6, 16.2, 9.2), (1.2, 11.6, 7.8), (3, 7, 6.6)]
    top = p.top

    def stripes(x, z, d, a, ink):
        q = (top+1-z)/21
        half = 9.5*(1-q)
        gap = (abs(x) < half) & (q < 1) & (d > 0)
        ink = put(gap, np.where(np.sin(z*1.75) > .1, tone("white", 2.2, x, z), tone("night navy denim", 1.1, x, z)), ink)
        return put((abs(abs(x)-half-.5) < .75) & (q < 1.05) & (d > 0), tone("white", 1.9, x, z), ink)
    robe(st, p, "deep", "white", stripe=False, deco=stripes)
    skirt(st, p, "deep", "white", stripe=False, reach=.4, band=.86, full=.6)
    belt(st, p, "white", "gold")
    a = np.linspace(FRONT+.3, FRONT+TAU-.3, 40)                        # šátek kolem krku s uzlem

    def fold(x, z, d):
        return tone("red", 1.9+.8*np.sin(z*1.9+np.arctan2(d, x)*4), x+d, z)
    rows = np.column_stack((on_torso(p, a, top+1.4+1.3*np.sin(-a)-3.6*smooth(.6, 1, np.sin(a)), 1.4), 2.1+.25*np.sin(np.arange(40))))
    st.rod("chest", fold, rows, 60, 10, guide=(0, 1, 0))
    q = on_torso(p, FRONT, top-4.4, 2.2)
    st.stone("chest", fold, q, (2.3, 1.9, 1.7), sides=12)
    for s in (-1, 1):
        st.strand("chest", "red", [q, q+(s*2.4, -3.4, .8), q+(s*4.2, -8.4, .6)], 2.4, .5, q-(0, 0, 9), 1.9, 9, tip=.45, seed=s)
    for tag in "ab":
        sleeve(st, p, tag, "deep", "white", .98, 1.06)
        hand(st, p, tag)
        trousers(st, p, tag, "slate dusk ash mist", 5.5, 4.0, 5.3, 6.9)
        boot(st, p, tag, "leather", "umber", wide=1.05)
    # Ošlehaná široká tvář, plné líce, velký kulatý nos.
    h = Head(st, p, cran=(0, 16.4, -1.4, 13.4, 10.8, 12.3), mid=(0, 11, 2.8, 11.8, 9.4, 9.6), cheek=(6.4, 8.4, 6.0, 5.0, 3.9, 5.0), jaw=(5.6, 4.8, .6, 5.4, 4.8, 6.6),
             chin=(0, 1.8, 7.4, 4.6, 2.8, 3.9), brow=1.2, blush=(7.8, 8.6, 2.4, 1.4))
    h.face()
    h.scalp("rust", level=1.3)
    for k, a in enumerate(np.arange(70, 292, 20)):
        h.lock("rust", a, a+10*np.sin(k*1.7), 46, np.interp(abs(180-a), (0, 60, 110), (2.4, 4.4, 8.0)), 3.2, 1.1, k*1.3, 1.7, 1.03, flick=2.6)
    beard(st, h, "umber clay rust rust tan", 9.5, 1.12, 2.0, rows=4, point=.75, mouth=(4.7, 2.6), wave=1.1, tache=1.25)
    bonnet(st, p, h, "red", "plum", "plum", 1.0, 4.2, (-3.0, -1.4))
    return st, None, dict(brow="clay", iris=("black", "ocean", "sky"), lash="umber", lash_k=.75, flick=0, brow_size=1.4, bush=.7, brow_tilt=2,
                          eye_size=.86, eye_w=1.04, eye_h=.8, lid=.82, mouth_w=1.1, lines=("crow", "fore"),
                          nose=dict(top=12.6, tip=8.0, w0=1.2, w1=2.5, h0=.6, h1=2.4, round=1.0, wing=.3, drop=1.1))


#: jméno → (stavba, klouby cípu kapuce, klobouku nebo šátku v osách hlavy: x, z, d)
TOWN = {"npc_elder": (elder, [(0, 26.8, -11), (0, 25.6, -17)]), "npc_teacher": (teacher, [(-.5, 44, -.8), (-1.2, 56, -2.4)]),
        "npc_baker": (baker, None), "npc_smith": (smith, None), "npc_merchant": (merchant, None), "npc_guard": (guard, None),
        "npc_villager": (villager, None), "town_woman": (townswoman, [(0, 6, -13)]), "town_sailor": (sailor, None)}
