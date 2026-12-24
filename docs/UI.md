# UI hry – pravidla vzhledu a ovládání (D-266)

Cíl: hráč na každé obrazovce hned vidí, kde je, co může udělat a jak odejít. Všechna okna vypadají jako jedna hra.

## Základ

| Věc | Kde | Pravidlo |
|---|---|---|
| Barvy, písmo, styly prvků | `game/scripts/ui/ui_theme.gd` | Tlačítka, posuvníky, zaškrtávání, záložky, nabídky a dialogy mají vzhled z motivu. V oknech je znovu nestyluj. |
| Textury a ikony | `tools/art/ui.py` → `game/assets/ui/` | Jen přes generátor. Ikony oddílů `UiTheme.section_icon("journal")`, drobné prvky `UiTheme.icon("widgets", n)`. |
| Okno | `GameWindow` | Titulek nebo lišta oddílů, zavírací křížek vpravo nahoře, Esc zavírá. Velikost řeší `fit_panel(nejmenší použitelná velikost)`. |
| Nabídka a oddíly | `MenuPages` | Hlavní menu a pauza: nabídka vlevo, oddíl vpravo, v úzkém okně se střídají a oddíl má tlačítko Zpět. |
| Lišta oddílů | `SectionBar` | Deník, Postava, Dovednosti, Znalosti, Mapa, Příručka. Všechna tato okna mají `MAIN_SIZE`, aby při přepínání nic neposkakovalo. |

## Písmo

- Pixelové písmo se zvětšuje jen celočíselně: **22 px** běžný text, **33 px** nadpis (`UiTheme.TITLE_SIZE`), 44 a 66 px jen velké nápisy. Velikost pod 22 px se vykreslí poloviční a nedá se číst – nepoužívat.
- Důležitost odlišuje barva, ne velikost: `ACCENT` nadpisy a vybrané, `TEXT` obsah, `DIM` vedlejší údaje, `ERROR` chyby a nevratné akce.
- Okna se nezvětšují neceločíselně (rozmazané písmo). Větší plochu dostane obsah.

## Rozvržení

- Tmavý rám (`"book"`) mají všechna okna. Pergamen (`UiTheme.parchment_style()`, text `INK`) je jen pro delší čtení: detail úkolu, příručka, rozhovor, lekce.
- Seznam vlevo, podrobnosti vpravo. Vybraný řádek je zvýrazněný a akce patří k němu, ne ke každému řádku zvlášť.
- Na obrazovce je nejvýš jedna hlavní akce: `UiTheme.make_primary(tlačítko)`. Ostatní tlačítka jsou obyčejná, řádky a volby s více údaji mají `theme_type_variation = "Card"`, svislé nabídky `UiTheme.make_menu_item(tlačítko)`.
- Mezery: 6 px uvnitř skupiny, 12 px mezi prvky, 20 px mezi sekcemi. Oddíly odděluj nadpisem a místem, ne dalším rámečkem v rámečku.
- Prázdný stav vždy řekne, co tam bude a jak to získat.
- Klávesa se ukazuje přes `Controls.key_caption(akce)`, nikdy natvrdo.
- Nevratná akce (smazat, přepsat, ztratit postup) se ptá.

## Velikost na různých monitorech (D-267)

- Navrhuj pro plátno 1280×720 a větší. Větší obrazovku zvětší `content_scale_factor`, kód okna o tom neví. Počítej jen v logických jednotkách: `get_viewport_rect().size`, ne velikost okna v pixelech.
- Polohu a velikost částí HUDu počítá jedině `Hud.calculate_layout()`. Stejný výpočet kreslí náhled v Nastavení. Nový prvek HUDu patří sem, ne na pevné souřadnice.
- Okno se samo nikdy nezvětšuje (`scale` nejvýš 1), jen se zmenší, když se nevejde. Okno otevřené z jiného jde do popředí (`GameWindow.open`) a zakryté nereaguje na zkratky (`GameWindow.covered`).
- U oken s kódem má přednost kód: vedlejší sloupec zmizí pod tlačítko, když by se nevešel celý běžný řádek (`SpellEditor._code_line_width`).
- Odpovědi v rozhovoru jsou svislý seznam, dlouhá věta se zalomí a neteče mimo okno.

## Kontrola

- `test_ui_layout.gd` projde všechna okna na 14 monitorech česky i anglicky a na menších i s čitelným písmem, `test_hud_sizes.gd` všechny velikosti částí HUDu, `test_interface_scale.gd` měřítko a náhled.

- Rozměry 1280×720, 1920×1080, 1920×1280 (3:2) a úzké okno 800×900: nic se nepřekrývá, neořezává ani neteče mimo okno.
- Čeština i angličtina, vysoký kontrast i čitelné písmo z Nastavení.
- Snímky: `godot --path game --resolution 1920x1080 -s tools/ui_tour.gd -- <složka>`, `menu_shots.gd`, `pause_shots.gd`.
