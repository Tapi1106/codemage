#!/usr/bin/env python3
"""Strom dovedností a elementy (D-122): zapíše game/data/skills/skill_tree.json.

Hráč začíná se dvěma elementy (Oheň a Led); Arkána je čistá magie bez elementu a je vždy k dispozici.
Další elementy odemkne Svitek elementu (bedna, kořist z nepřátel, boss) nebo uzel ve větvi „Elementální brána“.
Body dovedností: 2 za každou úroveň + Svitky vědění. Uzly mají cenu, požadavky (jiné uzly) a minimální úroveň.
Spuštění: python3 tools/data/skills_content.py
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / "game" / "data" / "skills" / "skill_tree.json"


def t(cs: str, en: str) -> dict:
    return {"cs": cs, "en": en}


# index = pořadí v enumu Element (cpplite/src/api.cpp)
ELEMENTS = [
    {"id": "arcane", "enum": "Arcane", "name": t("Arkána", "Arcane"), "color": "#a95bd1", "always": True,
     "effect": t("Čistá magie bez elementu – prochází štíty. Umí ji každý mág.", "Pure magic without an element – pierces shields. Every mage knows it.")},
    {"id": "fire", "enum": "Fire", "name": t("Oheň", "Fire"), "color": "#f06e3c", "start": True,
     "effect": t("Zapálí cíl – hoří a dál ztrácí životy.", "Sets the target on fire – it keeps losing health.")},
    {"id": "ice", "enum": "Ice", "name": t("Led", "Ice"), "color": "#7ad3f5", "start": True,
     "effect": t("Zpomalí cíl.", "Slows the target.")},
    {"id": "lightning", "enum": "Lightning", "name": t("Blesk", "Lightning"), "color": "#ffd15c",
     "effect": t("Přeskočí na další blízké nepřátele.", "Chains to nearby enemies.")},
    {"id": "earth", "enum": "Earth", "name": t("Země", "Earth"), "color": "#a8603f",
     "effect": t("Odhodí cíl dozadu.", "Knocks the target back.")},
    {"id": "poison", "enum": "Poison", "name": t("Jed", "Poison"), "color": "#7cd34a",
     "effect": t("Otráví cíl – jed se sčítá (až 3 dávky) a pomalu ubírá životy.", "Poisons the target – stacks up to 3 times and drains health.")},
    {"id": "wind", "enum": "Wind", "name": t("Vítr", "Wind"), "color": "#d8f0ea",
     "effect": t("Střela proletí prvním nepřítelem a zasáhne i dalšího.", "The bolt pierces the first enemy and hits the next one.")},
    {"id": "light", "enum": "Light", "name": t("Světlo", "Light"), "color": "#fff3b0",
     "effect": t("Vyléčí tě o část způsobeného poškození; nemrtvé (kostlivce) pálí dvojnásob.", "Heals you for part of the damage dealt; burns undead (skeletons) twice as hard.")},
    {"id": "shadow", "enum": "Shadow", "name": t("Stín", "Shadow"), "color": "#6b3fa0",
     "effect": t("Dorazí oslabené: cílům pod 35 % HP dává o polovinu víc.", "Finishes the weak: +50 % damage to targets below 35 % HP.")},
]

# "use" říká v příručce, kdy se reakce hodí.
# Reakce (mixování elementů): cíl označený elementem A zasažený elementem B. Pořadí v páru nehraje roli.
REACTIONS = [
    {"id": "steam", "sound": "steam", "shape": "cloud", "pair": ["fire", "ice"], "name": t("Pára", "Steam"), "mult": 1.6, "zone": "steam",
     "desc": t("Oheň + led: pára zakryje výhled a navlhčí nepřátele. Vítr oblak posune.", "Fire + ice: steam blocks sight and wets enemies. Wind moves the cloud."),
     "use": t("Když potřebuješ zmizet: přes páru tě monstra v dálce nevidí. Blesk na mokrém cíli přeskakuje dál a méně slábne.", "When you need to vanish: distant monsters can't see you through steam. Lightning on a wet target jumps farther and fades less.")},
    {"id": "plasma", "sound": "zap", "shape": "bolt", "pair": ["fire", "lightning"], "name": t("Plazma", "Plasma"), "mult": 1.3, "explode": 2.2,
     "desc": t("Oheň + blesk: plazmová exploze zasáhne i okolí.", "Fire + lightning: a plasma explosion hits nearby enemies too."),
     "use": t("Na skupinku u sebe. Miř na nepřítele uprostřed.", "Against a tight group. Aim at the enemy in the middle.")},
    {"id": "magma", "sound": "magma", "shape": "pillar", "pair": ["fire", "earth"], "name": t("Magma", "Magma"), "mult": 1.3, "zone": "fire",
     "desc": t("Oheň + země: pod cílem zůstane žhnoucí magma.", "Fire + earth: glowing magma stays under the target."),
     "use": t("Na pomalé a silné nepřátele, kteří zůstanou stát na místě.", "Against slow, tough enemies that stay in one place.")},
    {"id": "toxic_flame", "sound": "toxic", "shape": "bubbles", "pair": ["poison", "fire"], "name": t("Toxický plamen", "Toxic flame"), "mult": 1.2, "detonate": 6,
     "desc": t("Jed + oheň: jed vzplane – každá dávka jedu udělí 6 poškození najednou.", "Poison + fire: the poison ignites – each stack deals 6 at once."),
     "use": t("Začni jedem a zasáhni víckrát, oheň si nech nakonec. Čím víc dávek jedu, tím větší rána.", "Start with poison and hit several times, keep fire for last. More poison stacks mean a bigger hit.")},
    {"id": "firestorm", "sound": "magma", "shape": "vortex", "pair": ["fire", "wind"], "name": t("Ohnivá smršť", "Firestorm"), "mult": 1.3, "spread": 2.8,
     "desc": t("Oheň + vítr: plameny se rozšíří na nepřátele kolem.", "Fire + wind: flames spread to enemies around."),
     "use": t("Na smečku, která na tebe běží. Zapálí i ty, které jsi netrefil.", "Against a pack running at you. It also ignites those you missed.")},
    {"id": "superconduct", "sound": "zap", "shape": "bolt", "pair": ["ice", "lightning"], "name": t("Supravodič", "Superconduct"), "mult": 1.8, "stun": 1.0,
     "desc": t("Led + blesk: poškození ×1,8 a cíl na chvíli ztuhne.", "Ice + lightning: damage ×1.8 and the target freezes for a moment."),
     "use": t("Na jednoho silného nepřítele. Když ztuhne, máš čas na další kouzlo.", "Against one strong enemy. While it is frozen you have time for another spell.")},
    {"id": "glacier", "sound": "frost", "shape": "spikes", "pair": ["ice", "earth"], "name": t("Ledovec", "Glacier"), "mult": 1.2, "stun": 2.0,
     "desc": t("Led + země: cíl zamrzne v ledu na 2 s.", "Ice + earth: the target is frozen solid for 2 s."),
     "use": t("Na nebezpečné útočníky zblízka. Dvě vteřiny neudělají nic.", "Against dangerous melee attackers. They do nothing for two seconds.")},
    {"id": "blizzard", "sound": "frost", "shape": "vortex", "pair": ["ice", "wind"], "name": t("Vánice", "Blizzard"), "mult": 1.2, "slow_area": 3.0,
     "desc": t("Led + vítr: vánice zpomalí všechny kolem.", "Ice + wind: a blizzard slows everyone around."),
     "use": t("Když potřebuješ utéct, nebo si udržet odstup od skupiny.", "When you need to escape or keep a group at a distance.")},
    {"id": "quake", "sound": "thunder", "shape": "ring", "pair": ["lightning", "earth"], "name": t("Otřes", "Quake"), "mult": 1.4, "stun": 1.2, "knock_area": 2.5,
     "desc": t("Blesk + země: otřes omráčí cíl a odhodí okolí.", "Lightning + earth: a quake stuns the target and throws back those around."),
     "use": t("Když tě obklíčí. Okolní nepřátele odhodí a získáš místo.", "When you are surrounded. It throws nearby enemies back and gives you room.")},
    {"id": "storm", "sound": "thunder", "shape": "bolt", "pair": ["lightning", "wind"], "name": t("Bouře", "Storm"), "mult": 1.3, "chain_bonus": 3,
     "desc": t("Blesk + vítr: blesk přeskočí na 3 další cíle.", "Lightning + wind: lightning chains to 3 more targets."),
     "use": t("Na nepřátele rozptýlené do 6 metrů od sebe.", "Against enemies spread up to 6 metres apart.")},
    {"id": "toxic_cloud", "sound": "toxic", "shape": "cloud", "pair": ["poison", "wind"], "name": t("Jedový mrak", "Toxic cloud"), "mult": 1.1, "zone": "poison",
     "desc": t("Jed + vítr: vznikne jedový mrak, který otravuje všechny uvnitř.", "Poison + wind: a toxic cloud poisons everyone inside."),
     "use": t("Do úzkého průchodu nebo na nepřítele, který stojí a střílí.", "In a narrow passage, or on an enemy that stands and shoots.")},
    {"id": "bog", "sound": "toxic", "shape": "bubbles", "pair": ["poison", "earth"], "name": t("Močál", "Bog"), "mult": 1.2, "zone": "bog",
     "desc": t("Jed + země: jedovatý močál zpomaluje a otravuje.", "Poison + earth: a toxic bog slows and poisons."),
     "use": t("Na rychlé nepřátele. Zpomalí je a cíl navlhne, takže se vyplatí přidat blesk.", "Against fast enemies. It slows and wets them, so lightning is a good follow-up.")},
    {"id": "frostbite", "sound": "frost", "shape": "spikes", "pair": ["poison", "ice"], "name": t("Omrzlina", "Frostbite"), "mult": 1.5,
     "desc": t("Jed + led: jed proleze zmrzlou kůží, poškození ×1,5.", "Poison + ice: poison seeps through frozen skin, damage ×1.5."),
     "use": t("Když chceš prostě větší ránu jednomu cíli.", "When you simply want a bigger hit on one target.")},
    {"id": "radiance", "sound": "radiant", "shape": "star", "pair": ["light", "lightning"], "name": t("Záře", "Radiance"), "mult": 1.5, "explode": 2.0,
     "desc": t("Světlo + blesk: oslepující záře zasáhne okolí.", "Light + lightning: a blinding flash hits the area."),
     "use": t("Na skupinku, když potřebuješ zároveň doplnit životy světlem.", "Against a group when you also need light to heal you.")},
    {"id": "eclipse", "sound": "void", "shape": "star", "pair": ["light", "shadow"], "name": t("Zatmění", "Eclipse"), "mult": 2.2,
     "desc": t("Světlo + stín: zatmění – poškození ×2,2.", "Light + shadow: an eclipse – damage ×2.2."),
     "use": t("Nejsilnější reakce ze všech. Nech si ji na bosse a odolná monstra.", "The strongest reaction of all. Save it for bosses and tough monsters.")},
    {"id": "nightfire", "sound": "void", "shape": "pillar", "pair": ["shadow", "fire"], "name": t("Černý oheň", "Black fire"), "mult": 1.5, "zone": "fire",
     "desc": t("Stín + oheň: černý oheň hoří dál pod cílem.", "Shadow + fire: black fire keeps burning under the target."),
     "use": t("Na oslabeného nepřítele: stín ho dorazí a oheň hoří dál.", "Against a weakened enemy: shadow finishes it and the fire keeps burning.")},
]


def node(id_, branch, name, desc, cost=1, requires=(), level=1, **params):
    return {"id": id_, "branch": branch, "name": name, "desc": desc, "cost": cost, "requires": list(requires),
            "level": level, "params": params}


BRANCHES = [
    {"id": "gate", "name": t("Elementální brána", "Elemental gate"), "color": "#c9a0ff",
     "desc": t("Odemyká nové elementy. Svitek elementu z bedny nebo od nepřítele je odemkne zdarma.", "Unlocks new elements. An element scroll from a chest or an enemy unlocks it for free.")},
    {"id": "fire", "name": t("Oheň", "Fire"), "color": "#f06e3c", "desc": t("Hoření, výbuchy a hořící zem.", "Burning, explosions and burning ground.")},
    {"id": "ice", "name": t("Led", "Ice"), "color": "#7ad3f5", "desc": t("Zpomalení a zmrazení.", "Slowing and freezing.")},
    {"id": "lightning", "name": t("Blesk", "Lightning"), "color": "#ffd15c", "desc": t("Řetězy a přetížení.", "Chains and overload.")},
    {"id": "earth", "name": t("Země", "Earth"), "color": "#a8603f", "desc": t("Odhození, otřesy a kamenná kůže.", "Knockback, quakes and stone skin.")},
    {"id": "poison", "name": t("Jed", "Poison"), "color": "#7cd34a", "desc": t("Dávky jedu a jedová oblaka.", "Poison stacks and toxic clouds.")},
    {"id": "wind", "name": t("Vítr", "Wind"), "color": "#d8f0ea", "desc": t("Průraz a rychlost.", "Piercing and speed.")},
    {"id": "light", "name": t("Světlo", "Light"), "color": "#fff3b0", "desc": t("Léčení a očista.", "Healing and purification.")},
    {"id": "shadow", "name": t("Stín", "Shadow"), "color": "#6b3fa0", "desc": t("Dorážení a vysávání životů.", "Executing and draining life.")},
    {"id": "arcane", "name": t("Arkána", "Arcane"), "color": "#a95bd1", "desc": t("Mana, sesílání a kritické zásahy.", "Mana, casting and critical hits.")},
    {"id": "alchemy", "name": t("Alchymie", "Alchemy"), "color": "#e8b23a",
     "desc": t("Mixování elementů: zasáhni cíl jedním elementem a pak druhým – vznikne reakce.", "Mixing elements: hit a target with one element, then another – a reaction happens.")},
]

NODES = [
    # Elementální brána – odemknutí elementů (pořadí = doporučený postup)
    node("unlock_lightning", "gate", t("Blesk", "Lightning"), t("Naučíš se element Blesk (Element::Lightning).", "Learn the Lightning element."), 2, level=3, element="lightning"),
    node("unlock_earth", "gate", t("Země", "Earth"), t("Naučíš se element Země (Element::Earth).", "Learn the Earth element."), 2, level=4, element="earth"),
    node("unlock_poison", "gate", t("Jed", "Poison"), t("Naučíš se element Jed (Element::Poison).", "Learn the Poison element."), 2, level=6, element="poison"),
    node("unlock_wind", "gate", t("Vítr", "Wind"), t("Naučíš se element Vítr (Element::Wind).", "Learn the Wind element."), 2, level=7, element="wind"),
    node("unlock_light", "gate", t("Světlo", "Light"), t("Naučíš se element Světlo (Element::Light).", "Learn the Light element."), 3, level=9, element="light"),
    node("unlock_shadow", "gate", t("Stín", "Shadow"), t("Naučíš se element Stín (Element::Shadow).", "Learn the Shadow element."), 3, level=10, element="shadow"),
    # Oheň
    node("fire_heat", "fire", t("Žár", "Heat"), t("Hoření trvá o 2 s déle.", "Burning lasts 2 s longer."), 1, burn_seconds=2.0),
    node("fire_ground", "fire", t("Hořící zem", "Burning ground"), t("Zásah ohněm zapálí zem pod cílem na 3 s – kdo v ní stojí, hoří.", "A fire hit sets the ground under the target ablaze for 3 s."), 2, ["fire_heat"], level=3, radius=1.3, seconds=3.0),
    node("fire_explosion", "fire", t("Výbuch", "Explosion"), t("Ohnivé střely při zásahu vybuchnou a zraní i okolí (50 %).", "Fire bolts explode on impact and hurt the area (50 %)."), 2, ["fire_heat"], level=4, radius=1.8, share=0.5),
    node("fire_inferno", "fire", t("Peklo", "Inferno"), t("Hořící zem a výbuchy jsou o polovinu větší a hoření silnější.", "Burning ground and explosions are 50 % larger and burning stronger."), 3, ["fire_ground", "fire_explosion"], level=8, scale=1.5, burn_dps=2),
    # Led
    node("ice_chill", "ice", t("Mráz", "Chill"), t("Zpomalení je silnější a delší.", "Slowing is stronger and longer."), 1, slow_factor=0.35, slow_seconds=1.0),
    node("ice_freeze", "ice", t("Zmrazení", "Freeze"), t("Třetí zásah ledem do 4 s cíl zmrazí na 1,5 s.", "The third ice hit within 4 s freezes the target for 1.5 s."), 2, ["ice_chill"], level=3, hits=3, seconds=1.5),
    node("ice_shatter", "ice", t("Roztříštění", "Shatter"), t("Zmrzlý cíl dostane dvojnásobné poškození.", "A frozen target takes double damage."), 2, ["ice_freeze"], level=6, mult=2.0),
    node("ice_nova", "ice", t("Ledová nova", "Frost nova"), t("Zmrazení rozšíří mráz na nepřátele kolem (zpomalí je).", "A freeze spreads frost to nearby enemies (slows them)."), 3, ["ice_shatter"], level=9, radius=3.0),
    # Blesk
    node("lightning_arc", "lightning", t("Oblouk", "Arc"), t("Blesk přeskočí na +1 cíl.", "Lightning chains to +1 target."), 1, ["unlock_lightning"], chain=1),
    node("lightning_conduct", "lightning", t("Vodivost", "Conduction"), t("Přeskoky slábnou méně (85 % místo 70 %).", "Chains lose less power (85 % instead of 70 %)."), 2, ["lightning_arc"], level=5, falloff=0.85),
    node("lightning_overload", "lightning", t("Přetížení", "Overload"), t("Každý 4. zásah bleskem omráčí cíl na 1 s.", "Every 4th lightning hit stuns for 1 s."), 2, ["lightning_arc"], level=6, every=4, seconds=1.0),
    node("lightning_storm", "lightning", t("Bouřlivák", "Stormcaller"), t("Blesk přeskakuje dvakrát dál.", "Lightning chains twice as far."), 3, ["lightning_conduct", "lightning_overload"], level=9, range_mult=2.0),
    # Země
    node("earth_weight", "earth", t("Tíha", "Weight"), t("Odhození je o polovinu silnější.", "Knockback is 50 % stronger."), 1, ["unlock_earth"], knockback=1.5),
    node("earth_quake", "earth", t("Otřes", "Tremor"), t("Zásah zemí omráčí cíl na 0,6 s.", "An earth hit stuns for 0.6 s."), 2, ["earth_weight"], level=5, seconds=0.6),
    node("earth_skin", "earth", t("Kamenná kůže", "Stone skin"), t("Dostáváš o 10 % menší poškození.", "You take 10 % less damage."), 2, ["unlock_earth"], level=5, reduce=0.10),
    node("earth_fissure", "earth", t("Rozsedlina", "Fissure"), t("Zásah zemí zraní i nepřátele v okruhu 1,5 m (40 %).", "An earth hit also hurts enemies within 1.5 m (40 %)."), 3, ["earth_quake"], level=8, radius=1.5, share=0.4),
    # Jed
    node("poison_potent", "poison", t("Silný jed", "Potent poison"), t("Až 5 dávek jedu místo 3.", "Up to 5 poison stacks instead of 3."), 1, ["unlock_poison"], stacks=5),
    node("poison_cloud", "poison", t("Jedový oblak", "Poison cloud"), t("Otrávený nepřítel při smrti vypustí jedový oblak (3 s).", "A poisoned enemy releases a poison cloud on death (3 s)."), 2, ["poison_potent"], level=7, radius=1.6, seconds=3.0),
    node("poison_wither", "poison", t("Zchátrání", "Wither"), t("Otrávení nepřátelé dostávají o 15 % víc poškození.", "Poisoned enemies take 15 % more damage."), 2, ["poison_potent"], level=8, mult=1.15),
    # Vítr
    node("wind_gust", "wind", t("Poryv", "Gust"), t("Větrné střely proletí o 1 nepřítele víc.", "Wind bolts pierce 1 more enemy."), 1, ["unlock_wind"], pierce=1),
    node("wind_haste", "wind", t("Zadní vítr", "Tailwind"), t("Pohybuješ se o 10 % rychleji.", "You move 10 % faster."), 2, ["unlock_wind"], level=7, speed=0.10),
    node("wind_tornado", "wind", t("Tornádo", "Tornado"), t("Větrné střely letí rychleji a dál.", "Wind bolts fly faster and further."), 2, ["wind_gust"], level=9, speed_mult=1.4),
    # Světlo
    node("light_bless", "light", t("Požehnání", "Blessing"), t("Světlo léčí víc (20 % poškození).", "Light heals more (20 % of damage)."), 1, ["unlock_light"], heal=0.20),
    node("light_purge", "light", t("Očista", "Purge"), t("Světlo pálí nemrtvé a golemy třikrát víc.", "Light burns undead and golems three times as hard."), 2, ["unlock_light"], level=10, mult=3.0),
    node("light_halo", "light", t("Svatozář", "Halo"), t("Když máš plné HP, léčení ze Světla se změní ve štít.", "At full HP, healing from Light becomes a shield."), 2, ["light_bless"], level=11),
    # Stín
    node("shadow_reap", "shadow", t("Žnec", "Reaper"), t("Dorážení od 50 % HP místo 35 %.", "Execute from 50 % HP instead of 35 %."), 1, ["unlock_shadow"], threshold=0.5),
    node("shadow_leech", "shadow", t("Pijavice", "Leech"), t("Stín ti vrátí 10 % poškození jako manu.", "Shadow returns 10 % of damage as mana."), 2, ["unlock_shadow"], level=11, mana=0.10),
    node("shadow_dread", "shadow", t("Hrůza", "Dread"), t("Zabití stínem vyděsí nepřátele kolem – na 2 s utečou.", "A shadow kill terrifies enemies around – they flee for 2 s."), 2, ["shadow_reap"], level=12, radius=4.0, seconds=2.0),
    # Arkána (obecné)
    node("arcane_focus", "arcane", t("Soustředění", "Focus"), t("Kouzla stojí o 10 % méně many.", "Spells cost 10 % less mana."), 1, mana=0.10),
    node("arcane_flow", "arcane", t("Proud many", "Mana flow"), t("Mana se obnovuje o 20 % rychleji.", "Mana regenerates 20 % faster."), 1, regen=0.20),
    node("arcane_haste", "arcane", t("Rychlé sesílání", "Quick casting"), t("Kratší přebíjení kouzel (−15 %).", "Shorter spell cooldowns (−15 %)."), 2, ["arcane_focus"], level=4, cooldown=0.15),
    node("arcane_crit", "arcane", t("Kritický zásah", "Critical hit"), t("Každý zásah má 10% šanci na dvojnásobné poškození.", "Every hit has a 10 % chance to deal double damage."), 2, ["arcane_focus"], level=5, chance=0.10, mult=2.0),
    node("arcane_epic", "arcane", t("Velkolepá kouzla", "Grand spells"), t("Střely jsou větší a jasnější (+10 % poškození).", "Bolts are bigger and brighter (+10 % damage)."), 3, ["arcane_haste", "arcane_crit"], level=10, mult=1.10),
    # Alchymie – mixování
    node("alchemy_mix", "alchemy", t("Zesílené mixování", "Stronger mixing"), t("Reakce (zásah jedním elementem a do 4 s jiným, třeba oheň + led = Pára) fungují od začátku – tenhle uzel je zesílí o 20 %.", "Reactions (hit with one element and within 4 s with another, e.g. fire + ice = Steam) work from the start – this node makes them 20 % stronger."), 2, level=3, mult=1.2),
    node("alchemy_master", "alchemy", t("Mistr reakcí", "Reaction master"), t("Reakce jsou o 25 % silnější.", "Reactions are 25 % stronger."), 2, ["alchemy_mix"], level=6, mult=1.25),
    node("alchemy_chain", "alchemy", t("Řetězová reakce", "Chain reaction"), t("Po reakci zůstane na cíli značka nového elementu – můžeš reagovat znovu.", "After a reaction the new element's mark stays – you can react again."), 2, ["alchemy_mix"], level=7),
    node("alchemy_grand", "alchemy", t("Velká syntéza", "Grand synthesis"), t("Reakce zasáhnou i nepřátele v okruhu 2 m (50 %).", "Reactions also hit enemies within 2 m (50 %)."), 3, ["alchemy_master", "alchemy_chain"], level=10, radius=2.0, share=0.5),
]


## D-169: jak uzel použít v kódu – zobrazí se ve Stromu dovedností u každého uzlu.
SHOOT = "me.shoot(Element::%s, me.facing(), 5);"
USAGE = {
    "unlock_lightning": (t("Po naučení piš do kouzla Element::Lightning. Blesk přeskočí z cíle na dalšího blízkého nepřítele (každý přeskok slabší). Hodí se na skupiny.",
                           "Once learned, write Element::Lightning in a spell. Lightning jumps from the target to another nearby enemy (weaker each jump). Great against groups."), SHOOT % "Lightning"),
    "unlock_earth": (t("Element::Earth odhodí zasaženého nepřítele dozadu. Použij ho, když se k tobě něco moc blíží.",
                       "Element::Earth knocks the target back. Use it when something gets too close."), SHOOT % "Earth"),
    "unlock_poison": (t("Element::Poison přidá dávku jedu, která ubírá životy i potom. Dávky se sčítají (až 3), takže stačí střílet opakovaně, třeba v cyklu.",
                        "Element::Poison adds a poison stack that keeps hurting. Stacks add up (up to 3), so fire repeatedly, e.g. in a loop."),
                      "for (int i = 0; i < 3; i++) {\n    me.shoot(Element::Poison, me.facing(), 3);\n}"),
    "unlock_wind": (t("Element::Wind proletí prvním nepřítelem a zasáhne i toho za ním. Míř do řady nepřátel.",
                      "Element::Wind pierces the first enemy and hits the one behind. Aim at a line of enemies."), SHOOT % "Wind"),
    "unlock_light": (t("Element::Light tě část poškození vyléčí a kostlivce a golemy pálí dvojnásob. Ověř si cíl a podle toho zvol element.",
                       "Element::Light heals you for part of the damage and burns skeletons and golems double. Check the target and choose."),
                     "if (me.hp() < me.maxHp() / 2) {\n    me.shoot(Element::Light, me.facing(), 5);\n} else {\n    me.shoot(Element::Fire, me.facing(), 5);\n}"),
    "unlock_shadow": (t("Element::Shadow dorazí oslabeného nepřítele (pod třetinou životů) silněji. Nejlepší jako druhá rána podle životů nepřítele.",
                        "Element::Shadow finishes weakened enemies (below a third of health) harder. Best as a second strike based on the enemy's health."),
                      "Enemy* e = world.nearestEnemy();\nif (e != nullptr && e->hp() * 3 < e->maxHp()) {\n    me.shoot(Element::Shadow, me.facing(), 6);\n}"),
    "fire_heat": (t("Funguje samo: každý zásah Ohněm hoří o 2 s déle. Stačí střílet Element::Fire.", "Works on its own: every Fire hit burns 2 s longer."), SHOOT % "Fire"),
    "fire_ground": (t("Funguje samo: zásah Ohněm zapálí zem pod cílem na 3 s. Nepřátelé, kteří v ní stojí nebo jí jdou, hoří. Střílej Ohněm na místa, kudy chodí.",
                      "Works on its own: a Fire hit ignites the ground for 3 s. Enemies standing or walking there burn."), SHOOT % "Fire"),
    "fire_explosion": (t("Funguje samo: ohnivá střela při zásahu vybuchne a zraní i nepřátele v okruhu 1,8 m (polovinou síly). Míř doprostřed skupiny.",
                         "Works on its own: a fire bolt explodes on impact and hurts enemies within 1.8 m (half power). Aim into a group."), SHOOT % "Fire"),
    "fire_inferno": (t("Zvětší hořící zem i výbuchy o polovinu a hoření je silnější. Kód se nemění, jen střílej Ohněm.", "Makes burning ground and explosions 50 % larger. No code change."), SHOOT % "Fire"),
    "ice_chill": (t("Funguje samo: zásah Ledem nepřítele zpomalí silněji a na déle. Zpomalený nepřítel tě hůř dožene.", "Works on its own: Ice slows harder and longer."), SHOOT % "Ice"),
    "ice_freeze": (t("Třetí zásah Ledem do 4 s nepřítele zmrazí na 1,5 s. Proto střílej Ledem třikrát rychle za sebou, třeba v cyklu.",
                     "The third Ice hit within 4 s freezes the target for 1.5 s. Fire Ice three times quickly, e.g. in a loop."),
                   "for (int i = 0; i < 3; i++) {\n    me.shoot(Element::Ice, me.facing(), 3);\n}"),
    "ice_shatter": (t("Zmrzlý nepřítel dostane dvojnásobné poškození. Nejdřív ho zmraz Ledem, pak udeř silnou ranou.",
                      "A frozen target takes double damage. Freeze it first, then hit hard."),
                    "for (int i = 0; i < 3; i++) {\n    me.shoot(Element::Ice, me.facing(), 3);\n}\nme.shoot(Element::Fire, me.facing(), 10);"),
    "ice_nova": (t("Když nepřítele zmrazíš, mráz zpomalí i nepřátele kolem (3 m). Kód stejný jako u Zmrazení.", "Freezing an enemy also slows enemies within 3 m."),
                 "for (int i = 0; i < 3; i++) {\n    me.shoot(Element::Ice, me.facing(), 3);\n}"),
    "lightning_arc": (t("Blesk přeskočí na jednoho nepřítele navíc. Stačí střílet Element::Lightning.", "Lightning chains to one more enemy."), SHOOT % "Lightning"),
    "lightning_conduct": (t("Přeskoky Blesku slábnou méně: druhý cíl dostane 85 % místo 70 %.", "Chains lose less: the next target gets 85 % instead of 70 %."), SHOOT % "Lightning"),
    "lightning_overload": (t("Každý 4. zásah Bleskem omráčí cíl na 1 s. Počítají se všechny zásahy, i z přeskoků, takže na skupině se omráčení střídá rychle.",
                             "Every 4th Lightning hit stuns for 1 s. Chain hits count too."),
                           "for (int i = 0; i < 4; i++) {\n    me.shoot(Element::Lightning, me.facing(), 3);\n}"),
    "lightning_storm": (t("Blesk přeskakuje dvakrát dál, takže zasáhne i rozptýlenou skupinu.", "Lightning chains twice as far."), SHOOT % "Lightning"),
    "earth_weight": (t("Odhození Zemí je o polovinu silnější. Odhoď nepřítele, který je moc blízko.", "Earth knockback is 50 % stronger."),
                     "Enemy* e = world.nearestEnemy();\nif (e != nullptr && world.distance(me.pos(), e->pos()) < 3) {\n    me.shoot(Element::Earth, me.facing(), 5);\n}"),
    "earth_quake": (t("Každý zásah Zemí cíl na 0,6 s omráčí. Hodí se před nabitým útokem bosse.", "Every Earth hit stuns for 0.6 s."), SHOOT % "Earth"),
    "earth_skin": (t("Pasivní: dostáváš o 10 % menší poškození. V kódu nic nepíšeš.", "Passive: you take 10 % less damage. No code needed."), ""),
    "earth_fissure": (t("Zásah Zemí zraní i nepřátele v okruhu 1,5 m (40 % síly).", "An Earth hit also hurts enemies within 1.5 m (40 %)."), SHOOT % "Earth"),
    "poison_potent": (t("Jed se sčítá až do 5 dávek místo 3. Opakuj střely Jedem v cyklu.", "Poison stacks up to 5 instead of 3."),
                      "for (int i = 0; i < 5; i++) {\n    me.shoot(Element::Poison, me.facing(), 2);\n}"),
    "poison_cloud": (t("Otrávený nepřítel po smrti vypustí jedový oblak na 3 s, který otráví okolí. Otrav víc nepřátel a dorážej je.", "A poisoned enemy releases a poison cloud on death."), SHOOT % "Poison"),
    "poison_wither": (t("Otrávení nepřátelé dostávají o 15 % víc poškození od všeho. Nejdřív Jed, pak jiný element.", "Poisoned enemies take 15 % more damage. Poison first, then another element."),
                      "me.shoot(Element::Poison, me.facing(), 3);\nme.shoot(Element::Fire, me.facing(), 8);"),
    "wind_gust": (t("Větrná střela proletí o jednoho nepřítele víc.", "Wind bolts pierce one more enemy."), SHOOT % "Wind"),
    "wind_haste": (t("Pasivní: pohybuješ se o 10 % rychleji.", "Passive: you move 10 % faster."), ""),
    "wind_tornado": (t("Větrné střely letí rychleji a dál (×1,4).", "Wind bolts fly faster and farther (×1.4)."), SHOOT % "Wind"),
    "light_bless": (t("Světlo tě vyléčí víc: 20 % způsobeného poškození.", "Light heals you more: 20 % of the damage dealt."), SHOOT % "Light"),
    "light_purge": (t("Světlo pálí nemrtvé (kostlivce) a golemy třikrát víc.", "Light burns undead and golems three times as much."), SHOOT % "Light"),
    "light_halo": (t("Když máš plné životy, léčení ze Světla se změní ve štít.", "At full health, Light's healing becomes a shield."), SHOOT % "Light"),
    "shadow_reap": (t("Stín dorazí silněji už nepřátele pod polovinou životů (místo 35 %).", "Shadow finishes enemies below half health (instead of 35 %)."),
                    "Enemy* e = world.nearestEnemy();\nif (e != nullptr && e->hp() * 2 < e->maxHp()) {\n    me.shoot(Element::Shadow, me.facing(), 6);\n}"),
    "shadow_leech": (t("Stín ti vrátí 10 % způsobeného poškození jako manu. Jediný způsob, jak získat manu útokem.", "Shadow returns 10 % of damage as mana."), SHOOT % "Shadow"),
    "shadow_dread": (t("Když nepřítel padne Stínem, nepřátelé v okruhu 4 m na 2 s utečou.", "A Shadow kill makes enemies within 4 m flee for 2 s."), SHOOT % "Shadow"),
    "arcane_focus": (t("Pasivní: všechna kouzla stojí o 10 % méně many. Grimoár ukazuje cenu už se slevou.", "Passive: spells cost 10 % less mana."), ""),
    "arcane_flow": (t("Pasivní: mana se obnovuje o 20 % rychleji.", "Passive: mana regenerates 20 % faster."), ""),
    "arcane_haste": (t("Pasivní: kouzla se dobíjejí o 15 % rychleji.", "Passive: spells recharge 15 % faster."), ""),
    "arcane_crit": (t("Každý zásah má 10% šanci na dvojnásobné poškození. Platí pro všechny elementy.", "Every hit has a 10 % chance to deal double."), SHOOT % "Arcane"),
    "arcane_epic": (t("Všechny střely jsou větší a dávají o 10 % víc.", "All bolts are bigger and deal 10 % more."), SHOOT % "Arcane"),
    "alchemy_mix": (t("Reakce fungují i bez tohoto uzlu, uzel je zesílí o 20 %. Reakci spustíš dvěma různými elementy do 4 s, nejsnáz dvěma střelami v jednom kouzle.",
                      "Reactions work without this node; it makes them 20 % stronger. Two different elements within 4 s, easiest as two shots in one spell."),
                    "me.shoot(Element::Ice, me.facing(), 5);\nme.shoot(Element::Fire, me.facing(), 5);"),
    "alchemy_master": (t("Reakce jsou o dalších 25 % silnější. Kód stejný jako u mixování.", "Reactions are a further 25 % stronger."),
                       "me.shoot(Element::Ice, me.facing(), 5);\nme.shoot(Element::Fire, me.facing(), 5);"),
    "alchemy_chain": (t("Po reakci zůstane na cíli značka nového elementu, takže třetí element spustí další reakci.", "After a reaction the new element's mark stays, so a third element reacts again."),
                      "me.shoot(Element::Ice, me.facing(), 4);\nme.shoot(Element::Fire, me.facing(), 4);\nme.shoot(Element::Lightning, me.facing(), 4);"),
    "alchemy_grand": (t("Reakce zasáhne i nepřátele v okruhu 2 m (polovinou síly).", "Reactions also hit enemies within 2 m (half power)."),
                      "me.shoot(Element::Ice, me.facing(), 5);\nme.shoot(Element::Fire, me.facing(), 5);"),
}


def _calls(lang, element, power):
    up = element.upper()
    return {"python": f"me.shoot(Element.{up}, me.facing(), {power})", "javascript": f"me.shoot(Element.{up}, me.facing(), {power});",
            "java": f"me.shoot(Element.{up}, me.facing(), {power});", "csharp": f"me.Shoot(Element.{element}, me.Facing(), {power});",
            "c": f"mage_shoot(me, ELEMENT_{up}, mage_facing(me), {power});"}[lang]


SHOT = r"me\.shoot\(Element::(\w+), me\.facing\(\), (\d+)\);"


def in_languages(cpp):
    """Příklad v ostatních jazycích. Umí jen tvary použité výš, na jiném skončí chybou."""
    if not cpp:
        return {}
    out = {}
    enemy = re.fullmatch(r"Enemy\* e = world\.nearestEnemy\(\);\nif \(e != nullptr && (.+)\) \{\n    " + SHOT + r"\n\}", cpp)
    own = re.fullmatch(r"if \(me\.hp\(\) < me\.maxHp\(\) / 2\) \{\n    " + SHOT + r"\n\} else \{\n    " + SHOT + r"\n\}", cpp)
    if enemy:
        condition, element, power = enemy.groups()
        weak = re.fullmatch(r"e->hp\(\) \* (\d) < e->maxHp\(\)", condition)
        k = weak.group(1) if weak else None
        assert weak or condition == "world.distance(me.pos(), e->pos()) < 3", condition
        shot = {lang: _calls(lang, element, power) for lang in ("python", "javascript", "java", "csharp", "c")}
        out["python"] = "e = world.nearest_enemy()\nif e is not None and %s:\n    %s" % (
            f"e.hp() * {k} < e.max_hp()" if k else "world.distance(me.pos(), e.pos()) < 3", shot["python"])
        plain = f"e.hp() * {k} < e.maxHp()" if k else "world.distance(me.pos(), e.pos()) < 3"
        out["javascript"] = "const e = world.nearestEnemy();\nif (e !== null && %s) {\n    %s\n}" % (plain, shot["javascript"])
        out["java"] = "Enemy e = world.nearestEnemy();\nif (e != null && %s) {\n    %s\n}" % (plain, shot["java"])
        out["csharp"] = "Enemy e = world.NearestEnemy();\nif (e != null && %s)\n{\n    %s\n}" % (
            f"e.Hp() * {k} < e.MaxHp()" if k else "world.Distance(me.Pos(), e.Pos()) < 3", shot["csharp"])
        out["c"] = "Enemy *e = world_nearest_enemy(world);\nif (e != NULL && %s) {\n    %s\n}" % (
            f"enemy_hp(e) * {k} < enemy_max_hp(e)" if k else "world_distance(world, mage_pos(me), enemy_pos(e)) < 3", shot["c"])
        out["sql"] = "INSERT INTO actions (action, element, target, power)\nSELECT 'shoot', '%s', id, %s\nFROM enemies\nWHERE %s\nORDER BY distance LIMIT 1;" % (
            element.lower(), power, f"hp * {k} < max_hp" if k else "distance < 3")
        return out
    if own:
        a, pa, b, pb = own.groups()
        assert pa == pb
        out["python"] = "if me.hp() < me.max_hp() / 2:\n    %s\nelse:\n    %s" % (_calls("python", a, pa), _calls("python", b, pb))
        for lang, condition in {"javascript": "me.hp() < me.maxHp() / 2", "java": "me.hp() < me.maxHp() / 2", "c": "mage_hp(me) < mage_max_hp(me) / 2"}.items():
            out[lang] = "if (%s) {\n    %s\n} else {\n    %s\n}" % (condition, _calls(lang, a, pa), _calls(lang, b, pb))
        out["csharp"] = "if (me.Hp() < me.MaxHp() / 2)\n{\n    %s\n}\nelse\n{\n    %s\n}" % (_calls("csharp", a, pa), _calls("csharp", b, pb))
        out["sql"] = f"INSERT INTO actions (action, element, power)\nSELECT 'shoot',\n       CASE WHEN hp < max_hp / 2 THEN '{a.lower()}' ELSE '{b.lower()}' END, {pa}\nFROM me;"
        return out
    # Zbytek jsou střely za sebou, případně v cyklu.
    blocks = re.findall(r"(?:for \(int i = 0; i < (\d+); i\+\+\) \{\n    )?" + SHOT + r"(?:\n\})?", cpp)
    rebuilt = "\n".join((f"for (int i = 0; i < {n}; i++) {{\n    " if n else "") + SHOOT.replace("5)", f"{p})") % e + ("\n}" if n else "") for n, e, p in blocks)
    assert blocks and rebuilt == cpp, cpp
    loops = {"python": "for i in range(%s):\n    %s", "javascript": "for (let i = 0; i < %s; i++) {\n    %s\n}",
             "java": "for (int i = 0; i < %s; i++) {\n    %s\n}", "csharp": "for (int i = 0; i < %s; i++)\n{\n    %s\n}",
             "c": "for (int i = 0; i < %s; i++) {\n    %s\n}"}
    for lang, loop in loops.items():
        out[lang] = "\n".join(loop % (n, _calls(lang, e, p)) if n else _calls(lang, e, p) for n, e, p in blocks)
    rows = [f"('shoot', '{e.lower()}', {p})" for n, e, p in blocks for _ in range(int(n or 1))]
    out["sql"] = "INSERT INTO actions (action, element, power)\nVALUES " + ",\n       ".join(rows) + ";"
    return out


for _n in NODES:
    _u = USAGE[_n["id"]]
    _n["use"] = _u[0]
    _n["code"] = _u[1]
    _n["codes"] = in_languages(_u[1])


def main() -> None:
    ids = {n["id"] for n in NODES}
    for n in NODES:
        for r in n["requires"]:
            assert r in ids, (n["id"], r)
    data = {"_comment": "Generováno tools/data/skills_content.py – needitovat ručně.",
            "points_per_level": 2, "start_elements": [e["id"] for e in ELEMENTS if e.get("start")],
            "elements": ELEMENTS, "reactions": REACTIONS, "branches": BRANCHES, "nodes": NODES,
            "scrolls": {"chest_element_chance": 0.30, "boss_element": True, "enemy_element_chance": 0.02,
                        "chest_wisdom_chance": 0.15, "enemy_wisdom_chance": 0.01}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(NODES)} uzlů, {len(REACTIONS)} reakcí → {OUT}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
