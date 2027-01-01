"""První kouzlo (first_spell): Ada svěří učni grimoár, jeho jiskra zažehne lucerny a on vyrazí na jih.

Místo je skutečný prolog. Film se pouští po kroku „build“ u Oltáře Sebe (20,5; -8,5), kdy hra dá poslední krok „leave“ (Ada předá
grimoár, „Jdi po cestě na jih“). Učeň tedy stojí u oltáře, Ada před věží (npc_ada). Lucerny jsou skutečná světla mapy: L1 u runového
kamene na východě, L2 a L3 na západě. Film končí v herní kameře nad učněm na dlažbě (14,3; -10) čelem k jihu – přesně tam hra hrdinu
postaví (Tutorial.FAREWELL_FILM_END).

Oblouk světla: nízké slunce → poslední paprsek → soumrak, který drží jen lucerny. Oblouk učně: zvědavost → úžas → váhání → radost → odvaha.

   0,0–6,2   OLTÁŘ: z herní kamery dolů k učni ve fialové záři; Ada čeká u věže s jeho knihou, on se otočí a ona kývne.
   6,2–9,3   BĚH: nízko před ním, couvá; za ním zůstává oltář a zhasnutá lucerna.
   9,3–13,4  ADA ČEKÁ: přes jeho rameno; tiskne k hrudi knihu, za ní věž. Učeň dojde a zastaví se.
  13,4–17,8  DVOJZÁBĚR proti západu: „Tady máš svůj grimoár.“ Kniha je na cestě mezi nimi.
  17,8–21,4  DETAIL: od ražby na deskách couvá k oběma tvářím; chvíli ji drží oba, pak ji Ada pustí.
  21,4–26,4  TVÁŘ UČNĚ: kniha se rozevře a runy mu rozsvítí obličej. Úžas, úsměv, pohled na Adu.
  26,4–31,0  ZA LUCERNOU: v popředí zhasnutá L1, Ada na ni ukáže celou dlaní, učeň se otočí.
  31,0–35,0  SOUSTŘEDĚNÍ: podhled zepředu; zavře oči, nad dlaní roste zlaté světlo, vypustí ho.
  35,0–38,0  PRVNÍ LUCERNA: jiskra přiletí, knot chytne a světlo spadne na trávu.
  38,0–43,4  JÍZDA S JISKROU: obloukem nad jejich hlavami před věží; chytne druhá a po ní třetí lucerna.
  43,4–47,6  RADOST: oba tváří k lucernám; učeň vyskočí, Ada se dívá víc na něj než na světla.
  47,6–52,8  ADA: „Stařešina ve vesnici potřebuje pomoc s kouzly.“ Učeň kývne.
  52,8–56,8  CESTA NA JIH: popojdou na kraj dlažby; kamera za jejich zády, Ada ukáže dlaní na most a bránu.
  56,8–63,0  ODCHOD: učeň jde na kameru, za ním Ada mává mezi rozsvícenými lucernami; kamera vystoupá do herního pohledu.
"""
import math

import numpy as np

from film import fx, kit, nature, vfx
from film.props import Book
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.touch import Prop
from film.world import Location

from scenes._prolog import GAME_FOV, game_view

V = kit.Vector
UP = V((0, 0, 1))

META = {
    "id": "first_spell", "duration": 63.0, "order": 30, "internal": True,      # do hry nejde (rozhodnutí zadavatele)
    "title": {"cs": "První kouzlo", "en": "The First Spell"},
    "trigger": "prologue_done",
    "locations": ["prologue"],
    "captions": [
        (1.4, 5.6, "Slunce zapadá a lucerny jsou ještě zhaslé.", "The sun is setting and the lanterns are still dark."),
        (13.9, 18.2, "Ada: Tady máš svůj grimoár. Patří ti.", "Ada: Here is your grimoire. It's yours."),
        (27.0, 30.8, "Ada: Zkus rozsvítit naše lucerny.", "Ada: Try to light our lanterns."),
        (48.0, 52.4, "Ada: Stařešina ve vesnici potřebuje pomoc s kouzly.", "Ada: The village elder needs help with spells."),
        (53.0, 56.6, "Ada: Jdi po cestě na jih.", "Ada: Follow the road south."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.5, "fade_in": 1.5, "fade_out": 2.0}},
}

