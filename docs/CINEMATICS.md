# Filmové předěly (cinematiky)

Filmy se vyrábějí v Blenderu a do hry jdou jako hotové video. Blender potřebuje jen autor, hráčům se nic
neinstaluje. Tento dokument je závazný pro každého, kdo filmy tvoří nebo upravuje – lidi i AI agenty.

## Zásady (trvalé pravidlo zadavatele)

Každý předěl je **filmová scéna**, ne záznam hraní ani technická ukázka. Přemýšlej jako režisér, kameraman a
animátor zároveň.

1. **Kamera vypráví.** Využij celý 3D prostor: průlety, plynulé nájezdy, oblety postav, podhledy, nadhledy,
   široké záběry prostředí i detaily tváří a rukou. Když je důležitý svět, ukaž jeho velikost. Když je důležitá
   postava, dej jí čas zahrát scénu.
2. **Žádné ploché boční pohledy** a kompozice jako z běžného hraní. Kamera nestojí kolmo ke scéně ve výšce očí
   jen proto, že je to nejjednodušší.
3. **Hloubka obrazu.** Každý záběr má popředí, střed a pozadí. Používej hloubku ostrosti (`focus`), mlhu,
   protisvětlo a stíny. Postava se nesmí ztrácet v pozadí.
4. **Filmové světlo.** Každá scéna má vlastní náladu: směr a barvu slunce, barvu stínu, lampy, záři, barevné
   ladění. Noc, svítání a interiér nevypadají stejně.
5. **Živé, ale jednoduché prostředí.** Svět vypadá jako ve hře: herní modely a textury bez přidaných detailů (zadavatel propracované
   filmové prostředí odmítl, nehodilo se k 2D hře). Život mu dává pohyb – kývající se stromy, tekoucí voda, kouř, lidé při práci – a
   film z něj dělá kamera a světlo.
6. **Postavy hrají.** Žádné strnulé figurky: předjímání pohybu, váha, dech, pohled očí vede hlavu, hlava vede
   tělo, gesta mají nápřah a doznění. Postava reaguje na to, co se děje.
7. **Každá scéna je jiná.** Neopakuj stejný pohyb kamery ani stejnou kompozici. Tempo, střih a úhly vycházejí
   z příběhu, emocí a významu scény.
8. **Střih a délka.** Záběry na sebe navazují (směr pohledu, pohybu, světla). Střih má důvod. Filmy nespěchají: každý záběr
   dostane čas (zadavatel chtěl všechny filmy „o dost delší“) – příběhové 45–90 s, bossové 47–58 s, živly kolem 22 s, úvod
   2:17.
9. **Tvář CodeMage zůstává.** Barvy jen z herní palety, pixelové textury, postavy poznatelné podle herních spritů, místa ze hry.
   Když herní podklad na film nestačí, vyrob jeho kvalitnější filmovou podobu (jako 3D figurky místo spritů).
10. **Filmy jsou pro všechny jazykové cechy.** V obraze není kód žádného jazyka – jen runy, glyfy a světlo.
    Titulky jsou česky i anglicky a neslibují nic, co platí jen pro jeden jazyk.
11. **Ve městech a vesnicích nejsou monstra** – ani ve filmech.
12. **Kontrola před finálním renderem je povinná – v pohybu.** Přehled jednotlivých snímků nestačí; první várka filmů tak
    prošla a zadavatel ji odmítl jako nepřirozenou a uspěchanou. Před tím, než film ukážeš:
    - projdi **každý záběr v pohybu** na pásech po sobě jdoucích snímků (`tools/cinematics/check.py <film> strips`,
      12 snímků za sekundu) a hledej skoky póz, klouzání nohou, prkenné vstávání, ruce v hlavě, mrtvé výdrže,
      stejné pohyby u všech postav;
    - pusť **linter pohybu** (`check.py <film> lint`) a jeho nálezy oprav nebo zdůvodni;
    - ověř kompozici, čitelnost postav a děje, pohyb kamery, že kamera neprochází objekty ani zemí, že nic
      nepoblikává, nezrní a neprolíná se a že světlo sedí (noc musí být čitelná);
    - tempo: klíčová akce je celá vidět aspoň 1–1,5 s; vložené záběry kratší než 0,8 s jen s důvodem.
    Co nevyhovuje, oprav a vykresli znovu.
13. **Zvuk** (rozhodnutí zadavatele). Příběhové filmy a živly: jen filmová hudba a titulky. Bossové: dramatická hudba, řev bosse
    a skutečné filmové efekty (dopady, závan, hrom…). Nikde kroky, šustění, mluvené hlasy, smích ani povzdechy. Hudba v samotné
    hře se kvůli filmům nemění.
