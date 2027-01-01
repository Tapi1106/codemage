"""Kontrolní zkouška efektů prostředí po druhém kole oprav (krátká, do hry nejde). Každý efekt má příčinu i následek:

    0–4 s     louka u lesa ve dne: obloha s mraky, hejno ptáků, stromy a tráva ve větru, táborák s kouřem (kamera stojí)
    4–7 s     táborák ve dne zblízka: plameny, sloupec kouře, ohořelá země kolem ohniště, světlo ohně nebarví popředí
    7–10,5 s  snopy světla v mezerách mezi korunami
 10,5–14 s    jezírko za slunce: hrdina hodí kámen, šplouchnutí, kapky a slábnoucí kruhy
   14–17 s    bouře: déšť, těžké mraky, blesk do hladiny (15,2 s) – odraz světla, pára, kruh na vodě
   17–20 s    blesk do břehu (17,8 s) – výboje, spálenina s doutnajícími body, dým
   20–25 s    dvůr prologu ve dne: hrdina sešle oheň a stín, dopady a jejich doznění
   25–27 s    noc: měsíc, hvězdy, věž a kouř z ohně
   27–30,5 s  noční dvůr: táborák, pochodeň, mlha při zemi, světlušky, blesk (28,8 s)
 30,5–34 s    sněžení v noci (bez světlušek)
"""
import numpy as np

from film import kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, lerp
from film.world import Location

META = {"id": "zkouska_fx2", "duration": 34.0, "internal": True,
        "locations": ["prologue", ("forest", 103, 26, 50)]}
V = kit.Vector

T_FIRE, T_RAYS, T_LAKE, T_STORM, T_SHORE, T_CAST = 4.0, 7.0, 10.5, 14.0, 17.0, 20.0
T_NIGHT, T_YARD, T_SNOW, T_END = 25.0, 27.0, 30.5, 34.0
T_THROW, T_WATER_BOLT, T_LAND_BOLT, T_NIGHT_BOLT = 11.0, 15.2, 17.8, 28.8
T_CAST_FIRE, T_CAST_SHADOW = 20.4, 22.7
OFFSET = -200.0                                     # prolog stojí stranou lesa


def pro_at(x: float, y: float, z: float = 0.0) -> V:
    """Bod na dvoře prologu (souřadnice mapy)."""
    return V((x + OFFSET, y, z))


