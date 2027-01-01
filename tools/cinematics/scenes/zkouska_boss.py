"""Zkušební film sochaných bossů (creature_sculpt.py): vlk, hydra a archivář za 35 s. Do hry nejde.

Každý boss projde ve své aréně celý rejstřík: příchod, klid, řev, cesta k hrdinovi, útok na hrdinu, zásah a pád.
Kamera střídá pohled ze tří čtvrtin zepředu i zezadu, nízký úhel a záběr přes hrdinu, aby byl vidět objem dílů,
dotyk se zemí a to, kam úder dopadl. Ostatní bossy zkouší `zkouska_boss_k` (golemové a rytíř)
a `zkouska_boss_l` (Stín, Mág, Undefined Behavior); stavbu i střih si berou odtud.

Proměnná prostředí ZKOUSKA_BOSS přepne scénu na kontrolní režimy bez arén (rovná zem):
  ZKOUSKA_BOSS=dlouhy           vlk, hydra, golem a stín v arénách, pomalejší střih (80 s)
  ZKOUSKA_BOSS=prehled          všech deset bossů vedle herního spritu, klid a řev (každý má 4 s)
  ZKOUSKA_BOSS=<jméno rigu>     jeden boss a celý rejstřík akcí; ZKOUSKA_CAM=34 | back | low | side | front | turn (obhlídka) | pose;
                                ZKOUSKA_AKCE=<akce> zahraje místo řvu jinou vlastní akci rigu (třeba shield)
"""
import math
import os

from film import fx, kit
from film.creature import Creature
from film.timeline import key

META = {"id": "zkouska_boss", "duration": 35.0, "internal": True,
        "locations": ["boss_r2", "boss_r5", "boss_r4"]}
V = kit.Vector
MODE = os.environ.get("ZKOUSKA_BOSS", "")
CAM = os.environ.get("ZKOUSKA_CAM", "34")
if MODE == "dlouhy":
    META.update(duration=80.0, locations=["boss_r2", "boss_r5", "boss_r3", "boss_r6"])
elif MODE:
    META.update(duration=40 if MODE == "prehled" else 24, locations=[])

ALL = ["type_guardian", "two_headed_wolf", "avalanche_golem", "archivist", "hydra", "dangling_shadow",
       "inheritance_knight", "generic_mage", "undefined_behavior", "memory_guardian"]

#: Časy jsou vteřiny od začátku úseku bosse. dist = jak daleko od bosse stojí hrdina (boss si sám dojde na dosah
#: svého útoku), aim = výška bodu na hrdinovi, kam útok míří, enter = o kolik metrů zpoza místa boss přijde pěšky,
#: room = malá místnost (těsnější záběry), walled = nádvoří s hradbou (kamera zůstává uvnitř).
# cams = vlastní záběry bosse: odkud (bod, posun v m), výška cíle (násobek výšky bosse), úhel. Celý souboj se natáčí
# z jedné strany (hrdina vpravo, boss vlevo), aby se strany mezi záběry nepřehazovaly.
TRIO = [
    dict(rig="two_headed_wolf", arena="boss_r2", surface="grass", dust=("moss", "umber"), dist=4.7, aim=1.25,
         arrive=0.0, calm=2.3, roar=2.6, walk=4.8, attack=6.6, hit=8.0, fall=8.6, end=11.7, fall_kw={"side": 1},
         cams={"arrive": ("spawn", (-4.4, -9.6, 2.6), .45, 56), "walk": ("spawn", (-6.4, -4.6, 0.7), .42, 60),
               "hit": ("stop", (-4.8, -5.8, 1.0), .4, 56),
               "after": ("stop", (-6.0, -4.4, 3.0), .2, 54)}),
    dict(rig="hydra", arena="boss_r5", surface="water", dust=("sky", "ice"), dist=4.3, aim=1.45,
         arrive=0.0, calm=2.6, roar=2.7, walk=5.5, attack=6.8, hit=8.8, fall=9.3, end=12.25,
         cams={"arrive": ("spawn", (-3.6, -9.0, 3.2), .42, 58), "walk": ("spawn", (-5.2, -5.0, 0.8), .45, 66),
               "strike": ("mid", (-5.3, -5.3, 2.4), .45, 66),
               "hit": ("stop", (-3.4, -7.0, 1.2), .42, 64), "after": ("stop", (-5.0, -6.0, 3.0), .36, 68)}),
    dict(rig="archivist", arena="boss_r4", surface="stone", walled=True, dust=("cream", "ash"), dist=5.8, aim=1.3,
         arrive=0.0, calm=2.4, roar=2.5, walk=4.75, attack=5.95, hit=7.8, fall=8.3, end=11.05,
         cams={"arrive": ("spawn", (-2.4, -8.6, 2.6), .45, 62), "roar": ("spawn", (-4.8, -8.0, 1.9), .5, 64),
               "walk": ("spawn", (-5.2, -5.4, 0.8), .45, 66),
               "strike": ("mid", (-4.9, -4.9, 2.4), .45, 66), "hit": ("stop", (-4.4, -7.6, 1.2), .42, 66),
               "after": ("stop", (-4.2, -7.4, 2.8), .36, 66)}),
]

