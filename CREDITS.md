# Credits

## Kód třetích stran
| Knihovna | Licence | Použití |
|---|---|---|
| [Godot Engine](https://godotengine.org) 4.7.2 | MIT | engine |
| [godot-cpp](https://github.com/godotengine/godot-cpp) 10.0.0 | MIT | C++ bindingy GDExtension |
| [doctest](https://github.com/doctest/doctest) 2.5.3 | MIT | unit testy interpretu |
| [GUT](https://github.com/bitwes/Gut) 9.7.1 | MIT | unit testy GDScriptu (`game/addons/gut`) |

## Fonty třetích stran
Fonty přibalené k testovacímu doplňku GUT (`game/addons/gut/`), používá je jen rozhraní testů, ne hra.
Všechny jsou pod licencí [SIL Open Font License 1.1](game/addons/gut/fonts/OFL.txt).

| Font | Autor | Soubory |
|---|---|---|
| Anonymous Pro | Mark Simonson | `game/addons/gut/fonts/AnonymousPro-*.ttf` |
| Courier Prime | Alan Dague-Greene (Quote-Unquote Apps) | `game/addons/gut/fonts/CourierPrime-*.ttf` |
| Lobster Two | Pablo Impallari, Igino Marini | `game/addons/gut/fonts/LobsterTwo-*.ttf` |
| Source Code Pro | Adobe | `game/addons/gut/source_code_pro.fnt` |

## doctest
`game/data/compiler/doctest.h` – [doctest](https://github.com/doctest/doctest) 2.4.11, © 2016–2023 Viktor Kirilov,
licence MIT (text je v hlavičce souboru). Hra ho přibaluje do projektů questů Dílny Nástrojů (unit testy).

## Assety
Grafika, modely, font, zvuky a záložní hudba (`game/assets/audio/`) jsou generovány skripty v `tools/art/`
(vlastní tvorba projektu). Hudba v `game/assets/music/` se distribuuje pro CodeMage a je mimo licenci MIT projektu.

## Nahrávky pro hlasy bossů ve filmových předělech
Řev a hlasy bossů ve filmech se skládají z krátkých výřezů volných nahrávek zvířat a tvorů (`tools/cinematics/sound/recordings/`).

| Nahrávky | Zdroj | Licence |
|---|---|---|
| `wolf_howl_1`, `wolf_howl_2` | U.S. Fish & Wildlife Service, [Wolf howls](https://commons.wikimedia.org/wiki/File:Wolf_howls.ogg) | volné dílo vlády USA |
| `grizzly_1`, `bison_1`, `elk_1`, `dragons_mouth`, `steam` | National Park Service, [Yellowstone Sound Library](https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm) | volné dílo vlády USA |
| `throat_chant` | szegvari, [Creature Shaman throat Sing Chant Vocal Mastered.wav](https://freesound.org/s/609180/) | CC0 |
| `sea_monster` | cylon8472, [Deep sea monster.flac](https://freesound.org/s/341173/) | CC0 |
| `beast_breath` | perspektywa_tn, [heavy_breathing_beast](https://freesound.org/s/844096/) | CC0 |
| `dragon_deep` | J.R.Mythical, [Dragon Roar) longform) deep.mp3](https://freesound.org/s/563681/) | CC0 |
| `dragon_roar1` | AMWD_Mortsel-Edegem-Kontich, [Dragon roar 1.wav](https://freesound.org/s/651817/) | CC0 |
| `deep_growl` | uagadugu, [Deep Monster Growl](https://freesound.org/s/222523/) | CC0 |
| `monster_roar` | JalynCatbtg, [Monster Roar.wav](https://freesound.org/s/618192/) | CC0 |
| `low_roar` | Robson220pl, [Low Monster Roar](https://freesound.org/s/497056/) | CC0 |
| `dragon_ire` | soundmast123, [dragon breathe ire](https://freesound.org/s/532156/) | CC0 |
| `alien_vocal` | CVLTIV8R, [Creature Monster Alien Vocal FX.wav](https://freesound.org/s/803044/) | CC0 |
| `demon_grumble` | RaspberryTickle, [Demon Grumble/Whisper](https://freesound.org/s/232145/) | CC0 |
| `devil_beast` | TheVoiceJournals, [DEVIL BEAST](https://freesound.org/s/815464/) | CC0 |
| `growl_low` | mburgess1, [Deep Growl](https://freesound.org/s/368255/) | CC0 |
| `dragon_big` | VladimirPetrakov, [Dragon Roar short](https://freesound.org/s/467228/) | CC0 |
| `dragon_body` | J.R.Mythical, [Dragon quick roar) mammel.wav](https://freesound.org/s/563688/) | CC0 |
| `monster_screech` | Khrinx, [Monster screech](https://freesound.org/s/565024/) | CC0 |
| `monster_low` | ecfike, [Monster Low Roar.wav](https://freesound.org/s/132871/) | CC0 |
| `monster_rattle` | Nox_Sound, [Voice_Monster_Rattle_Mono.wav](https://freesound.org/s/496080/) | CC0 |

## Hudba a efekty filmových předělů
Zvuk filmů před bossy (`tools/cinematics/sound/boss_score.py`) skládá volnou filmovou hudbu a zvukové efekty z nahrávek
(`tools/cinematics/sound/recordings/film/`, `…/fx/`; výřezy stahuje a stříhá `sound/fetch_cc0.py`); příběhové a živlové filmy
(`sound/film_score.py`) nesou jen filmovou hudbu z téhož zdroje. Do hry jde jen hotové video.

Hudba pochází z FreePD (stránka zavřená; všechny skladby tam byly vydané pod CC0 – licence i zařazení skladby ověřeny na archivovaných stránkách žánrů: [epic](https://web.archive.org/web/20250107032731/https://freepd.com/epic.php), [horror](https://web.archive.org/web/20230325204208/https://freepd.com/horror.php), [scoring](https://web.archive.org/web/20250601181451/https://freepd.com/scoring.php), [misc](https://web.archive.org/web/20231213063125/https://freepd.com/misc.php), [romantic](https://web.archive.org/web/20251208231555/https://freepd.com/romantic.php), [upbeat](https://web.archive.org/web/20250108092120/https://freepd.com/upbeat.php); soubory z kopie [archive.org/details/freepd](https://archive.org/details/freepd)).

Dva stažené soubory (The Abyss, Behind the Sword) nesly ve vlastním štítku starší označení CC BY 4.0. Použité jsou pod CC0, pod kterou je zveřejnilo FreePD.

| Soubor | Skladba | Licence |
|---|---|---|
| `film/night_attack` | [Night Attack](https://archive.org/download/freepd/epic/Night%20Attack.mp3) (epic, 55–153.2 s) | CC0 |
| `film/ice_and_snow` | [Ice and Snow](https://archive.org/download/freepd/scoring/Ice%20and%20Snow.mp3) (scoring, 0–66 s) | CC0 |
| `film/satin_danger` | [Satin Danger](https://archive.org/download/freepd/horror/Satin%20Danger.mp3) (horror, 28–84 s) | CC0 |
| `film/rulers_of_our_lands` | [Rulers of Our Lands](https://archive.org/download/freepd/epic/Rulers%20of%20Our%20Lands.mp3) (epic, 46–106 s) | CC0 |
| `film/mothership` | [Mothership](https://archive.org/download/freepd/epic/Mothership.mp3) (epic, 50–108 s) | CC0 |
| `film/behind_the_sword` | [Behind the Sword](https://archive.org/download/freepd/misc/Behind%20the%20Sword.mp3) (misc, 12–72 s) | CC0 |
| `film/cursed_intro` | [Cursed Intro](https://archive.org/download/freepd/horror/Cursed%20Intro.mp3) (horror, 0–60 s) | CC0 |
| `film/the_abyss` | [The Abyss](https://archive.org/download/freepd/horror/The%20Abyss.mp3) (horror, 0–52 s) | CC0 |
| `film/alien_invasion` | [Alien Invasion](https://archive.org/download/freepd/horror/Alien%20Invasion.mp3) (horror, 18–72 s) | CC0 |
| `film/heroic_adventure` | [Heroic Adventure](https://archive.org/download/freepd/epic/Heroic%20Adventure.mp3) (epic, 0–134 s) | CC0 |
| `film/go_on_without_me` | [Go On Without Me](https://archive.org/download/freepd/epic/Go%20On%20Without%20Me.mp3) (epic, 61–131 s) | CC0 |
| `film/night_vigil` | [Night Vigil](https://archive.org/download/freepd/epic/Night%20Vigil.mp3) (epic, 0–62 s) | CC0 |
| `film/lovely_piano_song` | [Lovely Piano Song](https://archive.org/download/freepd/romantic/Lovely%20Piano%20Song.mp3) (romantic, 24–94 s) | CC0 |
| `film/motions` | [Motions](https://archive.org/download/freepd/upbeat/Motions.mp3) (upbeat, 37–102 s) | CC0 |
| `film/romantic_inspiration` | [Romantic Inspiration](https://archive.org/download/freepd/romantic/Romantic%20Inspiration.mp3) (romantic, 84–150 s) | CC0 |
| `film/lonely_mountain` | [Lonely Mountain](https://archive.org/download/freepd/epic/Lonely%20Mountain.mp3) (epic, 87–153 s) | CC0 |
| `film/emotional_blockbuster_2` | [Emotional Blockbuster 2](https://archive.org/download/freepd/epic/Emotional%20Blockbuster%202.mp3) (epic, 14–104 s) | CC0 |
| `film/shining_stars` | [Shining Stars](https://archive.org/download/freepd/romantic/Shining%20Stars.mp3) (romantic, 95–140 s) | CC0 |
| `film/magical_transition` | [Magical Transition](https://archive.org/download/freepd/misc/Magical%20Transition.mp3) (misc, 7–30 s) | CC0 |
| `film/action_strike` | [Action Strike](https://archive.org/download/freepd/scoring/Action%20Strike.mp3) (scoring, 110–133 s) | CC0 |
| `film/the_ice_giants` | [The Ice Giants](https://archive.org/download/freepd/epic/The%20Ice%20Giants.mp3) (epic, 18–41 s) | CC0 |
| `film/hit_n_smash` | [Hit n Smash](https://archive.org/download/freepd/epic/Hit%20n%20Smash.mp3) (epic, 99–130 s) | CC0 |
| `film/strength_of_the_titans` | [Strength of the Titans](https://archive.org/download/freepd/epic/Strength%20of%20the%20Titans.mp3) (epic, 34–58 s) | CC0 |
| `film/brewing_potions` | [Brewing Potions](https://archive.org/download/freepd/misc/Brewing%20Potions.mp3) (misc, 69–92 s) | CC0 |
| `film/the_range` | [The Range](https://archive.org/download/freepd/epic/The%20Range.mp3) (epic, 62–85 s) | CC0 |
| `film/painting_room` | [Painting Room](https://archive.org/download/freepd/misc/Painting%20Room.mp3) (misc, 79–102 s) | CC0 |
| `film/dark_hallway` | [Dark Hallway](https://archive.org/download/freepd/misc/Dark%20Hallway.mp3) (misc, 23–47 s) | CC0 |

Efekty jsou veřejné náhledy nahrávek z Freesoundu (licence CC0 ověřena na stránce každého zvuku).

| Soubor | Nahrávka | Autor | Licence |
|---|---|---|---|
| `fx/wolf_growl` | [21_Lobo_gruñendo.wav](https://freesound.org/s/472401/) | JoseAgudelo | CC0 |
| `fx/whoosh_dark` | [Woosh, Dark, Impact, Deep, Ghost](https://freesound.org/s/522691/) | julianmateo_ | CC0 |
| `fx/avalanche_hit` | [Avalanche Hit](https://freesound.org/s/457528/) | Breviceps | CC0 |
| `fx/rock_destroy` | [Rock destroy](https://freesound.org/s/524312/) | Bertsz | CC0 |
| `fx/giant_step` | [Giant step](https://freesound.org/s/721601/) | DasWaff | CC0 |
| `fx/jump_splash` | [jump into water splash sound.wav](https://freesound.org/s/320330/) | NIkhill Kumar | CC0 |
| `fx/sword_draw` | [Slow Sword Draw.mp3](https://freesound.org/s/417033/) | FunWithSound | CC0 |
| `fx/magic_blast` | [Magic - Blast or Whoosh](https://freesound.org/s/802725/) | Vrymaa | CC0 |
| `fx/impact_deep` | [DSGNImpt_Deep Cinematic Impact 3_ZAZZ](https://freesound.org/s/754422/) | zazz.sound.design | CC0 |
| `fx/whoosh_cape` | [ESE - WHOOSH - EPIC - Steel Cape.wav](https://freesound.org/s/475894/) | EpicSoundEffects | CC0 |
| `fx/riser_mid` | [Riser_mid_03.wav](https://freesound.org/s/647535/) | balolo | CC0 |
| `fx/dark_hit` | [Dark Hit 1](https://freesound.org/s/684804/) | MathewHenry | CC0 |
| `fx/storm_gust` | [Storm Amy Gust in Urban Environment](https://freesound.org/s/830009/) | Sandy-Ogilvie | CC0 |
| `fx/hit_verb_dark` | [Hit reverb (dark)](https://freesound.org/s/701308/) | xkeril | CC0 |
| `fx/whoosh_impact` | [Whoosh Impact](https://freesound.org/s/879270/) | Qvantor | CC0 |
| `fx/rev_boom` | [Reverse Boom](https://freesound.org/s/879264/) | Qvantor | CC0 |
| `fx/cine_impact_1` | [DSGNImpt_Deep Cinematic Impact 1_ZAZZ](https://freesound.org/s/754420/) | zazz.sound.design | CC0 |
| `fx/heavy_whoosh` | [Heavy Whoosh](https://freesound.org/s/730959/) | SoundBiterSFX | CC0 |
| `fx/boom_tail` | [Cinematic Boom Long Tail](https://freesound.org/s/879262/) | Qvantor | CC0 |
| `fx/debris_crash` | [Big falling debris (crash)](https://freesound.org/s/703247/) | xkeril | CC0 |
| `fx/quake_crack` | [Cracking Earthquake (cracking soil, cracking stone)](https://freesound.org/s/222521/) | uagadugu | CC0 |
| `fx/thunder_crack` | [Thunder big crack explosive close ms 77mel 190903.flac](https://freesound.org/s/574412/) | TRP | CC0 |
| `fx/avalanche_roar` | [Avalanche, snowstorm, huge, low frequency.wav](https://freesound.org/s/702903/) | FALL-E | CC0 |
| `fx/avalanche_hit2` | [avl05.wav](https://freesound.org/s/162674/) | blaukreuz | CC0 |
| `fx/low_impact` | [Cinematic Low Pitch Impact](https://freesound.org/s/408141/) | Jofae | CC0 |
| `fx/huge_impact` | [Huge Impact #2](https://freesound.org/s/273918/) | IanStarGem | CC0 |
| `fx/drone_sweep` | [Sound design cinematic drone sweep](https://freesound.org/s/580505/) | leonelmail | CC0 |
| `fx/metal_riser` | [Metallic Horror Riser FX.wav](https://freesound.org/s/545798/) | eldiariosonoro_ | CC0 |
| `fx/quake_rumble` | [FX - Earthquake](https://freesound.org/s/529244/) | bolkmar | CC0 |
| `fx/dramatic_hit` | [Dramatic Hit](https://freesound.org/s/222517/) | qubodup | CC0 |
| `fx/bay_hit` | [Micheal Bay Hit](https://freesound.org/s/347561/) | Kinoton | CC0 |
| `fx/strong_gust` | [Super strong gust of wind](https://freesound.org/s/655669/) | shaunre | CC0 |
| `fx/riser_slam` | [Riser Slam Boom \| Trailer Effect](https://freesound.org/s/770200/) | deep_ | CC0 |
| `fx/pass_whoosh` | [DSGNWhsh_Whoosh, Futuristic, Synthetic, Pass-By, Cinemati…](https://freesound.org/s/848212/) | JW_Audio | CC0 |
| `fx/braam_long` | [Braam 2_G](https://freesound.org/s/886284/) | CAT-FOX_ALEX | CC0 |
| `fx/accent_dark` | [Dark Suspense Accent](https://freesound.org/s/869757/) | mikiko850 | CC0 |
| `fx/electric_punch` | [ELECTRIC LONG BOOMY PUNCH](https://freesound.org/s/826215/) | ROHHSADOTCOM | CC0 |
| `fx/synth_boom` | [Cinematic Boom, Deep Synth Hit Stab](https://freesound.org/s/845165/) | DanJFilms | CC0 |
| `fx/cine_impact_4` | [DSGNImpt_Deep Cinematic Impact 4_ZAZZ](https://freesound.org/s/754423/) | zazz.sound.design | CC0 |
| `fx/cine_impact_5` | [DSGNImpt_Deep Cinematic Impact 5_ZAZZ](https://freesound.org/s/754424/) | zazz.sound.design | CC0 |
| `fx/braam_hit` | [BRAAM-HIT](https://freesound.org/s/431316/) | vykroft | CC0 |
| `fx/rafaga` | [RafagaViento.wav](https://freesound.org/s/390688/) | Tagiri | CC0 |
| `fx/sword_heavy` | [heavy sword against sword or shield](https://freesound.org/s/588278/) | marchelonia | CC0 |
| `fx/sub_drop` | [Subterranean Deep Sub-Bass Rumble Drop](https://freesound.org/s/856174/) | brktkrgll | CC0 |
| `fx/cine_impact_2` | [DSGNImpt_Deep Cinematic Impact 2_ZAZZ](https://freesound.org/s/754421/) | zazz.sound.design | CC0 |
| `fx/portal_swirl` | [Magic Vortex Swirl](https://freesound.org/s/880777/) | Qvantor | CC0 |
| `fx/water_surge` | [Thằn Lằn Khổng Lộ Nước](https://freesound.org/s/484197/) | SieuAmThanh | CC0 |
| `fx/dive_splash` | [5 meters dive.wav](https://freesound.org/s/529794/) | bruno.auzet | CC0 |
| `fx/splash_loud` | [Văng Nước - Lớn Tiếng - Đơn Kênh](https://freesound.org/s/676380/) | SieuAmThanh | CC0 |
| `fx/whoosh_boom` | [whoosh+boom.wav](https://freesound.org/s/118934/) | Capashen | CC0 |
| `fx/whoosh_low` | [Low frequency whoosh](https://freesound.org/s/398638/) | DianneLaChauveSouris | CC0 |
| `fx/warp_sweep` | [Warp Sweep](https://freesound.org/s/747183/) | clif_creates | CC0 |

## Licence projektu
Vlastní kód, data a assety CodeMage jsou pod licencí MIT – viz [LICENSE](LICENSE). Kód a fonty třetích
stran si ponechávají své licence uvedené výše.