NIGHT_FIRE = pro_at(13.0, -10.0)
TORCH = pro_at(16.6, -8.2)
HERO_CAST = pro_at(10.4, -11.0)
FIRE_HIT, SHADOW_HIT = pro_at(15.4, -10.6), pro_at(15.1, -11.8)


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
    st.rays_at = ground(117.6, -18.6)
    st.rays = vfx.GodRays(st, st.rays_at, spread=8.0, count=6, seed=4)
    st.splash = vfx.Splash(st, surface=st.lake)
    st.shore, st.drop_at = ground(137.6, -4.9), st.lake.at(141.2, -4.6)
    st.stone = vfx.Throw(st, size=0.11, seed=2)
    st.rain = vfx.Rain(st, count=4200, surface=st.lake)
    st.rain.strength = 0.0
    st.storm = vfx.Lightning(st, seed=12, surface=st.lake)
    st.water_hit, st.land_hit = st.lake.at(142.4, -3.4), ground(137.0, -4.3)
    nature.mow(forest.grass, st.land_hit, 0.45)
    st.storm.strike(None, st.water_hit, time=T_WATER_BOLT)
    st.storm.strike(None, st.land_hit, time=T_LAND_BOLT)

    # ---- prolog: kouzla ve dne, pak noc ----------------------------------------------------------------
    st.pro = pro = Location(st, "prologue", offset=(OFFSET, 0.0, 0.0))
    pro.sway(1.0)
    st.fire_bolt, st.shadow_bolt = vfx.Bolt(st, "fire", seed=11), vfx.Bolt(st, "shadow", seed=17)
    st.night_fire = vfx.Fire(st, NIGHT_FIRE, 1.0, "campfire", seed=8)
    st.box((0.07, 0.07, 1.55), TORCH, "bark")                              # kůl, na kterém hoří pochodeň
    st.torch = vfx.Fire(st, TORCH + V((0.0, 0.0, 1.55)), 1.5, "torch", seed=9)
    st.fireflies = vfx.Motes(st, pro_at(13.5, -9.0, 1.1), (16, 12, 1.8), 60, "fireflies", lights=2, seed=6)
    st.fog_low = vfx.GroundFog(st, pro_at(14.0, -5.5), (30, 12, 0.7), 46, seed=7)
    st.snow = vfx.Snow(st)
    st.bolt = vfx.Lightning(st, seed=13)
    st.bolt_hit = pro_at(17.6, -5.4)
    st.bolt.strike(None, st.bolt_hit, time=T_NIGHT_BOLT)
    for item in (st.fireflies, st.fog_low, st.snow):
        item.strength = 0.0
    st.night_fire.visible = st.torch.visible = False
    st.flicker = nature.LampFlicker(st, pro.lamps, 0.6, halo=0.0)

    # ---- hrdina: příčina hodů a kouzel, jinak měřítko --------------------------------------------------------
    st.hero = hero = Actor(st, "hero", seed=5)
    hero.do(0.0, "place", ground(121.4, -27.2), 30.0)
    hero.do(0.0, "watch", camp + V((0, 0, 0.9)))
    # jezírko: hodí kámen do vody
    hero.do(T_LAKE, "place", st.shore, 5.0)
    hero.do(T_LAKE, "watch", st.drop_at)
    # nápřah a hod jsou jeden pohyb (dva "reach" po sobě by ruku mezi snímky přeskočily)
    hero.do(T_THROW - 0.5, "reach", lambda: hero.shoulder_world("b") + V((-0.5, -0.1, 0.45)).lerp(
        V((0.75, 0.0, 0.25)), ease(clamp((st.time - T_THROW) / 0.2))), hand="b", length=1.4, attack=0.3, release=0.5)
    st.stone.launch(lambda: hero.hand_world("b"), st.drop_at, T_THROW + 0.17, hold=T_THROW + 0.17 - T_LAKE, speed=7.0,
                    height=0.9, on_land=lambda at, t: st.splash.fire(at, 1.3, t))
    hero.do(T_STORM, "place", ground(134.7, -4.6), 0.0)
    hero.do(T_STORM, "watch", st.water_hit + V((0, 0, 1.5)))
    hero.do(T_LAND_BOLT + 0.1, "gasp")
    hero.do(T_LAND_BOLT + 0.15, "watch", st.land_hit + V((0, 0, 1.0)))
    # dvůr ve dne: oheň a stín
    hero.do(T_CAST, "place", HERO_CAST, 5.0)
    hero.do(T_CAST, "watch", FIRE_HIT + V((0, 0, 0.6)))
    st.fire_bolt.cast(hero, FIRE_HIT, T_CAST_FIRE)
    hero.do(T_CAST_SHADOW - 0.6, "turn_to", SHADOW_HIT)
    hero.do(T_CAST_SHADOW - 0.6, "watch", SHADOW_HIT + V((0, 0, 0.6)))
    st.shadow_bolt.cast(hero, SHADOW_HIT, T_CAST_SHADOW)
    hero.do(T_NIGHT, "place", NIGHT_FIRE + V((-1.35, 0.75, 0.0)), -30.0)
    hero.do(T_NIGHT, "watch", NIGHT_FIRE + V((0, 0, 0.9)))
    hero.do(T_NIGHT_BOLT + 0.12, "gasp")
    hero.do(T_NIGHT_BOLT + 0.2, "watch", st.bolt_hit + V((0, 0, 1.5)))
    hero.do(T_SNOW + 0.2, "watch", NIGHT_FIRE + V((0, 0, 0.9)))
    st.mode = None


def light(st, t: float) -> None:
    """Denní doba podle záběru: slunečný den v lese, zatažená bouře u jezírka, noc na dvoře prologu."""
    shadows, clouds = st.life.cloud_shadows, st.life.clouds
    if t < T_STORM:
        mode = "meadow" if t < T_RAYS else "day"
        if st.mode != mode:
            st.forest.daylight()
            st.grade((1.0, 1.0, 1.0))
            if mode == "meadow":
                st.contrast(0.02, 0.8)                          # otevřená louka bez hlubokých stínů: černá se stáhne víc než v lese
        shadows.coverage, shadows.amount, clouds.gloom = 0.42, 0.8, 0.0
    elif t < T_CAST:
        mode = "storm"
        if st.mode != mode:
            st.forest.daylight(0.5, haze=1.6)
            st.sky((0.27, 0.31, 0.38), (0.13, 0.155, 0.21))
            st.grade((0.74, 0.83, 0.96))
        shadows.coverage, shadows.amount, clouds.gloom = 1.0, 0.3, 1.0
    elif t < T_NIGHT:
        mode = "yard"
        if st.mode != mode:
            st.pro.daylight()
            st.grade((1.0, 1.0, 1.0))
        shadows.coverage, shadows.amount, clouds.gloom = 0.42, 0.5, 0.0
    else:
        mode = "night"
        if st.mode != mode:
            st.night(moon_azimuth=52.0, moon_height=17.0, strength=0.85)
    st.mode = mode