CAST = [
    dict(rig="two_headed_wolf", arena="boss_r2", surface="grass", dust=("moss", "umber"), dist=5.8, aim=1.25,
         arrive=0.4, calm=2.9, roar=5.2, walk=7.9, attack=12.2, hit=13.7, fall=14.6, end=18.5, fall_kw={"side": -1}),
    dict(rig="hydra", arena="boss_r5", surface="water", dust=("sky", "ice"), dist=4.6, aim=1.45,
         arrive=0.4, calm=3.1, roar=5.4, walk=8.5, attack=13.2, hit=15.0, fall=15.9, end=20.3),
    dict(rig="avalanche_golem", arena="boss_r3", surface="snow", dust=("ice", "mist"), dist=4.8, aim=1.1,
         arrive=0.4, calm=3.8, roar=6.1, walk=9.7, attack=14.4, hit=16.5, fall=17.4, end=22.2),
    dict(rig="dangling_shadow", arena="boss_r6", surface="stone", dust=("plum", "dusk"), dist=4.2, aim=1.55, room=True,
         arrive=0.4, calm=2.8, roar=5.1, walk=7.7, attack=11.6, hit=13.1, fall=14.0, dissolve=16.4, end=19.0),
]


#: Detaily v obhlídce za jedenáctým pohledem: (kloub, posun cíle, úhel, vzdálenost).
DETAILS = {
    "hydra": (("head0", (0, -.3, .05), -30, 2.7), ("head2", (0, -.45, 0), 38, 2.9), ("head1", (0, -.4, .1), 82, 3.2), ("body", (0, 0, .2), 18, 5.2)),
    "two_headed_wolf": (("head_a", (0, -.2, .05), 42, 2.6), ("hind", (0, 0, -.35), -90, 3.6), ("chest", (0, 0, -.1), 66, 3.4), ("chest", (0, 0, -.2), 0, 3.6)),
    "archivist": (("hood", (0, -.1, 0), 4, 2.6), ("scroll", (0, 0, -.1), 24, 2.9), ("torso", (0, 0, 0), 150, 4.6), ("cloak_2", (0, 0, 0), -30, 3.2)),
    "generic_mage": (("head", (0, -.2, .35), 0, 2.4), ("arm_r_1", (0, -.4, .1), 34, 2.8), ("torso", (0, 0, .3), 158, 5.0), ("robe_2", (0, 0, .1), -24, 3.8)),
    "undefined_behavior": (("head", (0, -.3, .5), 0, 2.5), ("r0_b", (0, 0, -.3), 34, 3.4), ("abd_1", (0, 0, .2), 150, 4.2), ("wing_r", (.7, 0, .1), 0, 3.4)),
    "dangling_shadow": (("hood", (0, -.2, .3), 0, 2.2), ("arm_r_1", (0, -.2, -.15), 34, 2.8), ("torso", (0, 0, -.2), 158, 5.0), ("cloak_2", (0, 0, -.3), -24, 3.6)),
    "type_guardian": (("head_a", (.35, -.3, .45), 12, 2.6), ("core", (0, 0, 0), -28, 3.0), ("fore_l", (0, 0, -.35), -24, 2.7), ("torso", (0, 0, .5), 150, 4.6)),
    "avalanche_golem": (("head", (0, -.6, .25), 10, 3.4), ("sh_l", (0, 0, .1), -40, 3.6), ("fore_l", (0, 0, -.5), -24, 3.2), ("torso", (0, 0, .9), 150, 5.4)),
    "inheritance_knight": (("head", (-.35, -.5, .5), 20, 3.0), ("shield", (-.3, -.4, 0), -20, 3.0), ("fist_r", (0, 0, 0), 40, 2.6), ("torso", (0, 0, .4), 160, 4.6)),
    "memory_guardian": (("head_b", (-.45, -.4, .35), 8, 3.2), ("sh_r", (.1, -.1, .4), 30, 3.4), ("fore_l", (0, 0, -.2), -30, 3.4), ("torso", (0, 0, .7), 150, 5.6)),
}


