"""Zkušební film dílny efektů: všechny hotové efekty, živé prostředí, noc a prolínání bez zrnění. Do hry nejde.
Každý efekt je celý v obraze a má příčinu: kouzla sesílá hrdina (nabití na holi → let střely → dopad), šplouchnutí
udělá kámen, který hrdina zvedl a hodil, prach je od jeho kroků, jiskry letí z ohně.

   0–2,5 s  les z výšky: stíny mraků táhnou přes koruny a louku, stromy se kývou, z tábořiště stoupá kouř, ptáci
 2,5–7 s    louka u lesa: obloha s mraky, ptáci, tráva a stromy ve větru, táborák s kouřem, přichází hrdina
   7–11 s   hrdina dochází k ohni: kroky v obraze, plameny, uhlíky, kouř, listí
  11–15 s   snopy světla skrz koruny (protisvětlo) s prachem
  15–25 s   jezírko: hrdina zvedne kámen a hodí ho do vody (šplouchnutí, kruhy), zatáhne se, déšť, blesk
  25–48,9 s prolog ve dne: hrdina doběhne (prach od kroků) a sešle devět živlů jeden po druhém
48,9–52,9 s prolínání: tři průsvitné kopie vlka s odstupem a mizející hrdina; jiskry z ohně
52,9–66 s   prolog v noci: měsíc a hvězdy, táborák a pochodeň, světlušky, přízemní mlha, blesk, sněžení
"""
import math

import numpy as np

from film import fx, kit, nature, vfx
from film.motion import CAST_PEAK, GESTURES, PICK_GRAB
from film.puppet import Actor
from film.timeline import clamp, ease, key, lerp
from film.world import Location

META = {"id": "zkouska_fx", "duration": 66.0, "internal": True,
        "locations": ["prologue", ("forest", 103, 26, 50)]}
V = kit.Vector

ELEMENTS = ("fire", "ice", "lightning", "wind", "earth", "poison", "shadow", "light", "arcane")
T_MEADOW = 2.5
T_WALK, T_RAYS, T_LAKE, T_PRO, T_BLEND, T_NIGHT, T_FIRE, T_SNOW, T_END = 7.0, 11.0, 15.0, 25.0, 48.9, 52.9, 54.9, 60.9, 66.0
T_PICK, T_THROW = 15.4, 18.25
T_RAIN, T_STORM = 19.9, 22.8
CAST_START, CAST_STEP = 28.7, 2.1
T_NIGHT_BOLT = 57.9
OFFSET = -200.0                                     # prolog stojí stranou lesa


def pro_at(x: float, y: float, z: float = 0.0) -> V:
    """Bod na dvoře prologu (souřadnice mapy)."""
    return V((x + OFFSET, y, z))


HERO_CAST = pro_at(10.4, -11.0)
TARGETS = (pro_at(15.6, -10.4), pro_at(15.1, -12.0))
NIGHT_FIRE = pro_at(13.0, -10.0)
TORCH = pro_at(16.6, -8.2)