def frame(st: kit.Stage, t: float) -> None:
    light(st, t)
    life = st.life
    day, night = t < T_NIGHT, t >= T_NIGHT
    life.clouds.visible = life.cloud_shadows.visible = day
    life.birds.visible = t < T_RAYS
    life.leaves.strength = 1.0 if t < T_STORM else 0.0
    life.motes.strength = 1.0 if t < T_STORM else 0.0
    life.water.visible = t < T_CAST
    st.stone.visible = T_LAKE <= t < T_STORM
    st.campfire.visible = t < T_STORM
    st.rays.visible = T_RAYS <= t < T_LAKE
    st.rain.strength = 1.0 if T_STORM <= t < T_CAST else 0.0
    st.hero.surface = "grass" if t < T_CAST else "dirt"
    st.night_fire.visible = st.torch.visible = night
    st.flicker.halo = 0.9 if night else 0.0
    st.fog_low.strength = 1.0 if night else 0.0
    st.fireflies.strength = 1.0 if T_NIGHT <= t < T_SNOW else 0.0          # ve sněžení světlušky nelétají
    st.snow.strength = 1.0 if t >= T_SNOW else 0.0
    g, camp, fire = st.ground, st.camp, NIGHT_FIRE
    if t < T_FIRE:
        # louka od jihu, kamera stojí: obloha s mraky a ptáky, stromy ve větru, uprostřed táborák s kouřem
        st.camera(g(122.4, -39.2, 1.5), camp + V((1.0, 9.0, 3.1)), fov=60)
    elif t < T_RAYS:
        # táborák ve dne zblízka: plameny a ohořelá země, pak pohled stoupá po sloupci kouře
        x = ease(clamp((t - T_FIRE) / (T_RAYS - T_FIRE)))
        st.camera(lerp(camp + V((-0.4, -6.3, 1.5)), camp + V((-0.2, -5.9, 1.6)), x), camp + V((0.1, 0.0, lerp(1.0, 1.2, x))), fov=58)
    elif t < T_LAKE:
        # okraj lesa: snopy světla padají mezerami mezi korunami
        x = ease(clamp((t - T_RAYS) / (T_LAKE - T_RAYS)))
        st.camera(lerp(g(124.6, -19.0, 1.3), g(123.6, -18.7, 1.35), x), g(117.6, -19.0, 1.35), fov=58)
    elif t < T_STORM:
        # jezírko za slunce: hrdina na břehu, šplouchnutí v popředí
        x = ease(clamp((t - T_LAKE) / (T_STORM - T_LAKE)))
        st.camera(lerp(st.drop_at + V((3.9, 4.2, 1.6)), st.drop_at + V((3.4, 3.8, 1.45)), x), st.drop_at + V((-1.2, -0.7, 0.6)), fov=56)
    elif t < T_SHORE:
        # bouře nad jezírkem: blesk do hladiny, za vodou břeh se stromy a můstek
        x = ease(clamp((t - T_STORM) / (T_SHORE - T_STORM)))
        st.camera(lerp(V((143.4, 3.4, st.lake.level + 1.7)), V((143.2, 2.9, st.lake.level + 1.6)), x),
                  st.water_hit + V((-0.6, -2.0, 1.15)), fov=64)
    elif t < T_CAST:
        # blesk do břehu: následek zůstane v záběru (spálenina, doutnání, dým)
        x = ease(clamp((t - T_SHORE) / (T_CAST - T_SHORE)))
        st.camera(lerp(st.land_hit + V((3.7, 4.6, 2.05)), st.land_hit + V((3.2, 4.0, 1.95)), x), st.land_hit + V((0.0, 0.0, 0.8)), fov=58)
    elif t < T_NIGHT:
        # hrdina kouzlí: celek od nabití po dopad
        x = ease(clamp((t - T_CAST) / (T_NIGHT - T_CAST)))
        st.camera(lerp(pro_at(17.9, -15.6, 1.8), pro_at(17.4, -15.2, 1.7), x), pro_at(13.6, -10.9, 0.85), fov=54)
    elif t < T_YARD:
        # noční obloha: měsíc, hvězdy, věž a kouř z ohně
        x = ease(clamp((t - T_NIGHT) / (T_YARD - T_NIGHT)))
        st.camera(lerp(fire + V((-5.5, -5.2, 0.9)), fire + V((-5.3, -5.0, 0.95)), x), fire + V((2.0, 2.6, lerp(4.2, 3.7, x))),
                  fov=52)
    elif t < T_SNOW:
        # táborák, pochodeň na kůlu, mlha vzadu, světlušky; do dvora uhodí blesk
        x = ease(clamp((t - T_YARD) / (T_SNOW - T_YARD)))
        st.camera(lerp(fire + V((-4.6, -5.6, 1.3)), fire + V((-4.2, -5.2, 1.25)), x), fire + V((1.2, 1.6, 1.15)), fov=52)
    else:
        # sněžení: husté vločky v celé hloubce, u ohně zezlátnou
        x = ease(clamp((t - T_SNOW) / (T_END - T_SNOW)))
        st.camera(lerp(fire + V((1.9, -5.9, 1.5)), fire + V((1.6, -5.6, 1.45)), x), fire + V((-0.5, 0.6, 0.98)), fov=52)
