"""Zkouška zvuku řízeného událostmi (do hry nejde): aréna prvního bosse.

Hrdina jde po kamenné dlažbě a pak po trávě, u ohně (smyčka ohně v prostoru), střih na protizáběr (oheň
přejde z levé strany na pravou), kouzlo s nabitím, výbojem, svistem a dopadem, řev a dupnutí bosse a konec
doznívačkou. Postavy nemluví ani nevzdychají (repliky nesou titulky), hrdinu je slyšet jen po krocích,
hábitu a holi; boss je kamenný – před dupnutím je slyšet, jak se jeho tělo dává do pohybu.

Hrdinu vede rozvrh akcí loutky (film/puppet.py): chůzi, zastavení, kouzlo i leknutí hraje sama a sama hlásí
došlapy (krok asi půl metru, tedy kolem dvou za sekundu), klepnutí hole o zem a šustění hábitu. Scéna jí jen
říká, po čem jde (kámen, nebo tráva). Zvuk ucuknutí doplní mixér podle gesta v záznamu loutky.

Záběry (20 s):
  A 0,0–4,6   jízda podél hrdiny po kameni, oheň vlevo v pozadí
  B 4,6–8,0   hrdina vejde do trávy, kamera z jihu (oheň vlevo)
  C 8,0–10,0  protizáběr ze severovýchodu (oheň vpravo), zastaví se, ťukne holí
  D 10,0–12,6 kouzlo: rozmach hábitu, nabíjení, výboj, střela, dopad do bosse
  E 12,6–16,2 boss: zavrčí, zařve, dupne, hrdina ucukne
  F 16,2–20,0 celek zezadu, druhé dupnutí, zatmívačka
"""
import math

from film import fx, kit
from film.puppet import Actor
from film.motion import CAST_PEAK
from film.timeline import noise, pulse, ramp
from film.world import Location
from scenes._bossa import crossed, jolts
from scenes._mezihry import Campfire

META = {
    "id": "zkouska_zvuk", "duration": 20.0, "internal": True, "locations": ["boss_r1"],
    "sound": {
        "ambience": [(0.0, 20.0, "room_arena", 1.0), (0.0, 20.0, "wind", 0.35)],
        "reverb": "arena",
        "music": [{"file": "boss_type_guardian.ogg", "at": 0.8, "from": 0.0, "gain": -3.0, "fade_in": 2.5,
                   "fade_out": 2.2}],
        "duck": [(15.4, 15.95, 3.0), (16.1, 16.65, 4.0)],       # hudba pustí ke slovu skřípění kamenných kloubů před dupnutím
    },
}
V = kit.Vector
ARRIVE = 8.6                              # hrdina dojde na místo a otočí se k bossovi (hůl si opře sám)
CAST = 10.75                              # začátek gesta kouzla (vrchol v CAST_PEAK délky 1,6 s)
CAST_LEN = 1.6
FIRE_AT = CAST + CAST_PEAK * CAST_LEN     # kouzlo vyletí
HIT = FIRE_AT + 0.55                      # dopad do bosse
GROWL, ROAR = 12.9, 13.7
STOMPS = (15.95, 16.65)                   # až po doznění řevu, jinak by dupnutí zaniklo
CHARGE_AT = CAST + 0.21                  # první jiskry na holi (snímek 263)
LIFT = 0.5                                # jak dlouho před dupnutím boss zvedá nohu (kamenné tělo zaskřípe)
GASP = ROAR + 0.05                        # hrdina před řevem ucukne
POPS = (2.1, 6.55, 9.7)                    # lusknutí ohně (vždy i se spŕškou jisker)
GRASS = (12.6, 17.6, -14.4, -10.6)        # x0, x1, y0, y1 travnatého ostrůvku


def on_grass(p) -> bool:
    return GRASS[0] <= p.x <= GRASS[1] and GRASS[2] <= p.y <= GRASS[3]