def build(st: kit.Stage) -> None:
    # ---- les -------------------------------------------------------------------------------------------
    st.forest = forest = Location(st, "forest", (103, 26), 50)
    p = forest.player

    def ground(x, y, lift=0.0):
        return V((x, y, nature.ground_height(st, x, y, p.z) + lift))

    st.ground = ground
    st.camp = camp = ground(122.8, -26.5)
    nature.mow(forest.grass, camp, 0.9)
    st.lake = vfx.Surface(st, (142.0, -5.5, p.z), 7.0, 0.25)
    st.life = life = nature.alive(st, forest, "day", center=camp, radius=30, surface=st.lake)
    life.birds.center = np.array(camp + V((2.0, 26.0, 0.0)), np.float32)       # hejno krouží nad loukou za ohněm
    life.birds.height, life.birds.radius = 10.5, 18.0
    st.campfire = vfx.Fire(st, camp, 1.0, "campfire", wind=(0.5, 0.2, 0.0), seed=3)
    st.dust = vfx.Dust(st, "tan")
    st.rays_at = ground(117.6, -18.6)
    st.rays = vfx.GodRays(st, st.rays_at, spread=8.0, count=6, seed=4)
    st.splash = vfx.Splash(st, surface=st.lake)
    st.rain = vfx.Rain(st, count=4200, surface=st.lake)
    st.rain.strength = 0.0
    st.storm = vfx.Lightning(st, seed=12, surface=st.lake)
    st.storm_hit = st.lake.at(146.2, -2.2)
    st.storm.strike(None, st.storm_hit, time=T_STORM)
    st.shore = ground(136.9, -4.9)
    st.stone_at = ground(137.35, -5.0, 0.05)
    st.drop_at = st.lake.at(141.6, -5.3)
    st.stone = vfx.Throw(st, size=0.11, seed=2)
    st.stone.lie(st.stone_at)

    # ---- prolog ----------------------------------------------------------------------------------------
    st.pro = pro = Location(st, "prologue", offset=(OFFSET, 0.0, 0.0))
    pro.sway(1.0)
    st.bolts = [vfx.Bolt(st, e, seed=11 + i) for i, e in enumerate(ELEMENTS)]
    st.lens_sparks = vfx.Sparks(st, gravity=-0.8, seed=21)
    st.lens_sparks.soft.drag = 0.15
    st.lens_motes = vfx.Motes(st, NIGHT_FIRE + V((0.5, -1.0, 1.4)), (5.0, 5.0, 2.0), 50, "magic", seed=5)
    st.ghosts = [fx.Relief(st, "enemies/two_headed_wolf", 0.55) for _ in range(3)]
    st.night_fire = vfx.Fire(st, NIGHT_FIRE, 1.0, "campfire", seed=8)
    st.box((0.07, 0.07, 1.55), TORCH, "bark")                              # kůl, na kterém hoří pochodeň
    st.torch = vfx.Fire(st, TORCH + V((0.0, 0.0, 1.55)), 1.5, "torch", seed=9)
    st.fireflies = vfx.Motes(st, pro_at(13.5, -9.0, 1.1), (16, 12, 1.8), 60, "fireflies", lights=2, seed=6)
    st.fog_low = vfx.GroundFog(st, pro_at(14.0, -5.5), (30, 12, 0.7), 46, seed=7)
    st.snow = vfx.Snow(st)
    st.bolt = vfx.Lightning(st, seed=13)
    st.bolt_hit = pro_at(19.3, -4.6)
    st.bolt.strike(None, st.bolt_hit, time=T_NIGHT_BOLT)
    for item in (st.fireflies, st.fog_low, st.snow, st.lens_motes):
        item.strength = 0.0
    st.night_fire.visible = st.torch.visible = False
    for g in st.ghosts:
        g.visible = False
    st.flicker = nature.LampFlicker(st, pro.lamps, 0.6, halo=0.0)

    # ---- hrdina: celý děj -------------------------------------------------------------------------------
    st.hero = hero = Actor(st, "hero", seed=5)
    st.dust.follow(hero, 1.0)
    # louka: dojde k ohni
    hero.do(0.0, "place", ground(116.3, -33.2), 50.0)
    hero.do(T_MEADOW + 0.2, "walk_to", ground(121.5, -27.3), speed=1.05, then=camp)
    hero.do(T_MEADOW + 0.2, "watch", camp + V((0, 0, 0.5)))
    # jezírko: zvedne kámen a hodí ho do vody
    hero.do(T_LAKE, "place", st.shore, 0.0)
    hero.do(T_LAKE, "watch", None)
    hero.do(T_PICK, "pick_up", st.stone_at)
    hero.do(T_THROW - 0.7, "watch", st.drop_at)
    # nápřah a hod jsou jeden pohyb (dva "reach" po sobě by ruku mezi snímky přeskočily)
    hero.do(T_THROW - 0.5, "reach", lambda: hero.shoulder_world("b") + V((-0.5, -0.1, 0.45)).lerp(
        V((0.75, 0.0, 0.25)), ease(clamp((st.time - T_THROW) / 0.2))), hand="b", length=1.4, attack=0.3, release=0.5)
    st.stone.launch(lambda: hero.hand_world("b"), st.drop_at, T_THROW + 0.17, hold=T_THROW + 0.17 - (T_PICK + PICK_GRAB),
                    speed=7.0, height=0.9, on_land=lambda at, t: st.splash.fire(at, 1.3, t))
    hero.do(T_STORM + 0.15, "gasp")
    hero.do(T_STORM + 0.2, "watch", st.storm_hit + V((0, 0, 1.5)))
    # prolog: doběhne a sešle devět živlů
    hero.do(T_PRO, "place", pro_at(16.2, -9.3), 198.0)
    hero.do(T_PRO, "watch", None)
    hero.do(T_PRO + 0.25, "run_to", HERO_CAST, then=TARGETS[0])
    st.hits = []
    for i, bolt in enumerate(st.bolts):
        t0 = CAST_START + i * CAST_STEP
        target = TARGETS[i % 2]
        hero.do(t0 - 0.8, "turn_to", target)
        hero.do(t0 - 0.8, "watch", target + V((0, 0, 0.6)))
        st.hits.append(bolt.cast(hero, target, t0))
    # prolínání a noc
    hero.do(T_BLEND, "place", NIGHT_FIRE + V((-1.4, 0.2, 0.0)), 20.0)
    hero.do(T_BLEND, "watch", None)
    hero.do(T_NIGHT, "place", NIGHT_FIRE + V((-1.35, 0.75, 0.0)), -30.0)
    hero.do(T_NIGHT, "watch", NIGHT_FIRE + V((0, 0, 0.5)))
    hero.do(T_NIGHT_BOLT + 0.12, "gasp")
    hero.do(T_NIGHT_BOLT + 0.2, "watch", st.bolt_hit + V((0, 0, 1.5)))
    hero.do(T_SNOW + 0.3, "watch", NIGHT_FIRE + V((0, 0, 0.5)))
    st.mode = None