#: Začátky záběrů.
ALTAR, RUN, WAIT, GIFT, HANDS, WONDER, LAMP, FOCUS, FIRST, FLIGHT, JOY, ELDER, SOUTH, LEAVE = (
    0.0, 6.2, 9.3, 13.4, 17.85, 21.4, 26.4, 31.0, 35.0, 38.0, 43.4, 47.6, 52.8, 56.8)
GIVE = 17.0                           # Ada začne podávat; kniha změní ruku o 1,3 s později
CAST, CAST_LONG = 31.3, 4.6           # soustředění; kouzlo vyletí v polovině
SHOOT = CAST + CAST_LONG * 0.5
LIT = (36.3, 41.0, 42.4)              # kdy chytne která lucerna
END = V((14.3, -10.0, 0.0))           # Tutorial.FAREWELL_FILM_END
ROADSIDE = V((14.45, -8.65, 0.0))     # kraj dlažby, odkud se dívají na jih


def direction(azimuth: float, height: float) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


class Glass:
    """Skla luceren: v modelu mapy jsou žlutá pořád, ve filmu je zhasnutá lucerna tmavá a sklo zežloutne až se zažehnutím."""

    TONES = ((1.0, 0.64, 0.11), (0.64, 0.41, 0.07))

    def __init__(self, st, lamps) -> None:
        self.panes: list = [[] for _ in lamps]
        for obj in st.scene.objects:
            if obj.type != "MESH" or obj.data.color_attributes.get("Color") is None:
                continue
            me, attr = obj.data, obj.data.color_attributes["Color"]
            values = np.empty(len(attr.data) * 4, np.float32)
            attr.data.foreach_get("color", values)
            values = values.reshape(-1, 4)
            hit = np.zeros(len(values), bool)
            for tone in self.TONES:
                hit |= np.all(np.abs(values[:, :3] - np.array(tone)) < 0.025, axis=1)
            if not hit.any():
                continue
            points = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", points)
            points = points.reshape(-1, 3)
            if attr.domain != "POINT":
                loops = np.empty(len(me.loops), np.int32)
                me.loops.foreach_get("vertex_index", loops)
                points = points[loops]
            m = np.array(obj.matrix_world, np.float32)
            points = points @ m[:3, :3].T + m[:3, 3]
            for k, lamp in enumerate(lamps):
                near = np.flatnonzero(hit & (np.linalg.norm(points - np.array(tuple(lamp.at)), axis=1) < 0.55))
                if len(near):
                    self.panes[k].append((attr, near, values[near].copy()))
        self.level = [None] * len(lamps)

    def show(self, k: int, on: float) -> None:
        on = round(on, 2)
        if on == self.level[k]:
            return
        self.level[k] = on
        dark = np.array(kit.col("denim")[:3], np.float32) * 0.45
        for attr, near, lit in self.panes[k]:
            values = np.empty(len(attr.data) * 4, np.float32)
            attr.data.foreach_get("color", values)
            values = values.reshape(-1, 4)
            values[near, :3] = dark + (lit[:, :3] - dark) * on
            attr.data.foreach_set("color", values.ravel())
            attr.id_data.update()


class Lamp:
    """Lucerna z mapy: skutečné světlo místa, k tomu plamínek a záře. on 0..1 řídí scéna časem zažehnutí."""

    def __init__(self, st, item, lamp, seed: int) -> None:
        self.at, self.lamp, self.power, self.seed, self.when = V(item["at"]), lamp, lamp.data.energy, seed, None
        self.halo, self.core = fx.Glow(st, self.at, "amber", 0.0, 0.0), fx.Glow(st, self.at, "cream", 0.0, 0.0)
        lamp.data.color = kit.mix("amber", "orange", 0.35)[:3]

    def update(self, t: float, eye) -> None:
        front = (V(eye) - self.at).normalized()                      # záře leží před sklem, jinak ji rám lucerny rozřeže
        self.halo.at, self.core.at = self.at + front * 0.30, self.at + front * 0.26
        on = ramp(t, self.when, self.when + 0.5, "out")
        swell = 1 + 0.9 * math.exp(-max(0.0, t - self.when) * 2.2) * on
        live = on * (1 + 0.10 * noise(t * 5.0, self.seed) + 0.05 * noise(t * 13.0, self.seed + 1))
        self.lamp.data.energy = self.power * 3.2 * live * swell
        self.halo.size, self.halo.power = 0.62 * (0.8 + 0.2 * live) * swell, 0.24 * live
        self.core.size, self.core.power = 0.17 * swell, 0.8 * live