14. **Titulky.** Filmy mají titulky česky i anglicky (`META["captions"]`): repliky postav s uvedením mluvčího
    a krátké vyprávění. Musí souhlasit s příběhem a rozhovory ve hře (`game/data/dialogs/`, úkoly), nic si
    nepřimýšlej proti nim. Titulek je na obrazovce dost dlouho na přečtení (aspoň 1,5 s + 0,06 s na znak),
    nekryje důležitý děj a sedí na pohyb úst a gesta mluvčího. Děj ale musí být srozumitelný i bez nich.
    **Mluvení není slyšet** (rozhodnutí zadavatele): řeč nese titulek a herecká akce.

**Hranatý 3D styl** (rozhodnutí zadavatele): hrdina, vedlejší postavy i bossové jsou **hranaté 3D modely s černou obrysovou linkou** a
pixelovou texturou v barvách herního spritu. Boss je propracovaný a na první pohled poznatelný podle svého spritu, ale ne přeplácaný:
čisté velké kvádry, málo barev, výrazné oči a znaky. Zadavatel odmítl reliéf vytlačený ze spritu, hladké vymodelované tvory i
příliš detailní verze.

**Pohyb nesmí vyrušit** (výtky zadavatele): nikdo neprochází zdí, futry brány, stánkem ani jinou postavou, nikdo se neobjeví
v záběru z ničeho, světla z oken jsou zlaté kostky jako v úvodu a boss do arény vždy nějak přijde.

## Skutečná místa ze hry (trvalé pravidlo zadavatele)

Film se odehrává **přesně tam, kde se událost odehrává při hraní**. Hráč má mít pocit, že se jen změnila kamera
a způsob vyprávění téhož světa, ne že ho hra přenesla jinam.

15. **Žádné náhradní kulisy.** Nestav náhodná ani obecná prostředí. Místo se vyveze přímo z Godotu ze skutečné
    herní mapy (`film.world.Location`, viz níže) – se stejnými budovami, cestami, vegetací, terénem a předměty.
16. **Nejdřív nastuduj, potom toč.** Před každým filmem si projdi příslušnou mapu (`game/data/maps/`), scénu
    (`game/scenes/main/`), kontext události (úkoly, rozhovory, skripty) a dostupné podklady. Teprve potom piš scénu.
17. **Obohatit ano, přestavět ne.** Pro film smíš přidat detaily, lepší světlo, vegetaci, atmosféru a propracovanější
    modely. Architektura, zeměpis, rozmístění významných objektů a tvář místa zůstávají.
18. **Návaznost na hru.** Pozice postav, jejich natočení, vzhled, vybavení, denní doba a okolí odpovídají situaci
    ve hře v okamžiku, kdy se film spouští. Postavy stojí tam, kde je hráč před chvílí viděl
    (`Location.player`, `Location.npc(…)`, `Location.boss_spawn`). Denní dobu a počasí ber z `Location.daylight()`;
    filmové světlo ji smí zvýraznit, ne změnit (z poledne se nestane noc, pokud to není děj filmu).
19. **Plynulý přechod.** První záběr začíná u herní kamery (`Location.game_camera`) nebo na ni přirozeně navazuje
    a poslední záběr se k ní vrací, případně končí tam, kde hra pokračuje. Výjimka: vzpomínka, vize nebo skok
    v čase – ty musí být jako takové jasně odlišené (zatmívačka, záblesk, jiné ladění obrazu).
20. **Kdo spolu mluví, stojí proti sobě.** Postavy v rozhovoru jsou k sobě natočené tělem a dívají se na sebe
    (`a.look_at(b)`, `a.watch(b.head_world())`). Nikdo nemluví do prázdna ani zády k tomu, s kým mluví. Kamera
    drží osu rozhovoru (nepřeskakuje na druhou stranu spojnice postav), protizáběry přes rameno.

## Jak se film vyrobí

```
py -3.12 tools/cinematics/build.py <scéna> --stills 0.5,2,4.5     # přehled snímků (ladění, vteřiny)
py -3.12 tools/cinematics/build.py <scéna> --preview <složka>     # celý film + náhled MP4
py -3.12 tools/cinematics/build.py all                            # všechny filmy do hry
py -3.12 tools/cinematics/build.py <scéna> --dry                  # jen přehraje animaci: záznam a události, bez obrazu
py -3.12 tools/cinematics/build.py <scéna> --remix --preview <s.> # znovu smíchá zvuk k hotovým snímkům
py -3.12 tools/cinematics/check.py <scéna>                        # pásy snímků a linter pohybu (viz Kontrola)
```

Další volby: `--draft` (jen náhled: nepřepíše videa pro hráče ani `cinematics.json`; používej při ladění), `--jobs N` (souběžné rendery; při 16 GB paměti 2), `--scale 0.5`, `--no-prepare` (nevyrábět znovu
postavy a místa), `--no-sound-check` (jen pro rozpracované zkoušky, hotový film kontrolou zvuku projít musí).