class StoneDummy:
    """Pro zkoušku kontaktů a řevu. Objemové kamenné díly podle guardian() v tools/art/bosses.py."""

    def __init__(self, st, at, target):
        def joint(parent, xyz):
            obj = st.add("Kloub", None, at=xyz)
            obj.parent = parent
            return obj

        def rock(parent, xyz, whd, color, bevel=0.07, tilt=0):
            obj = st.box(whd, xyz, color, lit=color not in ("cyan", "amber", "ice"))
            obj.parent = parent
            obj.rotation_euler.y = tilt
            if bevel:
                edge = obj.modifiers.new("Otluk", "BEVEL")
                edge.width, edge.segments = bevel, 1
            return obj

        self.root = root = joint(None, at)
        root.rotation_euler.z = math.atan2(target.x - at.x, at.y - target.y)
        self.chest = chest = joint(root, (0, 0, 1.15))
        rock(chest, (0, 0, -0.24), (1.45, 0.96, 0.55), "slate", 0.15)
        rock(chest, (0, 0, 0.14), (1.7, 1.04, 0.86), "dusk", 0.18)
        rock(chest, (0, 0, 0.69), (2.12, 1.21, 0.85), "ash", 0.22)
        for size, depth, color in ((0.61, -0.62, "slate"), (0.41, -0.69, "cyan"), (0.2, -0.75, "ice")):
            rock(chest, (-size * 0.354, depth, 0.97 - size * 0.354), (size, 0.14, size), color, 0.03, math.pi / 4)
        self.arms, self.feet, self.jaws = {}, {}, {}
        for side in (-1, 1):
            x = side * 0.62
            foot = self.feet[side] = joint(root, (x, 0, 0))
            rock(foot, (0, -0.16, 0), (0.96, 1.13, 0.41), "slate", 0.09)
            rock(foot, (0, 0, 0.3), (0.72, 0.81, 0.92), "dusk", 0.13)
            rock(foot, (0, -0.4, 0.45), (0.63, 0.33, 0.57), "ash", 0.12)
            arm = self.arms[side] = joint(chest, (side * 1.26, 0, 1.28))
            rock(arm, (0, 0, -0.89), (0.52, 0.64, 1.18), "slate")
            rock(arm, (0, 0, -0.38), (1.02, 1.2, 1.03), "dusk", 0.22, -side * 0.12)
            rock(arm, (0, 0, 0.42), (0.52, 0.62, 0.52), "ash", 0.14, side * 0.3)
            rock(arm, (0, -0.1, -1.35), (0.71, 0.86, 0.69), "ash", 0.12)
            rock(arm, (0, -0.23, -1.81), (0.9, 0.93, 0.78), "slate", 0.16)
            for dx in (-0.25, 0, 0.25):
                rock(arm, (dx, -0.66, -1.67), (0.22, 0.21, 0.45), "dusk", 0.055)
            face = joint(chest, (side * 0.355, -0.32, 1.59))
            rock(face, (0, 0, 0), (0.69, 0.86, 0.65), "ash", 0.06 if side < 0 else 0.18)
            rock(face, (0, -0.41, 0.32), (0.68, 0.21, 0.16), "slate", 0.04, -side * 0.09)
            for dx in (-0.15, 0.15):
                rock(face, (dx, -0.435, 0.19), (0.17, 0.06, 0.07 if side < 0 else 0.13),
                     "cyan" if side < 0 else "amber", 0.015)
            rock(face, (0, -0.23, -0.24), (0.57, 0.18, 0.29), "night")
            self.jaws[side] = rock(face, (0, -0.13, -0.16), (0.64, 0.61, 0.19), "dusk", 0.05)

    def pose(self, t):
        roar = pulse(t, ROAR - 0.15, 1.72, 0.14)
        flinch = pulse(t, HIT, 0.58, 0.1)
        drop = sum(pulse(t, s, 0.43, 0.13) for s in STOMPS)
        self.chest.location.z = 1.15 + 0.03 * math.sin(t * 2.4) - 0.14 * drop + 0.1 * roar
        self.chest.rotation_euler.x = -0.19 * flinch + 0.11 * roar + 0.17 * drop
        self.chest.location.x = 0
        for side, s in zip((-1, 1), STOMPS):
            lift = pulse(t, s - LIFT, LIFT, 0.73)
            self.feet[side].location.z = 0.42 * lift
            self.chest.location.x -= side * 0.18 * lift
            self.arms[side].rotation_euler.y = -side * (0.12 + 0.52 * roar + 0.2 * lift)
            self.arms[side].rotation_euler.x = 0.1 + 0.28 * lift + 0.06 * math.sin(t * 2.4 + side)
            self.jaws[side].location.z = -0.19 - 0.19 * roar - 0.035 * pulse(t, GROWL, 0.78)

    def foot(self, index):
        return self.root.matrix_world @ self.feet[(-1, 1)[index]].location