class Spark:
    """Učňova jiskra: roste nad dlaní, letí po oblouku od lucerny k lucerně a nechává zlatou stopu."""

    def __init__(self, st) -> None:
        self.halo, self.core = fx.Glow(st, (0, 0, 0), "amber", 0.0, 0.0), fx.Glow(st, (0, 0, 0), "white", 0.0, 0.0)
        self.tail = fx.Trails(st, 120, "add", near=0.4, name="jiskra_stopa")
        self.stars = fx.Soft(st, 260, "star", "add", size=[(0, 0.5), (0.2, 1.0), (1, 0.3)], alpha=[(0, 0), (0.1, 1), (0.6, 0.8), (1, 0)],
                             colors=["white", "yellow", "amber"], gravity=-0.35, drag=1.4, turbulence=0.8, seed=4, name="jiskra_hvezdy")
        self.lamp = st.lamp((0, 0, 0), "amber", 0.0, radius=0.12)
        self.lamp.data.use_shadow = False
        self.at, self.trace = V((0, 0, 0)), []

    def update(self, st, at, power: float, flying: bool) -> None:
        self.at = V(at)
        pulse = 1 + 0.10 * math.sin(st.time * 9.0)
        self.halo.at = self.core.at = self.at
        self.halo.size, self.halo.power = 0.42 * power * pulse, 0.55 * power
        self.core.size, self.core.power = 0.12 * power * pulse, 1.5 * power
        self.lamp.location, self.lamp.data.energy = self.at, 34.0 * power * power * pulse
        self.tail.clear()
        self.trace = (self.trace + [tuple(self.at)])[-20:] if flying else []
        n = len(self.trace)
        if n > 2:
            f = np.linspace(0, 1, n)
            for tone, wide, level in (("amber", 0.20, 0.55), ("cream", 0.075, 1.2)):
                c = np.tile(np.array(kit.col(tone), np.float32), (n, 1))
                c[:, 3] = level * f ** 1.5 * power
                self.tail.line(np.array(self.trace, np.float32), wide * (0.1 + 0.9 * f), c)
        if power > 0.2 and st.pulse(1 if flying else 3):
            self.stars.emit(2 if flying else 1, tuple(self.at), speed=0.35, size=0.05 if flying else 0.035, life=0.9, jitter=0.04)