Potřeba: Blender 5.x (proměnná `BLENDER`, nebo běžná instalace), ffmpeg, Python s Pillow a numpy.
`--stills` uloží snímky a jejich přehled `sheet.png` do `build/cinematics/stills/<scéna>/` (mimo git).
Celý film uloží do `build/films/<kvalita>/<scéna>.ogv` (mimo git) a zapíše ho do `game/data/cinematics.json`.
Po vykreslení se přidá záře světel a ztmavení rohů.

**Náhled ke schválení, pak ostrý render.** Nejdřív `--fast --preview <složka>` (bez stínů a vyhlazení, 60 snímků za sekundu).
Ostrý render až po schválení zadavatelem: 1920×816 a 144 snímků za sekundu (zadavatel chce aspoň 144).

```
CINE_FPS=144 py -3.12 tools/cinematics/build.py <film> --scale 1.5 --jobs 2 --draft --resume --master <předlohy> --preview <náhledy>
py -3.12 tools/cinematics/build.py <film> --from-master --master <předlohy> --no-prepare     # videa pro hráče, bez kreslení
py -3.12 tools/cinematics/build.py --list                                                    # jen znovu složí cinematics.json
```

- `--resume` naváže na přerušený render se stejným nastavením. `--master` uloží téměř bezztrátovou předlohu bez zvuku (všech 27 filmů
  6 GB) a smaže snímky. Předlohy nejsou v gitu a znovu se kreslí asi den, proto je nemaž.
- Dva Blendery najednou u bossů, tři u ostatních filmů. Víc jich grafická karta s 16 GB jen brzdí.
- Hláška „VADA … plná paměť stínů“ znamená, že část stínů chybí: uprav `shadow_pool_size` v `film/kit.py` a film vykresli znovu.
- `--remix` přepíše zvuk i ve videích pro hráče. Na zkoušky přidej `--draft`.

**Dvě kvality pro hráče:** `full` (1920×816, 144 sn./s) a `small` (1280×544, 72 sn./s, pro slabší počítače). Videa nejsou v gitu ani
v balíčku hry, hráč je stahuje zvlášť. Postup nahrání je v [RELEASE_LOCAL.md](RELEASE_LOCAL.md), důvody v D-297.

Soubory:

| Kde | Co |
|---|---|
| `tools/cinematics/build.py` | výroba: figurky → Blender → ffmpeg → video a seznam pro hru |
| `tools/cinematics/puppet_art.py` | vzhled (`LOOKS`, `CAST`) a povaha (`PERSONA`) postav, záložní těla z kvádrů |
| `tools/cinematics/people_sculpt.py`, `people_town.py`, `film/people.py`, `film/cloth.py` | starší vymodelovaná těla postav a látka; filmy je nepoužívají |
| `tools/cinematics/people_gallery.py` | obrázky postavy ze všech stran, mimika a pózy |
| `tools/cinematics/export_location.gd` | vývoz skutečného herního místa z Godotu (svět jako glTF + popis) |
| `tools/cinematics/film/world.py` | `Location`: herní místo postavené v Blenderu |
| `tools/cinematics/film/kit.py` | scéna: obloha, slunce, mlha, modely ze hry, terén, voda, kamera, ostrost |
| `tools/cinematics/film/puppet.py`, `motion.py` | postava (`Actor`), předmět v ruce (`Prop`), gesta |
| `tools/cinematics/film/creature.py`, `rigs.py` | boss (`Creature`): kostra, chůze, útoky; popis jednotlivých bossů |
| `tools/cinematics/creature_cast.py`, `creature_block.py` | hranatí bossové z malovaných kvádrů (soupis `BLOCKS`) |
| `tools/cinematics/sound/voices.py`, `sound/recordings/` | řev bossů z volných nahrávek zvířat |
| `tools/cinematics/sound/boss_score.py`, `film_score.py` | zvuk filmů bossů (hudba, řev, efekty) a hudba příběhových filmů a živlů |
| `tools/cinematics/boss_gallery.py` | obrázky bosse ze všech stran a v pózách |
| `tools/cinematics/film/fx.py`, `vfx.py` | částice, stuhy, záře; hotové efekty (oheň, kouř, déšť, kouzla, blesk) |
| `tools/cinematics/film/nature.py` | živé prostředí: ptáci, vítr, mraky, voda, lucerny |
| `tools/cinematics/sound/` | výroba zvuků, míchání podle událostí ve scéně, kontrola |
| `tools/cinematics/check.py` | kontrola pohybu: pásy snímků, linter, souhrn, samotest |
| `tools/cinematics/film/timeline.py` | klíče, náběhy, šum |
| `tools/cinematics/scenes/<id>.py` | jeden film = jeden soubor |

## Scéna