class Echo:
    """Ohlas událostí bytostí: prach u došlapu a dopadu, při rozplynutí drobky z těla."""

    def __init__(self, st: kit.Stage) -> None:
        self.dust = fx.Particles(st, 600, additive=False, gravity=-1.4, drag=1.6, name="dust")
        self.motes = fx.Particles(st, 500, additive=True, gravity=0.5, drag=1.2, name="motes")
        self.seen, self.colors = 0, ("mist", "ash")

    def update(self, st: kit.Stage) -> None:
        for event in st.events[self.seen:]:
            if event["kind"] not in ("step", "impact") or event["pos"] is None:
                continue
            power = event["strength"]
            at = V(event["pos"])
            if at.z < 0.6:
                self.dust.emit(int(10 + 22 * power), at + V((0, 0, 0.06)), speed=0.7 + 0.7 * power, color=self.colors,
                               size=0.05 + 0.03 * power, life=0.8, spread=(1, 1, 0.25), push=(0, 0, 0.5), jitter=0.12)
        self.seen = len(st.events)

    def dissolve(self, boss: Creature, amount: float, colors) -> None:
        """Tělo se rozpadá na světélka: vylétají z náhodných míst postavy, dokud je vidět."""
        if not 0.0 < amount < 0.85:
            return
        points, _ = boss.points(step=9)
        pick = (int(amount * 997) * 31) % max(1, len(points) - 14)
        for p in points[pick:pick + 14]:
            self.motes.emit(2, V(p), speed=0.25, color=colors, size=0.05, life=1.1, spread=(1, 1, 1), push=(0, 0, 0.5), jitter=0.05)


def look(st: kit.Stage, at, target, fov: float, jolt: V) -> None:
    st.camera(V(at) + jolt, V(target) + jolt * 0.55, fov)


def impact_time(boss: Creature) -> float:
    """Za jak dlouho po začátku útoku úder dopadne."""
    return next(e[0] for e in boss._attack_data()["events"] if e[1] == "impact") * boss.tempo