def build(st: kit.Stage) -> None:
    st.arena = arena = Location(st, "boss_r1")
    P, B = arena.player, arena.boss_spawn
    # travnatý ostrůvek (filmové obohacení) – skvrny a stébla, ať je jasné, kde začíná tráva
    x0, x1, y0, y1 = GRASS
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    st.ground(5.2, 26, color=lambda x, y: kit.patches(x, y, ["leaf", "moss", "forest", "lime"], 0.8),
              height=lambda x, y: P.z + 0.02, center=(cx, cy))
    for k in range(140):
        gx = x0 + (x1 - x0) * ((k * 0.618) % 1)
        gy = y0 + (y1 - y0) * ((k * 0.382 + 0.17) % 1)
        st.box((0.04, 0.04, 0.12 + 0.18 * ((k * 0.73) % 1)), (gx, gy, P.z + 0.02), ("leaf", "lime", "moss")[k % 3])
    st.fire_at = V((7.6, -10.4, P.z))
    st.fire = Campfire(st, st.fire_at, 1.0, seed=4)
    st.emit("loop", st.fire_at, 1.0, t=0.0, sound="campfire", until=META["duration"])
    st.hero = hero = Actor(st, "hero", seed=5)
    hero.surface = "stone"
    z = P.z
    start, goal = V((6.1, -13.2, z)), V((14.4, -12.3, z))
    hero.do(0.0, "place", start, math.degrees(math.atan2(goal.y - start.y, goal.x - start.x)))
    hero.pos = start.copy()                                       # ať kamera ví, kde stojí, už v prvním snímku
    hero.do(0.0, "watch", goal + V((1.0, 0.3, 1.4)))
    hero.do(0.45, "walk_to", goal, speed=(goal - start).length / (ARRIVE - 0.9), then=B)   # klidná chůze, asi 1 m/s
    hero.do(ARRIVE + 0.3, "watch", B + V((0, 0, 2.0)))
    hero.do(CAST, "cast", length=CAST_LEN)
    hero.do(GASP, "gasp", length=1.1)
    st.boss = StoneDummy(st, B, goal)
    st.dust = fx.Particles(st, 700, additive=False, gravity=-2.0, drag=1.2)
    st.sparks = fx.Particles(st, 300, additive=True, gravity=-1.0, drag=0.6)
    st.charge = fx.Particles(st, 300, additive=True, gravity=0.0, drag=3.0)
    st.bolt = fx.Glow(st, (0, 0, -5), "ice", 0.4, 0.0)
    st.burst = fx.Particles(st, 500, additive=True, gravity=-3.0, drag=1.0)