```python
from film import fx, kit, puppet
from film.puppet import Actor
from film.timeline import key, ramp, pulse, noise

META = {
    "id": "ada_wake", "duration": 16.0, "order": 20,
    "title": {"cs": "Probuzení", "en": "Awakening"},
    "trigger": "new_game",                       # kdy ho hra pustí, viz Zapojení do hry
    "captions": [(1.0, 4.5, "Český titulek.", "English caption.")],
    "sound": {"ambience": [(0, 16, "meadow_day", 1.0)], "reverb": "open",          # viz Zvuk
              "music": {"file": "village.ogg", "at": 2.0, "gain": 0.5, "fade_in": 2.0, "fade_out": 2.0}},
}

def build(st):            # jednou: postaví kulisy a herce, uloží si je do st.<jméno>
    ...

def frame(st, t):         # každý snímek: nastaví kameru, herce a efekty pro čas t (vteřiny)
    ...
```

Žádné klíčové snímky Blenderu: `frame` vždy nastaví celý stav pro čas `t`. Figurky se před každým `frame`
vracejí do výchozí pózy, takže nastavuješ jen to, co se má dít. Střih = od určitého času jiná kamera (a jiné
místo; víc míst postav daleko od sebe). Soubory, jejichž jméno začíná `_`, jsou společné moduly, ne filmy.

Souřadnice: Z nahoru, metry zhruba jako ve hře (figurka měří 1,45, s kloboukem 2). Úhly ve stupních,
`facing` 0 = k +X, 90 = k +Y. Barvy jsou jména z palety (`tools/art/palette.py`).

### Skutečné místo (`film.world.Location`)

```python
from film.world import Location

META = {..., "locations": ["prologue", ("village", 20, 27), ("city", 90, 40, 200)]}

def build(st):
    st.place = Location(st, "prologue")                 # samostatná scéna (prolog, arény bossů boss_r1…r9)
    st.place = Location(st, "village", (20, 27))        # otevřený svět: region a políčko (x, z) jeho mapy
    st.place = Location(st, "city", (90, 40), 200)      # třetí číslo = poloměr vývozu v metrech (výchozí 120)
```

`META["locations"]` říká, která místa film potřebuje; `build.py` je před vykreslením sám vyveze z Godotu
(`tools/cinematics/export_location.gd`) do `build/cinematics/maps/` (mimo git). Ručně:
`py -3.12 tools/cinematics/build.py --export village 20 27 [poloměr]`. Vývoz potřebuje naimportovaný projekt
(`game/.godot`); jiný checkout hry jde zadat proměnnou `CINE_GAME`, hotové mapy `CINE_MAPS`.

Jméno je scéna z `game/scenes/main/` (regiony otevřeného světa: village, forest, mountains, city, swamp, abyss,
citadel, tower, core, compiler_gate, headers_city, warehouses, memory_forge, court, tool_workshop, academy,
council_hall). Políčko (x, z) je sloupec a řádek v mapě regionu `game/data/maps/<region>.txt`; svět se načte
kolem něj. Souřadnice ve filmu: políčko (x, z) leží na `(x + 0.5, -(z + 0.5), výška)`; v otevřeném světě je
počátek regionu posunutý, proto se vždy opírej o údaje z `Location`, ne o vlastní přepočet.

- `place.player`, `place.player_start` – kde hráč stojí / kde do scény vstupuje
- `place.game_camera` – kde má kameru hra (plynulý přechod ze hry a zpět)
- `place.npc("npc_ada")`, `place.npcs` – kde stojí postavy; `place.find("altar")`, `place.nodes` – oltáře,
  portály, truhly, nepřátelé a další místa; `place.boss_spawn` – kde stojí boss (arény)
- `place.lights`, `place.lamps` – světla ze hry (lucerny, pochodně, krystaly) už postavená jako lampy
- `place.daylight(power)` – slunce, stín, mlha a obloha podle hry (volá se sama; `light=False` ji vypne)
- `place.info` – celý popis z Godotu (hudba regionu, mlha, voda…)
- stromy, keře a kameny jsou součástí vývozu (`place.trees`, `place.rocks`; `flora=False` je vynechá) – scéna si
  je už sama nesází

Film s více místy je staví daleko od sebe: `Location(st, "boss_r1", offset=(600, 0, 0))` (údaje už posun
obsahují).

Postavy ze hry se ve vývozu neobjevují (jsou to sprity) – film je staví jako 3D figurky na stejných místech.
Podrobnosti světa navíc (kouř, ptáci, další stromy, lidé v dálce) přidávej přes `st.model`, `st.box` a `fx`.

### Kulisy a světlo (`kit.Stage`, v kódu `st`)

- `st.sky(horizon, top, middle=None)`, `st.fog(amount, start, end, color=None)`, `st.grade(color)` (ladění záběru)
- `st.sun(azimuth, height, color, power, ambient)` – hlavní světlo se stíny; `ambient` je barva stínu
- `st.rimlight(azimuth, height, color, power)` – protisvětlo, oddělí postavy od pozadí
- `st.lamp(at, color, power)` – bodové světlo (vrací objekt, `lamp.data.energy` jde měnit každý snímek)
- `st.model(name, at, rot, scale)` – model ze hry (`game/assets/models/<name>.glb`, 456 kusů: domy, hrady,
  mosty, lodě, stromy, hory, studny, lucerny…)