def plant(st) -> None:
    """Les za hranou mapy v několika řadách, stejné herní smrky; na západě nižší, ať je vidět západ, na jihu volná cesta k bráně."""
    n = 0
    for gap, step, size in ((2.4, 2.4, 1.15), (5.2, 2.8, 1.45), (8.6, 3.2, 1.8), (13.0, 3.8, 2.0)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        wide, deep = x1 - x0, y1 - y0
        for k in range(int(2 * (wide + deep) / step)):
            n += 1
            d = (k + 0.7 * rand(n, 3)) * step
            x, y = ((x0 + d, y1) if d < wide else (x1, y1 - (d - wide)) if d < wide + deep
                    else (x1 - (d - wide - deep), y0) if d < 2 * wide + deep else (x0, y0 + (d - 2 * wide - deep)))
            x, y = x + 1.4 * (rand(n, 4) - 0.5), y + 1.4 * (rand(n, 5) - 0.5)
            if y < -21.0 and abs(x - 13.5) < 2.0:
                continue
            west = 0.72 if x < 0 else 1.0
            st.model(f"conifer_{n % 3}", (x, y, 0.0), 360 * rand(n, 6), size * west * (0.85 + 0.35 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 20, 125, 1.5), ("far_hills_1", 75, 140, 1.7), ("far_hills_0", 135, 130, 1.5),
                                     ("far_hills_1", 190, 135, 1.6), ("far_hills_0", 245, 125, 1.5), ("far_hills_1", 310, 140, 1.7)):
        st.model(name, V((13.0, -10.5, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    plant(st)
    st.life = nature.alive(st, place, "dusk", center=(15.0, -9.0, 0.0), clouds=False, birds=False, leaves=False, lamps=False, radius=22.0)
    for soft in (st.life.fireflies.soft, st.life.fireflies.halo):
        soft.near = 1.7                                  # světluška u objektivu by přelétla tvář
    st.A = A = V(place.npc("npc_ada"))
    st.altar = altar = V(place.find("altar")[0])
    st.H0 = altar + V((-1.30, -0.25, 0))                 # u oltáře, jak ho opustila hra
    st.H1 = A + V((0.0, -1.12, 0))                       # čelem k Adě, oba stojí na dlažbě před věží

    # ---- světla mapy: lucerny zatím nesvítí, runový kámen a oltář ano
    st.lamps, st.magic = [], []
    for item, lamp in ((item, min(place.lamps, key=lambda o: (o.location - V(item["at"])).length)) for item in place.lights):
        if item["color"][2] < 0.5:
            st.lamps.append(Lamp(st, item, lamp, len(st.lamps) * 7 + 3))
        else:
            tone = "orchid" if item["color"][0] > 0.6 else "cyan"
            st.magic.append((lamp, lamp.data.energy, fx.Glow(st, item["at"], tone, 0.6, 0.0)))
    st.lamps.sort(key=lambda lamp: (-lamp.at.x if lamp.at.x > 12 else 0, lamp.at.y))     # L1 na východě, pak bližší a vzdálenější na západě
    for lamp, when in zip(st.lamps, LIT):
        lamp.when = when
    st.glass = Glass(st, st.lamps)
    print("CINE skla luceren:", [sum(len(near) for _, near, _ in panes) for panes in st.glass.panes])
    st.spark = Spark(st)
    st.burst = vfx.Sparks(st, colors=["white", "yellow", "amber", "orange"], gravity=-2.4, count=240, ground=0.02, seed=8)

    # ---- učeň
    st.hero = hero = Actor(st, "hero", seed=5).at(st.H0, 10)
    hero.do(0, "expression", mouth="smile", brows=(0.5, 0))
    hero.do(3.9, "turn_to", A)
    hero.do(4.5, "expression", eyes="wide", mouth="smile", brows=(1.4, 0))
    hero.do(5.7, "run_to", [V((16.2, -8.55, 0)), V((14.3, -8.35, 0))], speed=1.8)
    hero.do(9.0, "walk_to", st.H1, speed=0.9, then=90)
    st.ada = ada = Actor(st, "ada", seed=9).at(A, -20)
    hero.do(11.6, "turn_to", ada)
    hero.do(11.8, "expression", mouth="smile", brows=(0.8, 0))
    hero.do(14.2, "listen", ada, length=2.8)
    hero.do(GIVE + 1.3, "expression", eyes="wide", mouth="o", brows=(1.6, -0.3))
    hero.do(HANDS + 2.3, "expression", eyes="open", mouth="smile", brows=(1.2, 0))
    hero.do(WONDER + 0.6, "expression", eyes="wide", mouth="o", brows=(2.0, -0.4))
    hero.do(WONDER + 3.2, "expression", eyes="open", mouth="smile", brows=(1.4, 0))
    hero.do(LAMP + 0.1, "stow")
    hero.do(LAMP + 0.9, "expression", mouth="neutral", brows=(0.6, 0))
    hero.do(28.4, "turn_to", 8)
    hero.do(29.2, "expression", eyes="open", mouth="neutral", brows=(0.8, -1.2))    # to mám dokázat já?
    hero.do(30.2, "nod")
    hero.do(FOCUS, "expression", mouth="neutral", brows=(-0.3, 0.6))
    hero.do(CAST, "cast", V((18.95, -5.5, 1.85)), form="focus", length=CAST_LONG, steps=False)
    hero.do(SHOOT, "expression", eyes="wide", mouth="o", brows=(1.6, 0))
    hero.do(FLIGHT + 0.6, "turn_to", -80)                # za jiskrou se otočí přes jih, zády k Adě nikdy
    hero.do(FLIGHT + 1.7, "turn_to", -172)
    hero.do(LIT[2] + 0.2, "expression", eyes="wide", mouth="open", brows=(1.8, 0))
    hero.do(JOY + 0.5, "cheer", length=1.7)
    hero.do(JOY + 2.0, "expression", eyes="happy", mouth="open", brows=(1.4, 0))
    hero.do(ELDER, "place", st.H1, 92)
    hero.do(ELDER + 0.2, "expression", eyes="open", mouth="smile", brows=(0.6, 0))
    hero.do(ELDER + 0.5, "listen", ada, length=3.4)
    hero.do(ELDER + 4.1, "nod")
    hero.do(SOUTH, "place", V((14.40, -7.95, 0)), -90)     # oba popošli na kraj dlažby
    hero.do(SOUTH + 0.06, "walk_to", ROADSIDE, speed=0.8, then=-95)
    hero.do(SOUTH + 1.4, "expression", eyes="open", mouth="smile", brows=(0.3, 0.3))
    hero.do(LEAVE, "place", V((14.45, -7.95, 0)), -90)
    hero.do(LEAVE + 0.06, "walk_to", END, speed=0.72, then=-90)

    # ---- Ada: knihu drží od začátku, po předání má obě ruce volné
    ada.do(0, "pose", staff=None)
    ada.do(0, "expression", mouth="smile")
    ada.do(0.5, "shift_weight")
    ada.do(2.9, "shift_weight")
    ada.do(4.8, "nod")                                   # pojď sem
    ada.do(8.6, "turn_to", hero)
    ada.do(12.4, "nod")
    ada.do(13.9, "talk", length=3.0, strength=0.5)
    ada.do(GIVE, "give", hero, length=2.8)
    ada.do(HANDS + 1.6, "expression", mouth="smile", brows=(0.8, 0))
    ada.do(27.0, "talk", length=2.2, strength=0.5)
    ada.do(27.6, "point", V((18.95, -5.5, 1.85)), hand="a", length=2.8)
    ada.do(FOCUS + 0.2, "turn_to", V((17.0, -7.2, 0)))
    ada.do(SHOOT + 0.2, "expression", eyes="wide", mouth="smile", brows=(1.4, 0))
    ada.do(FLIGHT + 0.7, "turn_to", -85)
    ada.do(FLIGHT + 1.7, "walk_to", V((12.65, -6.25, 0)), speed=0.8, then=V((9.0, -7.4, 0)))   # za světlem popojde
    ada.do(JOY + 0.9, "turn_to", hero)
    ada.do(JOY + 1.2, "expression", eyes="happy", mouth="smile")
    ada.do(JOY + 1.4, "laugh", length=2.0, strength=0.6)
    ada.do(JOY + 3.3, "nod")
    ada.do(ELDER, "place", A, -90)
    ada.do(ELDER, "expression", eyes="open", mouth="smile", brows=(0.2, -0.5))
    ada.do(ELDER + 0.4, "talk", length=3.9)
    ada.do(SOUTH, "place", V((12.75, -7.45, 0)), -88)
    ada.do(SOUTH + 0.06, "walk_to", V((12.65, -8.0, 0)), speed=0.7, then=-85)
    ada.do(SOUTH + 0.3, "talk", length=2.4, strength=0.4)
    ada.do(SOUTH + 0.9, "point", V((13.5, -20.5, 0.9)), hand="a", length=2.8)
    ada.do(LEAVE, "place", V((12.95, -6.35, 0)), -75)      # skoro na svém místě ze hry
    ada.do(LEAVE, "expression", eyes="open", mouth="smile", brows=(0.6, -0.4))
    ada.do(LEAVE + 1.2, "wave", length=2.6)

    st.tome = tome = Book(st, "grimoire")
    st.gift = gift = Prop(st, tome)
    gift.at(0.0, lambda: gift.take(ada))
    gift.at(WONDER + 0.2, lambda: gift.mode("read", 0.9))
    tome.to("glow", HANDS + 0.3, 0.8, 0.9).to("open", WONDER + 0.25, 1.6, 1.0).to("runes", WONDER + 1.1, 1.0, 0.9)
    tome.to("runes", LAMP - 0.9, 0.5, 0.0).to("open", LAMP - 0.8, 0.7, 0.0).to("glow", LAMP - 0.5, 0.5, 0.0)
    st.page_light = st.lamp((0, 0, 0), "cyan", 0.0, radius=0.12)
    st.page_light.data.use_shadow = False


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)
    for k, lamp in enumerate(st.lamps):
        lamp.update(t, st.eye)
        st.glass.show(k, ramp(t, lamp.when, lamp.when + 0.35, "out"))
    st.fade(1 - ramp(t, 0.0, 0.7, "sine"))


def spark_at(st, t: float) -> kit.Vector:
    """Dráha jiskry: z dlaně k L1, obloukem před věží k L2 a krátkým skokem k L3."""
    one, two, three = (lamp.at for lamp in st.lamps)
    if t < LIT[0]:
        w = ease((t - SHOOT) / (LIT[0] - SHOOT), "sine")
        a = st.launch
        return a.lerp(one, w) + V((0, -0.5 * math.sin(w * math.pi), 0.75 * math.sin(w * math.pi)))
    if t < LIT[1]:
        w = ramp(t, LIT[0] + 0.9, LIT[1], "sine")
        return V(path(w, [(0.0, tuple(one)), (0.3, (17.0, -8.1, 2.85)), (0.62, (13.2, -8.5, 2.9)), (1.0, tuple(two))]))
    w = ramp(t, LIT[1] + 0.25, LIT[2], "sine")
    return two.lerp(three, w) + V((-0.5 * math.sin(w * math.pi), 0, 0.8 * math.sin(w * math.pi)))


def act(st, t: float) -> None:
    hero, ada, spark = st.hero, st.ada, st.spark
    # ---- jiskra a lucerny
    if t < SHOOT:
        st.launch = hero.hand_world("b") + UP * 0.12
        spark.update(st, st.launch, 0.55 * ramp(t, CAST + 0.7, SHOOT - 0.2, "sine"), False)
    else:
        rest = LIT[0] <= t < LIT[0] + 0.9 or LIT[1] <= t < LIT[1] + 0.25
        power = 0.55 + 0.45 * ramp(t, FIRST - 0.3, FIRST + 0.2) if t < LIT[0] else key(t, [(LIT[0], 1.0), (LIT[0] + 0.25, 0.0), (LIT[0] + 0.6, 0.0), (LIT[0] + 1.0, 1.0), (LIT[2] - 0.05, 1.0), (LIT[2] + 0.2, 0.0)])
        spark.update(st, spark_at(st, t), power, not rest and t < LIT[2])
    for lamp in st.lamps:
        if lamp.when <= t < lamp.when + 0.5 / st.fps + 1e-6 or (t - 1 / st.fps < lamp.when <= t):
            st.burst.burst(tuple(lamp.at), 26, speed=1.5, up=0.8, size=0.022, life=0.9)
    for k, (lamp, power, glow) in enumerate(st.magic):
        live = 1 + 0.15 * math.sin(t * 1.9 + k)
        lamp.data.energy, glow.power = power * 1.4 * live, 0.35 * live
    shine = st.tome.runes * st.tome.open
    st.page_light.location = st.gift.where() + UP * 0.16
    st.page_light.data.energy = 2.6 * shine * (1 + 0.08 * math.sin(t * 3))

    # ---- pohledy
    h, a = hero.head_world(), ada.head_world()
    book = st.gift.where()
    aside = V((0, -2.6 * ramp(t, SHOOT + 0.8, FLIGHT + 0.6), 0))         # jiskra letí nad hlavami: oči ji sledují přes jih
    if t < 3.7:
        hero.watch(st.altar + UP * 1.0)
    elif t < 14.0:
        hero.watch(a)
    elif t < LAMP + 0.3:
        hero.watch(a if t < GIVE or HANDS + 2.4 < t < WONDER + 0.3 or t > WONDER + 3.4 else book + UP * (0.30 if t > WONDER else 0.0))
    elif t < SHOOT:
        hero.watch(a if t < 28.2 or 29.9 < t < 30.7 else st.lamps[0].at)
    elif t < LIT[2] + 1.0:
        hero.watch(spark.at + aside)
    elif t < JOY + 2.6:
        hero.watch(st.lamps[1].at)
    elif t < SOUTH + 0.8:
        hero.watch(a)
    else:
        hero.watch(V((13.6, -17.0, 1.0)))
    if t < GIVE:
        ada.watch(h)
    elif t < WONDER:
        ada.watch(book if t < GIVE + 1.6 else h)
    elif t < SHOOT + 0.1:
        ada.watch(st.lamps[0].at if 27.8 < t < 29.0 else h)
    elif t < LIT[1] + 0.3:
        ada.watch(spark.at + aside)
    elif SOUTH + 0.7 < t < SOUTH + 2.4:
        ada.watch(V((13.5, -20.5, 0.9)))
    else:
        ada.watch(h)


#: Světlo záběru: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světla postav.
GOLD = dict(sun=(212, 17, (1.0, 0.72, 0.44), 1.6, 1.05), shade=(0.17, 0.16, 0.25), rim=(212, 24, "peach", 0.35),
            sky=((0.86, 0.47, 0.25), (0.50, 0.36, 0.38), (0.15, 0.22, 0.40)), fog=(0.5, 14.0, 80.0, (0.60, 0.38, 0.28)),
            grade=(1.02, 1.0, 0.97), figure=(1.0, 1.2, 1.0))
LAST = dict(sun=(212, 9, (1.0, 0.56, 0.34), 1.3, 0.75), shade=(0.12, 0.12, 0.21), rim=(212, 18, "peach", 0.4),
            sky=((0.62, 0.28, 0.18), (0.28, 0.19, 0.27), (0.06, 0.09, 0.21)), fog=(0.6, 12.0, 65.0, (0.32, 0.19, 0.20)),
            grade=(1.0, 0.98, 1.0), figure=(0.9, 1.3, 0.9))
DUSK = dict(sun=(212, 14, (0.80, 0.62, 0.72), 1.0, 0.42), shade=(0.085, 0.095, 0.185), rim=(212, 16, "peach", 0.35),
            sky=((0.34, 0.17, 0.19), (0.12, 0.11, 0.21), (0.028, 0.045, 0.125)), fog=(0.65, 11.0, 60.0, (0.13, 0.10, 0.17)),
            grade=(0.99, 0.98, 1.02), figure=(0.9, 1.4, 0.9))
#: Po zažehnutí: soumrak, do kterého od západu hřejí lucerny.
WARM = {**DUSK, "rim": (188, 16, "amber", 0.45), "figure": (1.0, 1.4, 1.5)}
FACES = {**GOLD, "figure": (1.1, 1.2, 1.45)}
LOOK = {ALTAR: GOLD, RUN: GOLD, WAIT: GOLD, GIFT: FACES, HANDS: FACES, WONDER: {**GOLD, "shade": (0.13, 0.125, 0.21)}, LAMP: LAST, FOCUS: LAST,
        FIRST: DUSK, FLIGHT: DUSK, JOY: WARM, ELDER: WARM, SOUTH: WARM, LEAVE: {**WARM, "rim": (188, 24, "amber", 0.22)}}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK[shot]
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(0.006, 0.86)
    st.painted_clouds(0.6)


def view(st, at, look, fov: float) -> None:
    st.eye = V(at)
    st.camera(at, look, fov)


def shoot(st, t: float) -> None:
    hero, ada, A, H1 = st.hero, st.ada, st.A, st.H1
    hand = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6)) * 0.015
    shot = shot_of(t)
    st.focus(None)
    if shot == ALTAR:
        # z herní kamery obloukem dolů za oltář; vpravo v hloubce věž a Ada
        cam, look = game_view(st.H0)
        w = ramp(t, 0.6, 5.2)
        low, aim = V((21.7, -10.9, 1.45)), V((17.6, -7.9, 1.15))
        at = cam.lerp(low, w) + V((1.0, -0.6, 0.0)) * math.sin(w * math.pi)
        view(st, at + hand * w, look.lerp(aim, w) + V((-0.9, 0.9, 0.3)) * math.sin(w * math.pi), GAME_FOV + (50 - GAME_FOV) * w)
    elif shot == RUN:
        w = (t - RUN) / (WAIT - RUN)
        at = hero.pos + V((-3.6 + 0.5 * w, -0.95, 0.60))
        view(st, at + hand, hero.pos + V((0.1, 0.18, 1.12)), 50)
        st.focus((hero.head_world() - at).length, 3.0)
    elif shot == WAIT:
        w = ramp(t, WAIT, GIFT, "sine")
        at = V((16.1, -10.2, 1.85)).lerp(V((15.6, -9.7, 1.75)), w)
        view(st, at + hand, V((13.75, -6.6, 1.24)), 44 - 2 * w)
        st.focus((ada.head_world() - at).length, 3.4)
    elif shot == GIFT:
        w = ramp(t, GIFT, HANDS, "sine")
        at = V((17.6, -7.75, 1.10)).lerp(V((16.9, -7.45, 1.14)), w)
        view(st, at + hand, V((13.5, -6.75, 1.20)), 43)
        st.focus((V((13.5, -7.06, 1.0)) - at).length, 3.6)
    elif shot == HANDS:
        # od ražby na deskách couvá, až jsou vidět obě tváře nad knihou
        w = ramp(t, HANDS + 0.7, WONDER - 0.1, "sine")
        mid = V((13.5, -6.88, 0.97)).lerp(V((13.5, -6.84, 1.20)), w)
        at = V((15.05, -6.78, 1.36)).lerp(V((16.45, -7.00, 1.30)), w)
        view(st, at + hand * 0.5, mid, 42)
        st.focus((mid - at).length, 2.6)
    elif shot == WONDER:
        w = ramp(t, WONDER, LAMP, "sine")
        at = V((15.25, -6.45, 0.74)).lerp(V((15.00, -6.55, 0.80)), w)
        view(st, at + hand * 0.6, V((13.45, -7.16, 1.14)), 44)
        st.focus((hero.head_world() - at).length, 2.2)
    elif shot == LAMP:
        w = ramp(t, LAMP, FOCUS, "sine")
        at = V((21.7, -6.45, 1.62)).lerp(V((21.3, -6.25, 1.58)), w)
        view(st, at + hand, V((15.6, -5.72, 1.62)), 40)
        st.focus(key(t, [(LAMP, 8.0), (27.9, 8.0), (28.5, 2.6, "inout"), (29.2, 2.6), (29.8, 8.0, "inout")]), 3.0)
    elif shot == FOCUS:
        w = ramp(t, FOCUS, FIRST, "sine")
        at = V((15.75, -8.75, 0.72)).lerp(V((15.25, -8.45, 0.78)), w)
        view(st, at + hand, V((13.55, -7.45, 1.22)), 48 - 3 * w)
        st.focus((hero.head_world() - at).length, 2.6)
    elif shot == FIRST:
        w = ramp(t, FIRST, FLIGHT, "sine")
        at = V((20.9, -7.3, 0.85)).lerp(V((20.55, -7.45, 0.95)), w)
        view(st, at + hand, V((18.55, -5.75, 1.75)), 50)
    elif shot == FLIGHT:
        w = ramp(t, FLIGHT, JOY - 0.4, "sine")
        at = V(path(w, [(0.0, (18.5, -13.0, 1.5)), (0.5, (15.2, -13.5, 1.6)), (1.0, (12.0, -13.2, 1.8))]))
        look = V(spline(t, [(FLIGHT, (16.4, -6.4, 2.0)), (39.6, (14.2, -6.4, 2.1)), (41.0, (11.9, -6.4, 2.0)), (JOY, (11.2, -6.4, 1.9))]))
        view(st, at + hand, look, 58)
    elif shot == JOY:
        w = ramp(t, JOY, ELDER, "sine")
        at = V((10.8, -8.9, 0.85)).lerp(V((11.2, -8.75, 1.0)), w)
        view(st, at + hand, V((13.25, -6.80, 1.28)), 51 - 3 * w)
        st.focus((V((13.5, -7.1, 1.2)) - at).length, 3.2)
    elif shot == ELDER:
        w = ramp(t, ELDER, SOUTH, "sine")
        at = V((14.80, -9.20, 1.60)).lerp(V((14.70, -8.90, 1.56)), w)
        view(st, at + hand * 0.7, V((13.45, -6.4, 1.33)), 46 - 2 * w)
        st.focus((ada.head_world() - at).length, 2.4)
    elif shot == SOUTH:
        w = ramp(t, SOUTH, LEAVE, "sine")
        at = V((13.55, -5.25, 2.05)).lerp(V((13.60, -5.55, 2.10)), w)
        view(st, at + hand, V((13.52, -12.5, 0.60)), 60)
    else:
        cam, look = game_view(END)
        w = ramp(t, LEAVE + 2.2, META["duration"] - 0.5)
        low = V((14.9, -12.6, 0.75)) + V((0.0, -0.9, 0.0)) * ramp(t, LEAVE, LEAVE + 2.6, "sine")
        aim = hero.pos.lerp(V((13.7, -8.0, 0)), 0.45) + UP * 1.25
        view(st, low.lerp(cam, w) + hand * (1 - w), aim.lerp(look, w), 52 + (GAME_FOV - 52) * w)