def frame(st: kit.Stage, t: float) -> None:
    arena, hero, boss = st.arena, st.hero, st.boss
    P, B = arena.player, arena.boss_spawn
    z = P.z
    # ---------------- hrdina ----------------
    spot = hero.pos.copy()                                        # kde loutka právě je (chůzi řídí její rozvrh)
    hero.surface = "grass" if on_grass(spot) else "stone"         # po čem jde: podle toho zní kroky i hůl
    if crossed(st, t, CAST + 0.12):                               # rozmach rukávů na začátku gesta
        st.emit("cloth", hero.pos, 1.0, t=CAST + 0.12, actor=hero.tag, heavy=True, length=0.6)
    if crossed(st, t, FIRE_AT):
        st.emit("cast", hero.staff_top(), 1.0, t=FIRE_AT, element="ice", charge=FIRE_AT - CHARGE_AT)
    # ---------------- boss ----------------
    boss.pose(t)
    mouth = B + V((0, 0, 2.77))
    if crossed(st, t, GROWL):
        st.emit("growl", mouth, 0.8, t=GROWL, size="big", creature="stone", profile="guardian")
    if crossed(st, t, ROAR):
        st.emit("roar", mouth, 1.0, t=ROAR, size="big", creature="stone", profile="guardian")
    for i, s in enumerate(STOMPS):
        if crossed(st, t, s - LIFT + 0.19):                           # kamenné klouby zaskřípou v mezeře po řevu a po prvním dupnutí
            st.emit("creature_move", B + V((0, 0, 1.0)), 1.0, t=s - LIFT + 0.19, move="stone", size="big", actor="boss", gain=4.5)
        if crossed(st, t, s):
            foot = boss.foot(i)
            st.emit("stomp", foot, 1.0, t=s, surface="stone", actor="boss")
            st.dust.emit(120, foot + V((0, 0, 0.1)), 2.5, ("ash", "slate", "tan"), 0.06, 1.4, (1, 1, 0.3), (0, 0, 0.6))
    # ---------------- oheň, kouzlo ----------------
    st.fire.update(st, t)
    for p in POPS:
        if crossed(st, t, p):
            st.emit("fire", st.fire_at + V((0, 0, 0.3)), 1.0, t=p, action="pop")
            st.sparks.emit(40, st.fire_at + V((0, 0, 0.35)), 1.6, ("yellow", "amber", "white"), 0.02, 0.9, (1, 1, 1.5), (0, 0, 1.2))
    if CAST + 0.1 < t < FIRE_AT:
        n = int(6 + 20 * ramp(t, CAST, FIRE_AT))
        st.charge.emit(n, hero.staff_top(), 0.9, ("ice", "cyan", "white"), 0.02, 0.35, (1, 1, 1), (0, 0, 0))
    contact = B + (hero.pos - B).normalized() * 0.8 + V((0, 0, 2.12))
    fly = (t - FIRE_AT) / (HIT - FIRE_AT)
    if 0 <= fly <= 1:
        start, end = hero.staff_top(), contact
        st.bolt.at = start.lerp(end, fly) + V((0, 0, 0.6 * math.sin(math.pi * fly)))
        st.bolt.power, st.bolt.size = 0.9, 0.16
        st.charge.emit(4, st.bolt.at, 0.2, ("ice", "white"), 0.015, 0.25, (1, 1, 1), (0, 0, 0))
        if crossed(st, t, FIRE_AT + 0.25):
            st.emit("whoosh", st.bolt.at, 0.9, t=FIRE_AT + 0.25, length=0.6)
    else:
        st.bolt.power = 0.0
    if crossed(st, t, HIT):
        st.emit("impact", contact, 1.0, t=HIT, element="ice")
        st.burst.emit(260, contact, 3.0, ("ice", "cyan", "white"), 0.04, 0.9, (1, 1, 1), (0, 0, 0.5))
    # ---------------- kamera ----------------
    shake = jolts(t, [(HIT, 0.05, 0.3), (ROAR, 0.06, 1.0)] + [(s, 0.12, 0.45) for s in STOMPS])
    st.focus(None)
    st.fade(0.0)
    if t < 4.6:                                                     # A: jízda podél hrdiny po kameni
        at = spot + V((1.6, -6.0, 1.7))
        st.camera(at + V((0.02 * noise(t, 1), 0, 0.02 * noise(t, 2))), spot + V((0.4, 1.5, 0.8)), fov=50)
        st.fade(1.0 - ramp(t, 0.0, 0.8))
    elif t < 8.0:                                                   # B: z jihu, oheň vlevo
        at = V((12.2, -15.4, z + 1.6))
        st.camera(at, spot.lerp(V((11.0, -11.5, z)), 0.35) + V((0, 0, 0.8)), fov=58)
    elif t < 10.0:                                                  # C: protizáběr ze severovýchodu, oheň vpravo
        at = V((16.4, -8.9, z + 2.6))
        st.camera(at, hero.pos.lerp(st.fire_at, 0.3) + V((0, 0, 0.5)), fov=58)
    elif t < 12.6:                                                  # D: kouzlo, kamera z boku za hrdinou
        w = ramp(t, 10.0, 12.6)
        at = hero.pos + V((-1.0 - 0.2 * w, -3.6, 1.5))
        st.camera(at + shake * 0.3, hero.pos.lerp(B, 0.22 + 0.06 * w) + V((0, 0, 1.43)), fov=64)
    elif t < 16.2:                                                  # E: podhled na bosse
        at = B + V((-1.15, -7.65, 0.95))
        st.camera(at + shake, B + V((0, 0, 1.74)), fov=64)
    else:                                                           # F: celek zezadu, zatmívačka
        w = ramp(t, 16.2, 20.0)
        at = hero.pos + V((0.8, -3.6 - 0.8 * w, 1.7 + 0.5 * w))
        st.camera(at, B + V((0, 0, 1.53)), fov=55)
        st.fade(ramp(t, 18.6, 19.9, "in"))