- `st.box(size, at, color, rot)` – kvádr z palety: nábytek, zdi, schody, sloupy, vlastní stavby
- `st.ground(size, cells, color=fn(x, y), height=fn(x, y))` – terén z plošek; `kit.patches(x, y, [barvy], scale)`
  dá přirozené skvrny
- `st.water(size, at, deep, light, foam)` – hladina s plynoucími pruhy
- `st.wind(objekty, strength)` – rozkývá stromy a praporky
- `st.camera(at, look_at, fov, roll)`, `st.focus(distance, fstop)` (hloubka ostrosti, `None` = vše ostré),
  `st.fade(amount, color)` (zatmívačka, s bílou záblesk)
- vlastní sítě: `kit.frustum`, `kit.quad_mesh`, `kit.paint`, `st.add(name, mesh, material)`; materiály
  `st.toon` (stínovaný, barva z vrcholů), `kit.flat_material` (svítící)

- `st.night(…)` – noc s měsícem; `st.contrast(black, white)` – rozsah obrazu (volat až po `daylight()`/`night()`,
  otevřená louka v poledne potřebuje asi `(0.02, 0.8)`); `st.day_level()` – 0..1 podle denního světla
- `st.cut()`, `st.is_cut` – střih; `st.emit(druh, pos, síla, t=…, **údaje)` – událost pro zvuk (viz Zvuk)

### Postavy (`puppet.Actor`)

`Actor(st, "hero" | "ada" | "child" | "npc_elder" | "town_farmer" | …, scale=1.0, seed=n)` – jména jsou `CAST`
v `puppet_art.py` (hrdina, Ada, dítě a všechny postavy ze hry). `PERSONA` tamtéž popisuje povahu jako data: proporce,
tempo, rejstřík gest a smích – postavy se nesmějí hýbat všechny stejně. Po změně `PERSONA` stavěj bez `--no-prepare`.

Postava se řídí hlavně **rozvrhem akcí** v `build()`; nohy, ruce, pohled i hůl si dopočítá sama a mezi snímky nic neskáče:

```python
ada = Actor(st, "ada").at(place.npc("npc_ada"), facing=-90)
ada.do(1.0, "walk_to", bod); ada.do(3.2, "turn_to", hero); ada.do(3.8, "talk", hero, length=2.5)
hero.do(3.8, "listen", ada, beats=[4.6, 5.9]); hero.do(6.0, "nod")
```

- akce: `walk_to`, `run_to`, `step`, `turn_to`, `place` (střih), `stop`, `sit`, `kneel`, `crouch`, `lie`, `stand`, `watch`,
  `expression`, `pose` a gesta `talk`, `listen`, `laugh`, `nod`, `shake`, `wave`, `gasp`, `think`, `bow`, `cheer`, `shrug`,
  `shift_weight`, `point`, `offer_hand`, `pull_up`, `cast`, `hit`, `reach`, `pick_up`, `put_down`, `give`, `take`, `stow`
- `Prop(st, obj, floor, grip)` – předmět, který jde zvednout, nést, podat, položit a schovat
- po snímcích (`frame`): `at`, `look_at`, `watch`, `set(**póza)`, `add`, `play`; pózy viz `DEFAULTS`. Ruční `arm_a`/`arm_b`
  používej jen výjimečně – hůl a ruce pak nevede rozvrh a snadno škubnou
- `pose(open=1.7)` pootočí hlavu při pohledu na partnera víc ke kameře (oči zůstanou na něm) – pro profily v rozhovoru
- rozvrh běží i skryté postavě a pokračuje přes střih, takže jde stříhat do pohybu
- tělo je z kvádrů s černou linkou (`body="blocks"`, výchozí); starší vymodelovaná těla (`CINE_BODY=sculpt`, `people_sculpt.py`) zadavatel
  odmítl, nepoužívej je. Póza `open` otevírá dlaň, mimika přechází plynule
- body ve světě: `hand_world("a"|"b")`, `head_world`, `chest_world`, `hips_world`, `foot_world`, `shoulder_world`,
  `staff_top`, `body_point(x, y, z)`
- dech, mrkání, přenášení váhy, klobouk, lem i kroky (včetně událostí pro zvuk) běží samy
- **Gesta kontroluj zblízka zepředu:** hra je pro děti, žádné gesto se nesmí dát číst jako neslušné (jeden vztyčený prst)