def light(st, t: float) -> None:
    """Denní doba podle záběru: každé místo má své slunce a mlhu, u jezírka se zatáhne, noc je jen na prologu."""
    shadows, clouds = st.life.cloud_shadows, st.life.clouds
    if t < T_PRO:
        k = ease(clamp((t - T_RAIN + 0.6) / 1.8)) if t >= T_LAKE else 0.0
        mode = ("forest", round(k, 3))
        if st.mode != mode:
            st.forest.daylight(lerp(1.0, 0.5, k), haze=lerp(1.0, 2.2, k))
            if k > 0:                                                   # zatažená obloha: šedá, bez modré
                ramp = st.scene.world.node_tree.nodes["sky"].color_ramp
                low, high = tuple(ramp.elements[0].color)[:3], tuple(ramp.elements[2].color)[:3]
                grey = kit.col("dusk")[:3]
                st.sky(kit.mix(low, kit.col("ash")[:3], 0.75 * k), kit.mix(high, grey, 0.85 * k))
            st.grade(kit.mix((1.0, 1.0, 1.0), (0.78, 0.86, 0.97), k))
        shadows.coverage, shadows.amount = lerp(0.42, 1.0, k), lerp(0.8, 0.3, k)
        clouds.gloom = k
    elif t < T_NIGHT:
        mode = ("prologue", 0)
        if st.mode != mode:
            st.pro.daylight()
            st.grade((1.0, 1.0, 1.0))
        shadows.coverage, shadows.amount, clouds.gloom = 0.42, 0.5, 0.0
    else:
        mode = ("night", 0)
        if st.mode != mode:
            st.night(moon_azimuth=52.0, moon_height=17.0, strength=0.85)
    st.mode = mode