# ================================================================================================ režimy bez arén
def build_bench(st: kit.Stage) -> None:
    from film.puppet import Actor
    st.ground(size=120.0, cells=40, color=lambda x, y: "slate" if (int(x // 3) + int(y // 3)) % 2 else "dusk")
    st.sun(azimuth=-55.0, height=48.0, color="cream", power=1.0)
    st.sky("ash", "mist")
    st.fog(0.5, 25.0, 90.0, "ash")
    st.echo = Echo(st)
    if MODE == "prehled":
        st.bosses, st.sprites = [], []
        for k, rig in enumerate(ALL):
            spot = V((k * 12.0, 0, 0))
            boss = Creature(st, rig, seed=3 + k)
            boss.at(spot, facing=-90 if boss.front else -14)             # vlk je kreslený z boku: ukáže se ze tří čtvrtin
            boss.do(k * 4.0 + 1.6, "roar")
            sheet = "enemies/" + ("type_guardian" if rig == "memory_guardian" else rig)
            sprite = fx.Sprite(st, sheet, boss.scale).at(spot + V((-4.6, 0.4, 0)))
            st.bosses.append(boss)
            st.sprites.append(sprite)
        return
    st.boss = boss = Creature(st, MODE, seed=4).at((0, 0, 0), facing=-90)
    st.hero = Actor(st, "hero", seed=5)
    if CAM in ("turn", "pose"):
        st.scene.render.resolution_x = round(st.scene.render.resolution_y * 4/3)
        st.rimlight(130, 30, "ice", .8)
    if CAM == "turn":                                               # obhlídka kolem dokola: boss stojí, figurka hráče vedle něj
        return
    st.home = V((0, -(boss.reach + 0.4 + 3.0), 0))
    st.goal = st.home + V((0, 0, 1.45 if MODE == "hydra" else 1.25))
    boss.do(0.5, "arrive")
    boss.do(5.0, os.environ.get("ZKOUSKA_AKCE", "roar"))
    boss.do(8.2, "walk_to", boss.stand_off(st.goal))
    boss.do(14.0, "attack", st.goal)
    boss.do(16.4, "hit", source=st.home)
    boss.do(17.6, "fall")
    if boss.move == "hover":
        boss.do(21.5, "dissolve")


def frame_bench(st: kit.Stage, t: float) -> None:
    st.echo.update(st)
    if MODE == "prehled":
        k = min(len(ALL) - 1, int(t // 4.0))
        boss = st.bosses[k]
        spot = V((k * 12.0, 0, 0))
        for n, sprite in enumerate(st.sprites):
            sprite.play("idle", t)
            st.bosses[n].watch(spot + (V((3.0, -9.0, 1.6)) if st.bosses[n].front else V((9.0, -5.0, 1.4))))
        high = boss.height * 0.5
        look(st, spot + V((2.6, -9.0 - boss.height * 1.3, 1.2 + high * 0.6)), spot + V((-1.9, 0, high)), 44, V((0, 0, 0)))
        return
    boss, jolt = st.boss, st.boss.jolt()
    if CAM == "turn":                                               # snímky po 0,2 s od 2,0 s: osm pohledů po 45°, podhled, nadhled
        k, high = max(0, round((t - 2.0) / .2)), boss.height
        angle = math.radians(k * 45 if k < 8 else -37)
        right = V((math.cos(angle), math.sin(angle), 0))
        out = V((math.sin(angle), -math.cos(angle), 0))
        st.hero.at(-right * (.7 * high), math.degrees(angle) - 90)
        centre = V((0, 0, high*.49)) - right * (.13 * high)
        distance, lift = high * 2.77, high * .25
        if k == 8:
            centre = boss.head(1 if MODE == "hydra" else 0) + V((0, -.26, .12))
            distance, lift = 3.14, .3
        if k == 9:
            distance, lift = high * 1.45, high*2.35
        if k == 10:
            distance, lift = high * 2.85, .2 - high*.49
        if k >= 11:
            name, shift, turn, distance = DETAILS[MODE][k - 11]
            angle = math.radians(turn)
            centre, lift = boss.joint(name) + V(shift), .12 * distance
            out = V((math.sin(angle), -math.cos(angle), 0))
        look(st, centre + out*distance + V((0, 0, lift)), centre, 36, V((0, 0, 0)))
        return
    st.hero.at(st.home).look_at(boss.pos).watch(boss.head())
    boss.watch(st.hero.head_world())
    mid = boss.pos.lerp(st.home, 0.5)
    high = boss.height
    if CAM == "pose":
        impact = 13.8 < t < 16
        centre = boss.pos.lerp(st.home, .28 if impact else .08) + V((0, 0, high * (.26 if t > 19 else .46)))
        angle = math.radians(-72 if impact else -42)
        radius = high * (3.15 if impact else 2.8)
        look(st, centre + V((radius*math.sin(angle), -radius*math.cos(angle), 1.35 if t < 19 else 4)),
             centre, 38, V((0, 0, 0)))
    elif CAM == "low":
        look(st, mid + V((-5.0, -4.5, 0.45)), mid + V((0, 0, high * 0.4)), 56, jolt)
    elif CAM == "side":
        look(st, mid + V((10.0, 0.0, 1.2)), mid + V((0, 0, high * 0.4)), 56, jolt)
    elif CAM == "front":
        look(st, st.home + V((0.6, -6.0, 1.7)), V((boss.pos.x, boss.pos.y, high * 0.45)), 50, jolt)
    elif CAM == "back":
        look(st, boss.pos + V((5.0, 6.5, 2.8)), mid + V((0, 0, high * 0.3)), 56, jolt)
    else:
        look(st, mid + V((6.5, -6.5, 2.8)), mid + V((0, 0, high * 0.38)), 54, jolt)


# ================================================================================================ film v arénách
def build_film(st: kit.Stage, cast: list) -> None:
    from film.puppet import Actor
    from film.world import Location
    st.echo = Echo(st)
    st.hero = Actor(st, "hero", seed=5)
    st.bolt = fx.Glow(st, color="cyan", size=0.5, power=0.0)
    st.spell = fx.Glow(st, color="mint", size=0.6, power=0.0)
    st.cast, st.arenas = [], {}
    start = 0.0
    for k, item in enumerate(cast):
        if item["arena"] not in st.arenas:
            st.arenas[item["arena"]] = Location(st, item["arena"], offset=(600.0 * len(st.arenas), 0, 0), light=False)
        arena = st.arenas[item["arena"]]
        spawn = arena.boss_spawn
        home = V((spawn.x, spawn.y - item["dist"], arena.player.z))
        target = home + V((0, 0, item.get("aim", 1.2)))
        boss = Creature(st, item["rig"], seed=7 + k, surface=item["surface"])
        boss.at(spawn + V((0, item.get("enter", 0.0), 0)), facing=-90)
        stop = boss.stand_off(target)                                   # kde útok bosse vyjde těsně před hrdinu
        skip = item.get("skip", ())                                     # akce, které boss v tomhle filmu neukáže
        if "arrive" not in skip:
            boss.do(start + item["arrive"], "arrive")
        if item.get("enter"):
            boss.do(start + item["arrive"], "walk_to", spawn)
        for name, args, kw in (("roar", (), {}), ("walk", (stop,), {}), ("attack", (target,), {}), ("hit", (), {"source": home}),
                               ("fall", (), item.get("fall_kw", {}))):
            if name not in skip:
                boss.do(start + item[name], "walk_to" if name == "walk" else name, *args, **kw)
        if "dissolve" in item:
            boss.do(start + item["dissolve"], "dissolve", time=2.0)
        st.cast.append({**item, "start": start, "arena": arena, "boss": boss, "stop": stop, "home": home, "target": target,
                        "impact": 1e3 if "attack" in skip else item["attack"] + impact_time(boss)})
        start += item["end"]


def frame_film(st: kit.Stage, t: float) -> None:
    part = next((c for c in st.cast if t < c["start"] + c["end"]), st.cast[-1])
    arena, boss, hero = part["arena"], part["boss"], st.hero
    local = t - part["start"]
    for other in st.cast:
        other["boss"].visible = other is part
    arena.daylight()
    st.echo.colors = part["dust"]
    st.echo.update(st)
    if "dissolve" in part:
        st.echo.dissolve(boss, (local - part["dissolve"]) / 2.0, part["dust"])
    jolt = boss.jolt(0.05)
    home, spawn, stop, target = part["home"], arena.boss_spawn, part["stop"], part["target"]
    at = V((boss.pos.x, boss.pos.y, spawn.z))
    high = boss.height
    # hrdina: stojí proti bossovi, při úderu uskočí vzad a přikrčí se, pak vrátí kouzlem
    since = -boss.until_impact(t) if local >= part["attack"] else -1e3
    flinch = key(since, [(-0.25, 0.0), (0.1, 1.0, "out"), (0.5, 0.8), (1.1, 0.0, "inout")])
    cast = max(0.0, 1.0 - abs(local - (part["hit"] - 0.12)) / 0.45)
    hero.at(home - V((0, 0.45 * flinch, 0))).look_at(at).watch(boss.head() if local > part["arrive"] else spawn + V((0, 0, 2)))
    hero.set(crouch=0.4 * flinch, lean=-14 * flinch + 10 * cast, arm_a=(6 + 95 * cast, 8 + 10 * cast, 5) if cast > 0.02 else None,
             staff_rot=35 * cast, eyes="wide" if flinch > 0.2 else "open")
    boss.watch(hero.head_world() if local > part["calm"] + 1.0 else at + V((1.5, -8, 1.6)))
    fly = (local - (part["hit"] - 0.2)) / 0.2                      # hrdinovo kouzlo letí z hole k bossovi
    st.bolt.power = 2.2 if 0.0 <= fly <= 1.0 else 0.0
    if 0.0 <= fly <= 1.0:
        st.bolt.at = hero.staff_top().lerp(boss.center(), fly)
    st.spell.power = 0.0
    if boss._attack_data().get("effector") == "target":            # kouzlo bosse: z hole na cíl, pak záblesk
        go = (since + 0.14) / 0.14
        if -1.5 <= go <= 1.0:                                      # krystal se rozsvítí, pak z něj kouzlo vyletí (z hotové pózy)
            st.spell.power, st.spell.size = 3.0 * min(1.0, 1.0 + go / 1.5), 0.5
            boss.after(lambda: setattr(st.spell, "at", boss.tool(1).lerp(target, max(0.0, go))), st.spell)
        elif 1.0 < go < 3.2:
            st.spell.at, st.spell.power, st.spell.size = target, 3.5 * (3.2 - go) / 2.2, 0.5 + 0.6 * (go - 1.0)
    # kamera (bossové měří tři až čtyři metry: záběry jsou široké, aby byla vidět celá postava i zem pod ní)
    room = part.get("room", False)                                  # aréna se zdmi: kamera musí zůstat uvnitř
    flat = not boss.front                                           # vlk je kreslený z boku: nejlíp vypadá ze strany
    walk_mid = part["walk"] + 0.5 * (part["attack"] - part["walk"])
    if part["attack"] - part["walk"] < 2.5:                         # krátký střih: cestu ukáže jen jeden záběr
        walk_mid = 0.0
    big = min(1.0, max(0.0, (high - 2.4) / 1.5))                    # 0 = boss do 2,4 m, 1 = čtyřmetrový kolos
    wide = V((1.0 + 0.3 * big, 1.0 + 0.3 * big, 1.0 + 0.15 * big))
    walled = room or part.get("walled", False)                      # nádvoří s hradbou: kamera nesmí za zeď

    def inside(pos: V) -> V:
        """Kamera zůstane uvnitř hradeb (za bossem je brána, kolem dokola zeď)."""
        if not walled:
            return pos
        return V((min(max(pos.x, spawn.x - 6.2), spawn.x + 6.2), min(max(pos.y, spawn.y - 9.4), spawn.y + 1.0), pos.z))

    shot = ("arrive" if local < part["calm"] else "roar" if local < part["walk"] - 0.15 else "walk" if local < part["attack"] - 0.4
            else "strike" if local < part["hit"] - 0.3 else "hit" if local < part["fall"] + 1.3 else "after")
    own = part.get("cams", {}).get(shot)
    if own is not None:
        origin, off, tall, fov = own
        base = {"spawn": spawn, "stop": stop, "mid": stop.lerp(home, 0.5)}[origin]
        push = V((0.0, 0.8 * local / part["calm"], -0.3 * local / part["calm"])) if shot == "arrive" else V((0, 0, 0))
        focus = base if shot == "strike" else at.lerp(home, 0.25 if shot == "walk" else 0.12 if shot in ("roar", "hit", "after") else 0.0)
        if shot == "arrive":
            focus = spawn
        look(st, inside(base + V(off) + push), focus + V((0, 0, high * tall)), fov, jolt)
    elif local < part["calm"]:                                      # příchod: ze tří čtvrtin zepředu, pomalý nájezd
        w = local / part["calm"]
        start = V((5.6, -8.3, 2.5)) if room else (V((8.6, -6.0, 2.6)) if flat else V((5.8, -9.2, 2.7)))
        focus = spawn if boss.style["arrive"] == "land" else at.lerp(spawn, 0.5)     # skok do záběru: kamera čeká na místě dopadu
        look(st, spawn + start + V((-0.8 * w, 0.9 * w, -0.5 * w)), focus + V((0, 0, high * 0.45)), 64 if room else 58, jolt)
    elif local < part["walk"] - 0.15:                               # klid a řev: nízko u země, boss se tyčí
        w = (local - part["calm"]) / (part["walk"] - part["calm"])
        start = V((-4.3, -7.3, 0.5)) if room else (V((-7.6, -4.6, 0.5)) if flat else V((-4.9, -7.8, 0.5)))
        look(st, spawn + start + V((0.5 * w, 0.5 * w, 0)), spawn + V((0, 0, high * 0.5)), 66 if room else 64, jolt)
    elif local < walk_mid:                                          # cesta k hrdinovi: přes rameno bosse, zezadu ze tří čtvrtin
        if walled:                                                  # mezi bossem a bránou je málo místa: zblízka přes rameno
            look(st, spawn + V((3.4, 0.9, 2.6 + 0.4 * big)), at.lerp(home, 0.35) + V((0, 0, high * 0.4)), 66 + 8 * big, jolt)
        else:
            look(st, spawn + (V((6.0, 4.6, 2.5)) if flat else V((4.8, 5.6, 2.9 + 0.5 * big))), at.lerp(home, 0.35) + V((0, 0, high * 0.32)),
                 56 + 14 * big, jolt)
    elif local < part["attack"] - 0.4:                              # druhá půlka cesty: nízko ze strany, vidět jsou došlapy
        side = V((-7.2, -1.6, 0.7)) if flat else (V((-3.2, -6.4, 0.7)) if room else V((-6.0, -5.6, 0.7)))
        look(st, inside(spawn.lerp(stop, 0.6) + side), at + V((0, -0.4, high * 0.4)), 62, jolt)
    elif local < part["hit"] - 0.3:                                 # útok: boss, úder i hrdina v jednom záběru
        if flat:                                                    # vlk je kreslený z boku: útok z boku
            look(st, home + V((-7.4, 1.2, 1.7)), stop.lerp(home, 0.45) + V((0, 0, high * 0.36)), 60, jolt)
        else:                                                       # ostatní ze tří čtvrtin zpoza hrdiny: boss čelem, ne z profilu
            mid = stop.lerp(home, 0.5)
            away = 4.2 + 0.45 * (stop - home).length + 1.2 * big
            look(st, inside(mid + V((-0.71 * away, -0.71 * away, 2.2 + 0.4 * big))), mid + V((0, 0, high * 0.36)), 62, jolt)
    elif local < part["fall"] + 1.3:                                # zásah a začátek pádu: nízko zblízka
        off = V((5.6, -4.3, 0.8)) if room else (V((7.0, -2.6, 0.8)) if flat else V((5.6, -6.2, 0.8)) * wide)
        look(st, inside(stop + off), at + V((0, 0, high * (0.4 if room else 0.36))), (70 if room else 58) + 10 * big, jolt)
    else:                                                           # dopad a klid po pádu: z druhé strany a shora
        off = V((-4.4, -4.6, 2.6)) if room else (V((6.2, -4.4, 3.0)) if flat else V((-5.4, -5.8, 3.0)) * wide)
        look(st, inside(stop + off), at + V((0, -0.3, high * 0.2)), (66 if room else 54) + 8 * big, jolt)


def build(st: kit.Stage) -> None:
    if MODE and MODE != "dlouhy":
        build_bench(st)
    else:
        build_film(st, CAST if MODE else TRIO)


def frame(st: kit.Stage, t: float) -> None:
    if MODE and MODE != "dlouhy":
        frame_bench(st, t)
    else:
        frame_film(st, t)