**Lidé v pozadí:** `npc_villager` a `town_woman` mají přebarvitelné podoby (vlasy, pleť, oděv, čepice, vousy, věk). Podoba 0 je postava
ze hry; jiné vybere `seed` od 40 výš. Dva stejní lidé v jednom záběru jsou chyba. Rozdíly v povaze drží `PERSONA`: `pace` (tempo
chůze), `hunch` (ohnutá záda) a v `dims` `stoop` (hlava předsunutá před ramena) a `hand_k` (velikost rukou). Kdo má v ruce
věc od začátku (knížka učitele, kladivo kováře), má ji jako `Prop` v `actor.tool` a může ji odložit, podat i schovat.

**Nová postava:** vzhled patří do `LOOKS` v `puppet_art.py`, míry a povaha do `PERSONA`.

### Bossové (`creature.Creature`)

```python
boss = Creature(st, "two_headed_wolf", seed=3).at(place.boss_spawn, facing=-90)
boss.watch(hero.head_world())
boss.do(1.0, "arrive"); boss.do(4.0, "roar"); boss.do(6.5, "walk_to", boss.stand_off(hero)); boss.do(8.0, "attack", hero)
```

- akce: `arrive`, `idle`, `roar`, `walk_to`, `turn_to`, `attack`, `stomp`, `hit`, `fall`, `dissolve`, `kneel`, `rise`; každý boss je hraje
  po svém (stopy `ACTS` v `film/rigs.py`)
- vlastní akce jen pro jeden film: `boss.acts = {**boss.acts, "jméno": rigs.act(…)}` a pak `do(t, "jméno")`; `watch(bod, head=i)` dá
  každé hlavě vlastní cíl (vlk: 0 = horní jantarová, 1 = dolní zelená)
- `film/rigs.py` má u některých bossů akce navíc: `shield` (Strážce typů), `kneel` a `give` (Strážce vzpomínek), `oath` (Rytíř)
- Undefined Behavior: `pin(noha, bod, normála)` opře nohu o stěnu nebo strop, bez bodu ji pustí
- body: `top`, `center`, `head(i)`, `mouth(i)`, `eye(i)`, `hand(i)`, `tool(i)`, `foot(i)`, `joint(jméno)`, `points()`, `strike`, `reach`,
  `stand_off(cíl)`, `shake`, `jolt()` (otřes kamery po dopadech)

**Nový boss z kvádrů** (vzor: vlk a hydra v `creature_cast.py`):

1. Podle spritu si urči siluetu a klouby; v `film/rigs.py` založ rig s díly, hlavami, řetězy a stylem.
2. V `creature_cast.py` přidej funkci, která tělo složí z kvádrů (`creature_block.py`: `Blocks.box` pro tělo, `Blocks.limb` pro končetinu
   mezi dvěma klouby). Každá stěna má vlastní malířské plátno (`Wall`) v pixelech herní mřížky; barvy jen z palety. Černou linku přidá
   `film/creature.py` sám. Jméno zapiš do `BLOCKS`.
3. `creature_art.py build/cinematics/creatures <rig> --check`, pak zkušební otočka (`zkouska_boss`, `ZKOUSKA_BOSS=<rig>`) a prohlídka ze všech stran.
4. V `ACTS` napiš vlastní příchod, řev, útok, zásah a pád podle podstaty bosse; hlas přidej do `sound/voices.py`.
5. Změř posuny kloubů přes `--dry`, projdi pásy, teprve potom celý render.

Stopy v `ACTS` (úplný seznam je u `Creature._pose` v `film/creature.py`): dlaně `grip`, `wrist`, `palm`; řetěz `whip`, `lash` (v rigu `reel` = o kolik při šlehu vyjede z pěsti); hmyz
`claw`, `claw_fwd`, `buzz`, `wing_fold`; rozpad `crumble`, `assemble`. V rigu `grown` (díl vyroste), `dock` (kámen dosedne),
`brittle`; ve stylu `squat`, `leave` (plynulé odlepení od země), `blink: False`. V dílně `CLEAR` vynechá pixel (blána, cáry), `frayed()` roztřepí okraj, `sheet(lining=)` dá podšívku.
Zkušební filmy: `zkouska_boss` (vlk, hydra, archivář), `zkouska_boss_k` (golemové, rytíř), `zkouska_boss_l` (Stín, Mág, Undefined
Behavior); `ZKOUSKA_BOSS=<rig>` přepne na kontrolní stolici bez arény.

Pozor: `side` hlavy −1 je model vlevo (obráceně se krky zkříží); u těžkých těl rozlož zásah do 4–5 snímků (`out2`, 0,2 s);
díly posazené na těle potřebují váhy povrchu (`clay.weights`); řetězy ležící na zemi `ground`.

### Efekty (`vfx`, `fx`)

Každý efekt má příčinu, zdroj a následek: kouzlo se nabije u hole, letí a dopadne, z ohořelého místa stoupá dým,
ve vodě zůstanou kruhy. Úplný přehled je v záhlaví `film/vfx.py`.