def frame(st: kit.Stage, t: float) -> None:
    light(st, t)
    life = st.life
    day_forest = t < T_PRO
    # živé prostředí lesa (mraky jedou s kamerou i v prologu ve dne; v noci nic z toho)
    life.clouds.visible = life.cloud_shadows.visible = t < T_NIGHT
    life.birds.visible = t < T_LAKE
    life.leaves.strength = 1.0 if T_MEADOW <= t < T_LAKE else 0.0
    life.motes.strength = 1.0 if day_forest else 0.0
    life.water.visible = day_forest
    st.campfire.visible = day_forest
    st.rays.strength = 1.0 if T_RAYS <= t < T_LAKE else 0.0
    st.rays.visible = T_RAYS <= t < T_LAKE
    st.rain.strength = clamp((t - T_RAIN) / 1.6) if day_forest else 0.0
    st.stone.visible = T_LAKE <= t < T_PRO
    st.hero.surface = "grass" if day_forest else "dirt"
    # prolog: oheň hoří od prolínání, noční věci jen v noci
    night = t >= T_NIGHT
    st.night_fire.visible = t >= T_BLEND
    st.torch.visible = night
    st.flicker.halo = 0.9 if night else 0.0
    st.fog_low.strength = 1.0 if night else 0.0
    st.fireflies.strength = 1.0 if T_NIGHT <= t < T_SNOW - 0.8 else 0.0    # ve sněžení světlušky nelétají
    st.snow.strength = clamp((t - T_SNOW + 0.8) / 3.0) if night else 0.0
    st.lens_motes.strength = 1.0 if T_BLEND <= t < T_NIGHT else 0.0
    for g in st.ghosts:
        g.visible = T_BLEND <= t < T_NIGHT
    if t < T_MEADOW:
        air_shot(st, t)
    elif t < T_WALK:
        meadow_shot(st, t)
    elif t < T_RAYS:
        walk_shot(st, t)
    elif t < T_LAKE:
        rays_shot(st, t)
    elif t < T_PRO:
        lake_shot(st, t)
    elif t < T_BLEND:
        cast_shot(st, t)
    elif t < T_NIGHT:
        blend_shot(st, t)
    else:
        night_shot(st, t)


def air_shot(st, t: float) -> None:
    """Les z výšky: stíny mraků táhnou přes koruny, louku a řeku; z tábořiště stoupá kouř."""
    x = ease(clamp(t / T_MEADOW))
    st.camera(lerp(V((126.0, -52.0, 82.0)), V((126.3, -49.5, 80.5)), x), V((128.0, -18.0, 57.0)), fov=60)


def meadow_shot(st, t: float) -> None:
    """Louka od jihu: nahoře obloha s mraky a ptáky, uprostřed táborák, zleva přichází hrdina."""
    g = st.ground
    cam = lerp(g(122.4, -39.5, 1.5), g(122.2, -38.3, 1.4), ease(clamp((t - T_MEADOW) / (T_WALK - T_MEADOW))))
    st.camera(cam, st.camp + V((1.0, 9.0, 2.9)), fov=60)


def walk_shot(st, t: float) -> None:
    """Hrdina dochází k ohni: nízká kamera, nohy v obraze, prach od kroků; oheň s kouřem vpravo."""
    x = ease(clamp((t - T_WALK) / (T_RAYS - T_WALK)))
    hero = st.hero.pos
    look = hero.lerp(st.camp, 0.4) + V((0, 0, 0.7))
    cam = lerp(st.camp + V((1.5, -7.3, 0.85)), st.camp + V((1.1, -6.7, 0.9)), x)
    st.camera(cam, look, fov=50)


def rays_shot(st, t: float) -> None:
    """Okraj lesa v protisvětle: snopy světla padají skrz koruny na louku."""
    x = ease(clamp((t - T_RAYS) / (T_LAKE - T_RAYS)))
    g = st.ground
    cam = lerp(g(124.6, -19.0, 1.3), g(123.6, -18.7, 1.35), x)
    st.camera(cam, g(117.6, -19.0, 1.35), fov=58)


def lake_shot(st, t: float) -> None:
    """Jezírko: hrdina na břehu zvedne kámen a hodí ho do vody; pak se zatáhne, prší a do protějšího břehu uhodí."""
    g = st.ground
    x = t - T_LAKE
    cam = key(x, [(0, g(138.1, -9.6, 1.25)), (4.5, g(138.4, -9.4, 1.2)), (10, g(138.9, -9.9, 1.35))])
    look = key(x, [(0, st.shore + V((1.2, 0.2, 0.8))), (3.0, st.shore + V((1.6, 0.0, 0.7))),
                   (4.6, st.drop_at + V((-1.0, 0.3, 0.5))), (7.0, st.drop_at + V((0.5, 1.0, 0.7))),
                   (10, st.drop_at + V((1.0, 1.4, 1.3)))])
    st.camera(cam, look, fov=54)