- trvalé: `Fire`, `Smoke`, `Motes`, `Leaves`, `Snow`, `Rain`, `GroundFog`, `GodRays`, `Ripples`
- jednorázové: `Bolt(st, živel).cast(actor, cíl, čas)`, `Impact`, `Charge`, `Sparks`, `Dust`, `Shockwave`, `Splash`, `Flash`,
  `Lightning(surface=…).strike(None, bod, čas)` (zdroj na nebi si najde, podle povrchu nechá páru nebo spáleninu)
- `GodRays` (bez `toward`) sleduje skutečné slunce scény; kamera ať míří 40–70° stranou od něj
- sníh a světlušky nepatří do stejného záběru
- stavebnice pod tím: `fx.Soft` (kreslené částice), `fx.Trails` (stuhy), `fx.Glow`, `fx.rune(i)` (vymyšlené runy)

### Živé prostředí (`nature`)

`life = nature.alive(st, place, "day" | "dusk" | "night")` zapne ptáky, vítr v trávě a korunách, mraky a jejich stíny, život na
vodě, lucerny a prach ve světle. Části jdou vypnout (`birds=False`) nebo postavit zvlášť. `SkyClouds.gloom` 0..1 dělá bouřkové
mraky. Mraky a ptáci jsou vidět, jen když je v záběru obloha.

### Zvuk

Filmy bossů skládá `sound/boss_score.py` (dramatická hudba, řev, efekty v čase děje), příběhové filmy a živly `sound/film_score.py`
(jen hudba; skladbu a její úsek určuje tabulka v souboru). Postavy a efekty dál hlásí události (kroky, dopady…), do zvuku z nich jde
jen **řev bosse** – akce `boss.do(t, "roar")`, nebo ručně `st.emit("howl", actor="two_headed_wolf")`. Řev téhož bosse zazní nejdřív
po čtyřech sekundách znovu. Hudba i efekty jsou CC0, původ každého souboru je v `CREDITS.md`.

Hlasy bossů skládá `sound/voices.py` ze skutečných nahrávek zvířat v `sound/recordings/` (volná díla, původ v `CREDITS.md`):
nahrávka se zpomalí, vrstvy se složí a přidá se dozvuk. Ukázky: `py -3.12 -m sound.voices <složka>` z `tools/cinematics`.

Mix (`sound/mix.py`, `score`) drží −18 LUFS, špičku do −1 dBTP a hlídá výpadky hudby; když neprojde, build skončí chybou.
`build.py <film> --remix` přemíchá zvuk hotového filmu bez kreslení.

### Kontrola pohybu (`check.py`)

`strips` uloží pásy po sobě jdoucích snímků každého záběru, `lint` hledá skoky kloubů, klouzání nohou, škubnutí a „radarové“
otáčení hlavy, hůl a předloktí přes tvář, hůl vedenou bez ruky, předmět v těle, nohu v hábitu, ořízlou hlavu, akci
opožděnou po střihu, mrtvé výdrže, příliš krátké záběry a nehybnou kameru. Linter nenahrazuje oči: vždy projdi i pásy.
`--selftest` ověří, že umělé vady opravdu najde. Výstup je v `build/cinematics/check/<film>/`.

### Čas (`timeline`)

`key(t, [(čas, hodnota[, náběh]), …])` (náběhy linear, in, out, inout, back, bounce, hold, sine; umí i n-tice),
`ramp(t, od, do)`, `pulse(t, start, délka)`, `noise(t, seed)` (třes kamery, vítr), `blend(póza_a, póza_b, w)`.

## Zapojení do hry

`META["trigger"]` říká, kdy hra film pustí. Víc filmů se stejným spouštěčem jde po sobě podle `order`.

| Spouštěč | Kdy | Kde v kódu |
|---|---|---|
| `new_game` | nová hra, před prologem i před vesnicí po volbě „Už znám základy“ | `tutorial.gd: start_new_game`, `skip_prologue` |
| `boss:<id>` | příchod do arény; herní nástup bosse pak běží zkráceně | `game.gd: _start_boss_intro` |
| `boss_defeated:<id>` | 1,35 s po pádu bosse | `game.gd: _on_boss_defeated` |
| `act2` | první příchod do kraje druhého dějství | `game.gd: _arrival_films` |
| `element:<id>` | odemčení živlu, nebo první dovednost v jeho větvi (arkána, oheň a led jsou známé od začátku) | `cinematics.gd: _ready` |
| `ending`, `post_credits` | dokončení posledního úkolu druhého dějství; hra zatím nemá titulky, proto jdou hned po sobě | `cinematics.gd: _on_quest_changed` |
| `""` | jen v galerii | |

Jak to funguje (`game/scripts/autoload/cinematics.gd`, `game/scripts/ui/cinematic_player.gd`):

- Hra čte `game/data/cinematics.json` a videa stažená vedle hry (`game/scripts/systems/film_files.gd`), ve vývojové verzi přímo
  `build/films/`. Nový film nepotřebuje žádný další krok ve hře. Chybí-li seznam nebo video, film se tiše přeskočí, hra běží jako dřív
  a galerie ho po stažení nabídne odemčený.
- Film se pouští jednou: značka `cine:<id>` v uložené hře a navíc seznam v nastavení (galerie platí pro všechny
  uložené hry). Předěly jde vypnout v Nastavení → Hra; galerie hraje i tak.
- Přehrávač: zatmívačka ze hry do černé, film přes celé okno se zachováním poměru stran, titulky v jazyce hry,
  hra po dobu filmu stojí a hudba je ztlumená. Přeskočit jde klávesou, tlačítkem myši nebo gamepadu, ne však
  v první 0,6 s (ochrana před omylem). Přeskočí se vždy jen právě hraný film.
- V testech, v nástrojích a bez okna se nic nepřehrává ani neoznačuje.
- Galerie „Filmy“ v hlavním menu ukazuje filmy v pořadí příběhu; neviděné jsou zamčené a neprozrazují název.

## Filmy ve hře

Celkem 27 filmů, dohromady asi 22 minut.

| Film | Spouštěč | Délka | Místo ze hry |
|---|---|---|---|
| `intro_world` Svět CodeMage | `new_game` | 137,5 s | vesnice, krajina a řeka, Město Funkcí |
| `boss_<id>` (9 bossů) | `boss:<id>` | 47–58 s | arény `boss_r1` až `boss_r9` |
| `memory_guardian` Vzpomínka Strážce | `boss_defeated:type_guardian` | 68,6 s | aréna 1, škola ve vesnici |
| `omen_reflection` Odraz | `boss_defeated:two_headed_wolf` | 59 s | tůň v Lese Podmínek |
| `campfire_ada` U ohně | `boss_defeated:archivist` | 68,6 s | břeh u východní brány Města Funkcí |
| `life_returns` Život se vrací | `boss_defeated:hydra` | 63 s | brána, most a řeka u Města Funkcí |
| `return_home` Návrat domů | `boss_defeated:generic_mage` | 65 s | vesnice |
| `act2_gate` Brána Překladače | `act2` | 64,6 s | Jádro, Brána Překladače |
| `ending` Jazyk Stvoření | `ending` | 88 s | Síň rady, vesnice, Adina věž v prologu |
| `post_credits` Další stránka | `post_credits` | 44 s | oltář v prologu |
| `element_<id>` (9 živlů) | `element:<id>` | 21–22 s | vize u oltáře v prologu |

Filmy `ada_wake` a `first_spell` do hry nejdou (rozhodnutí zadavatele 31. 12. 2026): prolog hráč prožije rovnou ve hře.
Scény v dílně zůstaly s `"internal": True`.

Živel hráč odemyká kdekoli ve světě, proto jsou filmy živlů pojaté jako vize (bílý záblesk na začátku a konci)
na místě, kde hrdina dostal magii.

## Co dílna zatím neumí

Než začneš točit, počítej s tím:

- **Skrytá postava nehraje svůj rozvrh** a `reach` nejde vést přes střih. `pose` hned po `sit` nebo `turn_to` škubne hlavou.
- **Stín mimo záběr:** EEVEE nemusí vykreslit stín tělesa, které není v záběru.
- **`path()`** bere jen n-tice, ne seznamy.
- **Svět je jedna sloučená síť.** Jednotlivé domy, okna nebo lucerny nejdou pojmenovat; hledají se podle polohy
  z mapy nebo podle barvy. Posun kusů arény řeší `_bossb.py` rozdělením sítě na políčka.
- **`Location.lamps`** staví jen `max_lamps` světel nejbližších hráči. Lampy ze hry jsou laděné na pohled
  z dálky; v detailu přepalují – ztlum je.
- **Kamera nehlídá kolize.** Polohu kamery kontroluj podle mapy a na snímcích; velké hlavy a klobouky figurek
  snadno zakryjí záběr.
- **Postavy o sobě navzájem nevědí:** při podání ruky nebo blízkém hovoru se jejich hole a hábity můžou zkřížit. Rozestup
  aspoň 1,5 m, hůl v ruce dál od partnera.
- **Průhlednost** (`alpha`, `reveal` < 1, `flat_material` bez `blended`) se kreslí rozptýlenými tečkami a těleso
  při ní nevrhá stín. 
- **Částice u objektivu** narostou do velkých čtverců – skryj je, když jsou blízko kamery.
- **`build.py` nevypisuje výstup Blenderu.** Měřené hodnoty si ze scény zapiš do souboru.
- **Ladění trvá:** `run.py` počítá všechny snímky od nuly, i když chceš jen pár stillů z konce filmu.
- **Vývoz otevřeného světa je velký** (poloměr 120 m ≈ 200 MB). Ber co nejmenší poloměr.