def cast_shot(st, t: float) -> None:
    """Hrdina doběhne a kouzlí: tři postavení kamery, v každém tři živly (celek, přes rameno, nadhled na dopad)."""
    a, b = TARGETS
    mid = a.lerp(b, 0.5)
    k = int(clamp((t - CAST_START - 0.3) / CAST_STEP, 0, len(ELEMENTS) - 1)) // 3     # střih až po doznění dopadu
    if k == 0:
        x = ease(clamp((t - T_PRO) / (CAST_START + 3 * CAST_STEP - T_PRO)))
        cam = lerp(pro_at(18.9, -15.5, 1.7), pro_at(18.4, -15.1, 1.6), x)
        st.camera(cam, pro_at(14.2, -10.7, 0.85), fov=56)
    elif k == 1:
        x = ease(clamp((t - CAST_START - 3 * CAST_STEP) / (3 * CAST_STEP)))
        cam = lerp(HERO_CAST + V((-1.3, 4.6, 2.3)), HERO_CAST + V((-1.0, 4.9, 2.25)), x)
        st.camera(cam, mid + V((-1.7, 0.4, 0.6)), fov=54)
    else:
        x = ease(clamp((t - CAST_START - 6 * CAST_STEP) / (3 * CAST_STEP)))
        cam = lerp(pro_at(19.4, -16.2, 3.0), pro_at(19.0, -16.5, 3.1), x)
        st.camera(cam, mid + V((-0.9, 0.1, 0.5)), fov=58)


def blend_shot(st, t: float) -> None:
    """Prolínání bez zrnění: tři průsvitné kopie vlka za sebou (každá jinak průhledná a v jiné fázi pohybu),
    hrdina mizí; z ohně letí jiskry těsně kolem objektivu."""
    x = t - T_BLEND
    fire = NIGHT_FIRE
    spots = (fire + V((2.3, 1.0, 0.0)), fire + V((4.9, 0.6, 0.0)), fire + V((1.0, 3.6, 0.0)))
    for i, g in enumerate(st.ghosts):
        g.at(spots[i]).look_at(fire + V((-3.5, -4.5, 0)))
        g.play("idle", t * (0.8 + 0.2 * i) + i * 0.9)
        g.alpha = (0.85, 0.55, 0.3)[i] * (0.8 + 0.2 * math.sin(x * 1.6 + i * 2.1))
    st.hero.set(alpha=1.0 - clamp((x - 1.0) / 1.8) * 0.9)
    cam = lerp(fire + V((-3.6, -5.0, 1.5)), fire + V((-3.1, -4.6, 1.4)), ease(clamp(x / 4.0)))
    st.camera(cam, fire + V((0.9, 0.7, 0.85)), fov=50)
    # jiskry z ohně: plynule, z celé šířky plamenů, proud míří kolem objektivu
    n, st.spark_acc = vfx._rate(getattr(st, "spark_acc", 0.0), 55.0, st.dt)
    if n:
        src = fire + V((0.0, 0.0, 0.55))
        d = (cam + V((0.25, 0.0, 0.2)) - src).normalized()
        st.lens_sparks.soft.emit(n, tuple(src), velocity=tuple(d * 5.5 + V((0, 0, 1.2))), speed=1.5, size=0.018,
                                 life=1.5, jitter=0.2, variety=0.6, power=1.3)


def night_shot(st, t: float) -> None:
    st.hero.set(alpha=1.0)
    fire = NIGHT_FIRE
    if t < T_FIRE:
        # noční obloha: měsíc, hvězdy, věž a kouř z ohně
        x = ease(clamp((t - T_NIGHT) / (T_FIRE - T_NIGHT)))
        cam = lerp(fire + V((-5.5, -5.2, 0.9)), fire + V((-5.3, -5.0, 0.95)), x)
        st.camera(cam, fire + V((2.0, 2.6, lerp(4.4, 3.9, x))), fov=52)
    elif t < T_SNOW:
        # táborák, pochodeň na kůlu, mlha vzadu, světlušky; do dvora uhodí blesk
        x = ease(clamp((t - T_FIRE) / (T_SNOW - T_FIRE)))
        cam = lerp(fire + V((-4.6, -5.6, 1.3)), fire + V((-4.0, -5.0, 1.25)), x)
        st.camera(cam, fire + V((1.2, 1.6, 1.15)), fov=52)
    else:
        # sněžení: vločky u ohně a pod lucernami zezlátnou
        x = ease(clamp((t - T_SNOW) / (T_END - T_SNOW)))
        cam = lerp(fire + V((1.9, -5.9, 1.5)), fire + V((1.4, -5.4, 1.4)), x)
        st.camera(cam, fire + V((-0.5, 0.6, 1.1)), fov=50)
