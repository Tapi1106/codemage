# Audit modelů

Kontrola všech modelů z `game/assets/models/`. U každého se posuzuje:

- **uzavřenost** – žádné díry ani jednostranné plochy vidět zvenku, zdola i z první osoby,
- **napojení** – díly na sebe navazují, nic se nevznáší, modulární dílce sedí k sobě i k terénu,
- **povrch** – materiál a textura, žádné hladké jednolité plochy zblízka,
- **tvar** – silueta a detail odpovídají tomu, co model představuje, a to ze všech stran,
- **měřítko** – vůči postavě vysoké 1,75 m,
- **rozmanitost** – varianty se liší tvarem, ne jen barvou,
- **kolize** – odpovídá viditelnému tvaru (ze snímků zkontrolovat nejde, ověřuje se ve hře),
- **zblízka i zdálky** – model obstojí z 2 m i jako silueta v dálce.

## Jak vznikají snímky

```powershell
$godot = "$env:LOCALAPPDATA\Programs\Godot\Godot_v4.7.2-stable_win64_console.exe"
$shots = "$env:USERPROFILE\codemage_models\before"
& $godot --path game --resolution 640x360 -s tools/model_sheets.gd -- $shots all              # všechny
& $godot --path game --resolution 640x360 -s tools/model_sheets.gd -- $shots smithy,sailboat  # vybrané
py -3.12 tools/art/model_sheets.py $shots --out "${shots}_sheets"                               # listy
py -3.12 tools/art/model_sheets.py --contact $shots --out "$env:USERPROFILE\codemage_models\contact\c.jpg"  # přehledové archy
py -3.12 tools/art/model_sheets.py --before $shots --after <po> --out docs/model_audit        # před a po
```

List má šest pohledů: zepředu (+Z, s kvádrem postavy), zprava, zezadu, zleva, zespodu a z první osoby (oči 1,6 m, FOV 72°).
Materiál je z `Visual.model()` jako ve hře, bez průhledu kolem hráče. Obloha je záměrně modrá, ambientní světlo silnější než ve hře, mlha vypnutá.
Mosty, mola, lodě a díly visící pod počátkem mají zem posunutou pod sebe; ostatním zůstávají základy pod zemí.
Spodní pohled je podle modelu pod převisem, zespodu bez země (drobnosti a vodní díly), nebo od paty vzhůru.
Poznámka *rub zdola: a/b* znamená, že z *b* bodů ve výšce očí s něčím nad hlavou jich *a* vidí nejdřív rub plochy, tedy díru.

Sloupec *Snímek* odkazuje na list „před a po“, který vznikne až po úpravách.

## Domy (33)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `house_shingle_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Malý kvádr; zadní stěna úplně holá, boky jen s trámy, krytina jako čtyři rovné pruhy. *(rub zdola: 376/495)* | – | – | [list](model_audit/house_shingle_0.jpg) |
| `house_shingle_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Malý kvádr; zadní stěna úplně holá, boky jen s trámy, krytina jako čtyři rovné pruhy. Vikýř vpředu je osamělá krabička. *(rub zdola: 384/505)* | – | – | [list](model_audit/house_shingle_1.jpg) |
| `house_thatch_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Došky jako tři ploché desky s ostrými hranami; zadní stěna holá, boky bez oken. *(rub zdola: 578/662)* | – | – | [list](model_audit/house_thatch_0.jpg) |
| `house_thatch_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Došky jako tři ploché desky s ostrými hranami; zadní stěna holá, boky bez oken. Liší se od varianty 0 hlavně prohozenými dveřmi a oknem. *(rub zdola: 569/652)* | – | – | [list](model_audit/house_thatch_1.jpg) |
| `khouse_river_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Štít do ulice; zadní stěna holá bez oken a dveří, po stranách jen malá okénka. Tvarově shodný s rural, liší se barvou. *(rub zdola: 255/399)* | – | – | [list](model_audit/khouse_river_0.jpg) |
| `khouse_river_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Prostý kvádr se sedlovou střechou, zezadu hladká plocha bez oken, komín tyčka. Tvarově shodný s rural, liší se barvou. *(rub zdola: 355/435)* | – | – | [list](model_audit/khouse_river_1.jpg) |
| `khouse_river_2` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vikýře jen vpředu; zadní stěna holá, komín bez hlavice. Tvarově shodný s rural, liší se barvou. *(rub zdola: 334/438)* | – | – | [list](model_audit/khouse_river_2.jpg) |
| `khouse_river_3` | Střecha je jen horní plocha, zpod přesahu je průhledná. Přízemí s podloubím jen vpředu, zezadu a z boků hladký kvádr. Tvarově shodný s rural, liší se barvou. *(rub zdola: 295/400)* | – | – | [list](model_audit/khouse_river_3.jpg) |
| `khouse_river_4` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vysoký úzký dům s nárožní věžičkou; vzadu holá stěna přes všechna patra, působí jako hranol. Tvarově shodný s rural, liší se barvou. *(rub zdola: 247/332)* | – | – | [list](model_audit/khouse_river_4.jpg) |
| `khouse_river_5` | Střecha je jen horní plocha, zpod přesahu je průhledná. Nárožní věžička jako přilepený hranol; zadní stěna holá, okna z boků jen tmavé obdélníky. Tvarově shodný s rural, liší se barvou. *(rub zdola: 288/337)* | – | – | [list](model_audit/khouse_river_5.jpg) |
| `khouse_rural_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Štít do ulice; zadní stěna holá bez oken a dveří, po stranách jen malá okénka. Došky jsou jen rovné desky. *(rub zdola: 255/399)* | – | – | [list](model_audit/khouse_rural_0.jpg) |
| `khouse_rural_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Prostý kvádr se sedlovou střechou, zezadu hladká plocha bez oken, komín tyčka. Došky jsou jen rovné desky. *(rub zdola: 317/401)* | – | – | [list](model_audit/khouse_rural_1.jpg) |
| `khouse_rural_2` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vikýře jen vpředu; zadní stěna holá, komín bez hlavice. Došky jsou jen rovné desky. *(rub zdola: 330/438)* | – | – | [list](model_audit/khouse_rural_2.jpg) |
| `khouse_rural_3` | Střecha je jen horní plocha, zpod přesahu je průhledná. Přízemí s podloubím jen vpředu, zezadu a z boků hladký kvádr. Došky jsou jen rovné desky. *(rub zdola: 292/400)* | – | – | [list](model_audit/khouse_rural_3.jpg) |
| `khouse_rural_4` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vysoký úzký dům s nárožní věžičkou; vzadu holá stěna přes všechna patra, působí jako hranol. Došky jsou jen rovné desky. *(rub zdola: 247/332)* | – | – | [list](model_audit/khouse_rural_4.jpg) |
| `khouse_rural_5` | Střecha je jen horní plocha, zpod přesahu je průhledná. Nárožní věžička jako přilepený hranol; zadní stěna holá, okna z boků jen tmavé obdélníky. Došky jsou jen rovné desky. *(rub zdola: 285/337)* | – | – | [list](model_audit/khouse_rural_5.jpg) |
| `khouse_slate_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Štít do ulice; zadní stěna holá bez oken a dveří, po stranách jen malá okénka. Stěny bez členění (jen okna a římsy), z dálky jednolitý blok. *(rub zdola: 184/266)* | – | – | [list](model_audit/khouse_slate_0.jpg) |
| `khouse_slate_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Prostý kvádr se sedlovou střechou, zezadu hladká plocha bez oken, komín tyčka. Stěny bez členění (jen okna a římsy), z dálky jednolitý blok. *(rub zdola: 330/374)* | – | – | [list](model_audit/khouse_slate_1.jpg) |
| `khouse_slate_2` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vikýře jen vpředu; zadní stěna holá, komín bez hlavice. Stěny bez členění (jen okna a římsy), z dálky jednolitý blok. *(rub zdola: 296/340)* | – | – | [list](model_audit/khouse_slate_2.jpg) |
| `khouse_slate_3` | Střecha je jen horní plocha, zpod přesahu je průhledná. Přízemí s podloubím jen vpředu, zezadu a z boků hladký kvádr. Stěny bez členění (jen okna a římsy), z dálky jednolitý blok. *(rub zdola: 222/266)* | – | – | [list](model_audit/khouse_slate_3.jpg) |
| `khouse_slate_4` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vysoký úzký dům s nárožní věžičkou; vzadu holá stěna přes všechna patra, působí jako hranol. Stěny bez členění (jen okna a římsy), z dálky jednolitý blok. *(rub zdola: 210/252)* | – | – | [list](model_audit/khouse_slate_4.jpg) |
| `khouse_slate_5` | Střecha je jen horní plocha, zpod přesahu je průhledná. Nárožní věžička jako přilepený hranol; zadní stěna holá, okna z boků jen tmavé obdélníky. Stěny bez členění (jen okna a římsy), z dálky jednolitý blok. *(rub zdola: 272/310)* | – | – | [list](model_audit/khouse_slate_5.jpg) |
| `khouse_white_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Štít do ulice; zadní stěna holá bez oken a dveří, po stranách jen malá okénka. Bílé stěny přesvícené, detail splývá; stupňovitý štít z kostiček. *(rub zdola: 325/406)* | – | – | [list](model_audit/khouse_white_0.jpg) |
| `khouse_white_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Prostý kvádr se sedlovou střechou, zezadu hladká plocha bez oken, komín tyčka. Bílé stěny přesvícené, detail splývá; stupňovitý štít z kostiček. *(rub zdola: 396/440)* | – | – | [list](model_audit/khouse_white_1.jpg) |
| `khouse_white_2` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vikýře jen vpředu; zadní stěna holá, komín bez hlavice. Bílé stěny přesvícené, detail splývá; stupňovitý štít z kostiček. *(rub zdola: 400/444)* | – | – | [list](model_audit/khouse_white_2.jpg) |
| `khouse_white_3` | Střecha je jen horní plocha, zpod přesahu je průhledná. Přízemí s podloubím jen vpředu, zezadu a z boků hladký kvádr. Bílé stěny přesvícené, detail splývá; stupňovitý štít z kostiček. *(rub zdola: 362/406)* | – | – | [list](model_audit/khouse_white_3.jpg) |
| `khouse_white_4` | Střecha je jen horní plocha, zpod přesahu je průhledná. Vysoký úzký dům s nárožní věžičkou; vzadu holá stěna přes všechna patra, působí jako hranol. Bílé stěny přesvícené, detail splývá; stupňovitý štít z kostiček. *(rub zdola: 296/337)* | – | – | [list](model_audit/khouse_white_4.jpg) |
| `khouse_white_5` | Střecha je jen horní plocha, zpod přesahu je průhledná. Nárožní věžička jako přilepený hranol; zadní stěna holá, okna z boků jen tmavé obdélníky. Bílé stěny přesvícené, detail splývá; stupňovitý štít z kostiček. *(rub zdola: 302/340)* | – | – | [list](model_audit/khouse_white_5.jpg) |
| `tavern` | Střecha je jen horní plocha, zpod přesahu je průhledná. Stejná hmota jako house_shingle; vývěsní štít a sudy jsou jediná odlišnost, zadní stěna holá. *(rub zdola: 286/358)* | – | – | [list](model_audit/tavern.jpg) |
| `town_house_0` | Střecha je jen horní plocha, zpod přesahu je průhledná. Tenké desky střechy (červená střecha s vikýřem), mezi deskou a štítem je při pohledu zdola mezera; zadní stěna holá, boky bez oken. *(rub zdola: 378/468)* | – | – | [list](model_audit/town_house_0.jpg) |
| `town_house_1` | Střecha je jen horní plocha, zpod přesahu je průhledná. Tenké desky střechy (břidlice bez vikýře), mezi deskou a štítem je při pohledu zdola mezera; zadní stěna holá, boky bez oken. *(rub zdola: 346/468)* | – | – | [list](model_audit/town_house_1.jpg) |
| `town_house_2` | Střecha je jen horní plocha, zpod přesahu je průhledná. Tenké desky střechy (červená s vikýřem), mezi deskou a štítem je při pohledu zdola mezera; zadní stěna holá, boky bez oken. Prakticky stejný jako town_house_0. *(rub zdola: 346/468)* | – | – | [list](model_audit/town_house_2.jpg) |
| `town_house_3` | Střecha je jen horní plocha, zpod přesahu je průhledná. Tenké desky střechy (břidlice bez vikýře), mezi deskou a štítem je při pohledu zdola mezera; zadní stěna holá, boky bez oken. Prakticky stejný jako town_house_1. *(rub zdola: 378/499)* | – | – | [list](model_audit/town_house_3.jpg) |

## Velké stavby (48)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `barn` | Červený kvádr, vrata jen nakreslená s křížem; střecha zdola průhledná, boky a záda bez detailu. *(rub zdola: 429/474)* | – | – | [list](model_audit/barn.jpg) |
| `castle_wall` | Úzký dílec z kostek, koruna zespodu otevřená; při napojení do řady se opakuje stejný vzor. *(rub zdola: 5/5)* | – | – | [list](model_audit/castle_wall.jpg) |
| `castle_wall_river` | Úzký vysoký dílec; koruna a cimbuří zespodu otevřené, kameny jen jako vystupující dlaždice, boky (napojení) hladké. *(rub zdola: 124/124)* | – | – | [list](model_audit/castle_wall_river.jpg) |
| `castle_wall_rural` | Úzký vysoký dílec; koruna a cimbuří zespodu otevřené, kameny jen jako vystupující dlaždice, boky (napojení) hladké. *(rub zdola: 124/124)* | – | – | [list](model_audit/castle_wall_rural.jpg) |
| `castle_wall_slate` | Úzký vysoký dílec; koruna a cimbuří zespodu otevřené, kameny jen jako vystupující dlaždice, boky (napojení) hladké. *(rub zdola: 124/124)* | – | – | [list](model_audit/castle_wall_slate.jpg) |
| `castle_wall_white` | Úzký vysoký dílec; koruna a cimbuří zespodu otevřené, kameny jen jako vystupující dlaždice, boky (napojení) hladké. *(rub zdola: 124/124)* | – | – | [list](model_audit/castle_wall_white.jpg) |
| `cathedral_river` | Zblízka (1. osoba) je průčelí hladká stěna s tmavým obdélníkem místo portálu; okna jsou ploché nálepky; na průčelí podivný červený útržek. Podhled části říms chybí. *(rub zdola: 55/74)* | – | – | [list](model_audit/cathedral_river.jpg) |
| `cathedral_slate` | Zblízka (1. osoba) je průčelí hladká stěna s tmavým obdélníkem místo portálu; okna jsou ploché nálepky; na průčelí podivný červený útržek. Podhled části říms chybí. *(rub zdola: 53/72)* | – | – | [list](model_audit/cathedral_slate.jpg) |
| `cathedral_white` | Zblízka (1. osoba) je průčelí hladká stěna s tmavým obdélníkem místo portálu; okna jsou ploché nálepky; na průčelí podivný červený útržek. Podhled části říms chybí. *(rub zdola: 53/72)* | – | – | [list](model_audit/cathedral_white.jpg) |
| `far_castle_0` | Kulisa: kopec jako komolý kužel, věže hranoly. Zblízka velmi hrubé, zdálky přijatelné. | – | – | [list](model_audit/far_castle_0.jpg) |
| `far_castle_1` | Kulisa: kopec jako komolý kužel, věže hranoly. Zblízka velmi hrubé, zdálky přijatelné. | – | – | [list](model_audit/far_castle_1.jpg) |
| `fountain_river` | Dva osmiboké talíře a sloupek; bez vody v dolní nádrži (bílá plná deska), bez výzdoby. | – | – | [list](model_audit/fountain_river.jpg) |
| `fountain_rural` | Dva osmiboké talíře a sloupek; bez vody v dolní nádrži (bílá plná deska), bez výzdoby. | – | – | [list](model_audit/fountain_rural.jpg) |
| `fountain_slate` | Dva osmiboké talíře a sloupek; bez vody v dolní nádrži (bílá plná deska), bez výzdoby. | – | – | [list](model_audit/fountain_slate.jpg) |
| `fountain_white` | Dva osmiboké talíře a sloupek; bez vody v dolní nádrži (bílá plná deska), bez výzdoby. | – | – | [list](model_audit/fountain_white.jpg) |
| `gate` | Průjezd bez stropu (zdola vidět obloha), mříž z tyček; boky hladké. *(rub zdola: 576/666)* | – | – | [list](model_audit/gate.jpg) |
| `gate_open` | Stejné jako gate bez mříže: průjezd bez stropu. *(rub zdola: 584/674)* | – | – | [list](model_audit/gate_open.jpg) |
| `gatehouse_river` | Průjezd nemá strop – při průchodu je vidět obloha; mříž visí bez drážky, boky a záda holé. Stříšky věží jsou krabičky. *(rub zdola: 757/845)* | – | – | [list](model_audit/gatehouse_river.jpg) |
| `gatehouse_rural` | Průjezd nemá strop – při průchodu je vidět obloha; mříž visí bez drážky, boky a záda holé. Stříšky věží jsou krabičky. *(rub zdola: 757/845)* | – | – | [list](model_audit/gatehouse_rural.jpg) |
| `gatehouse_slate` | Průjezd nemá strop – při průchodu je vidět obloha; mříž visí bez drážky, boky a záda holé. Cimbuří místo stříšek. *(rub zdola: 557/585)* | – | – | [list](model_audit/gatehouse_slate.jpg) |
| `gatehouse_white` | Průjezd nemá strop – při průchodu je vidět obloha; mříž visí bez drážky, boky a záda holé. Stříšky věží jsou krabičky. *(rub zdola: 757/845)* | – | – | [list](model_audit/gatehouse_white.jpg) |
| `grand_castle_river` | Zdálky čitelný; zblízka obrovské hladké plochy, brána je jen tmavý obdélník, okna tečky. Spodní plochy ochozu chybí. *(rub zdola: 30/30)* | – | – | [list](model_audit/grand_castle_river.jpg) |
| `grand_castle_slate` | Zdálky čitelný; zblízka obrovské hladké plochy, brána je jen tmavý obdélník, okna tečky. Spodní plochy ochozu chybí. *(rub zdola: 30/30)* | – | – | [list](model_audit/grand_castle_slate.jpg) |
| `grand_castle_white` | Zdálky čitelný; zblízka obrovské hladké plochy, brána je jen tmavý obdélník, okna tečky. Spodní plochy ochozu chybí. *(rub zdola: 30/30)* | – | – | [list](model_audit/grand_castle_white.jpg) |
| `keep` | Kvádr se čtyřmi hranoly v rozích; boky a záda bez oken a dveří, střecha prostřední části je holá deska. Velmi chudý. *(rub zdola: 44/44)* | – | – | [list](model_audit/keep.jpg) |
| `low_wall` | Hladký bílý kvádr s nakreslenými cihlami, bez koruny a kamenů; bez dna. | – | – | [list](model_audit/low_wall.jpg) |
| `pillar` | Hladký sloup; hlavice nemá spodní plochu – zdola je díra. *(rub zdola: 1097/1097)* | – | – | [list](model_audit/pillar.jpg) |
| `retaining_wall` | Kamenný dílec sahá celý pod počátek (na snímku zem posunuta); spáry a stíny kamenů tvoří zubaté artefakty. Žádný skript ho přímo nestaví. | – | – | [list](model_audit/retaining_wall.jpg) |
| `royal_castle_0` | Zepředu bohatý, z boků a zezadu hladké tmavé stěny bez oken; brána je plochá mříž na dveřích. Místy chybí spodky říms. *(rub zdola: 71/90)* | – | – | [list](model_audit/royal_castle_0.jpg) |
| `royal_castle_1` | Zepředu bohatý, z boků a zezadu hladké tmavé stěny bez oken; brána je plochá mříž na dveřích. Místy chybí spodky říms. *(rub zdola: 90/109)* | – | – | [list](model_audit/royal_castle_1.jpg) |
| `royal_castle_2` | Zepředu bohatý, z boků a zezadu hladké tmavé stěny bez oken; brána je plochá mříž na dveřích. Místy chybí spodky říms. *(rub zdola: 102/121)* | – | – | [list](model_audit/royal_castle_2.jpg) |
| `statue_river` | Panáček z kvádrů a krychle místo hlavy, ruka a hůl jsou tyčky; na soklu působí jako zástupný model. *(rub zdola: 4/70)* | – | – | [list](model_audit/statue_river.jpg) |
| `statue_rural` | Panáček z kvádrů a krychle místo hlavy, ruka a hůl jsou tyčky; na soklu působí jako zástupný model. *(rub zdola: 4/70)* | – | – | [list](model_audit/statue_rural.jpg) |
| `statue_slate` | Panáček z kvádrů a krychle místo hlavy, ruka a hůl jsou tyčky; na soklu působí jako zástupný model. *(rub zdola: 4/70)* | – | – | [list](model_audit/statue_slate.jpg) |
| `statue_white` | Panáček z kvádrů a krychle místo hlavy, ruka a hůl jsou tyčky; na soklu působí jako zástupný model. *(rub zdola: 4/70)* | – | – | [list](model_audit/statue_white.jpg) |
| `tower` | Hladký mnohostěn bez dveří, pod cimbuřím chybí spodní plocha; cimbuří jsou volné kostky. *(rub zdola: 132/132)* | – | – | [list](model_audit/tower.jpg) |
| `tower_river` | Hladký mnohostěn, okna jsou černé čárky, bez dveří; spodní plocha ochozu chybí (díra pod cimbuřím). *(rub zdola: 264/264)* | – | – | [list](model_audit/tower_river.jpg) |
| `tower_rural` | Hladký mnohostěn, okna jsou černé čárky, bez dveří; spodní plocha ochozu chybí (díra pod cimbuřím). *(rub zdola: 264/264)* | – | – | [list](model_audit/tower_rural.jpg) |
| `tower_slate` | Hladký mnohostěn, okna jsou černé čárky, bez dveří; spodní plocha ochozu chybí (díra pod cimbuřím). *(rub zdola: 264/264)* | – | – | [list](model_audit/tower_slate.jpg) |
| `tower_white` | Hladký mnohostěn, okna jsou černé čárky, bez dveří; spodní plocha ochozu chybí (díra pod cimbuřím). *(rub zdola: 264/264)* | – | – | [list](model_audit/tower_white.jpg) |
| `town_church` | Střecha lodi je tenké lamely se spárami, zdola průhledná; štíty nenavazují na střechu, z boku jednolitá stěna, okna nálepky. *(rub zdola: 289/329)* | – | – | [list](model_audit/town_church.jpg) |
| `town_hall_river` | Podloubí a římsy bez spodní plochy, střecha zpod přesahu průhledná; boky a záda hladké bez oken, věž je kvádr s jehlanem. *(rub zdola: 293/297)* | – | – | [list](model_audit/town_hall_river.jpg) |
| `town_hall_slate` | Podloubí a římsy bez spodní plochy, střecha zpod přesahu průhledná; boky a záda hladké bez oken, věž je kvádr s jehlanem. *(rub zdola: 293/297)* | – | – | [list](model_audit/town_hall_slate.jpg) |
| `town_hall_white` | Podloubí a římsy bez spodní plochy, střecha zpod přesahu průhledná; boky a záda hladké bez oken, věž je kvádr s jehlanem. *(rub zdola: 293/297)* | – | – | [list](model_audit/town_hall_white.jpg) |
| `travel_arch` | Oblouk z hranolů, spoje v rozích se lámou; žluté pruhy jsou nálepky. Drobné chybějící plochy zdola. *(rub zdola: 8/638)* | – | – | [list](model_audit/travel_arch.jpg) |
| `trial_portal` | Stejná kostra jako travel_arch, plochý osmiúhelník na zemi; uvnitř nic, drobné chybějící plochy. *(rub zdola: 4/256)* | – | – | [list](model_audit/trial_portal.jpg) |
| `watermill` | Průčelí bez dveří a oken, kolo nemá obruč (jen paprsky s volnými lopatkami); střecha zdola průhledná. *(rub zdola: 361/452)* | – | – | [list](model_audit/watermill.jpg) |
| `windmill` | Plachty lopatek jsou vidět jen zezadu, zepředu zbudou holé tyče; hmota je komolý kužel bez oken; dveře nálepka. *(rub zdola: 3/74)* | – | – | [list](model_audit/windmill.jpg) |

## Řemesla a trh (16)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `barrel` | Osmiboký válec s obručemi; bez dna (na zemi nevadí), bez prken. | – | – | [list](model_audit/barrel.jpg) |
| `cart` | Kola jsou ploché osmiúhelníky bez loukotí a tloušťky obruče, náklad jedna žlutá krychle, korba bez dna zdola. | – | – | [list](model_audit/cart.jpg) |
| `crate` | Krychle s diagonálou jen na jedné straně, ostatní stěny hladké; bez dna. | – | – | [list](model_audit/crate.jpg) |
| `crop_veg` | Devět stejných mnohostěnů v mřížce, bez hlíny a listů. | – | – | [list](model_audit/crop_veg.jpg) |
| `crop_vine` | Čtyři stejné koule na rámu; z čela jen úzký proužek. | – | – | [list](model_audit/crop_vine.jpg) |
| `crop_wheat` | Žluté hranoly v mřížce, bez klasů; působí jako kolíky. | – | – | [list](model_audit/crop_wheat.jpg) |
| `flowerbed` | Hnědá deska s koulemi na tyčkách, bez listů. | – | – | [list](model_audit/flowerbed.jpg) |
| `forge_chimney` | Kvádr s menším kvádrem; spodky říms chybí, otvor výhně je nálepka. *(rub zdola: 276/276)* | – | – | [list](model_audit/forge_chimney.jpg) |
| `haystack` | Jeden mnohostěn – vypadá jako žlutý kámen, ne kupka sena. | – | – | [list](model_audit/haystack.jpg) |
| `market_stall_0` | Plachta (žlutá) je rovná deska bez průhybu a okraje; zboží jsou barevné kostičky. Varianty se liší jen barvou. | – | – | [list](model_audit/market_stall_0.jpg) |
| `market_stall_1` | Plachta (modrá) je rovná deska bez průhybu a okraje; zboží jsou barevné kostičky. Varianty se liší jen barvou. | – | – | [list](model_audit/market_stall_1.jpg) |
| `market_stall_2` | Plachta (zelená) je rovná deska bez průhybu a okraje; zboží jsou barevné kostičky. Varianty se liší jen barvou. | – | – | [list](model_audit/market_stall_2.jpg) |
| `notice_board` | Čitelný zepředu; záda holá tmavá deska, stříška je jen lať a zdola chybí plochy. *(rub zdola: 1255/1255)* | – | – | [list](model_audit/notice_board.jpg) |
| `smithy` | Průhledná stříška: střecha kovárny je zdola skoro celá neviditelná (jen okraje lamel). Výheň, kovadlina a sud jsou holé kvádry. *(rub zdola: 1374/1534)* | – | – | [list](model_audit/smithy.jpg) |
| `well` | Stříška jsou dvě tenké desky zdola průhledné, z boku jen dvě latě bez štítů; okov visí bez lana, studna nemá otvor s vodou. *(rub zdola: 1216/1462)* | – | – | [list](model_audit/well.jpg) |
| `woodpile` | Tři kulatiny se stejnou chybou jako log: jeden konec je otevřený (chybí čelo). | – | – | [list](model_audit/woodpile.jpg) |

## Lodě, přístavy a mosty (17)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `bridge` | Starý dílec: dvě vysoké tyče, prkna bez spodní plochy, zábradlí jen tyčky. *(rub zdola: 1320/1320)* | – | – | [list](model_audit/bridge.jpg) |
| `bridge_deck` | Jen prkna bez trámů a spodní plochy – zdola (plavání) průhledné. | – | – | [list](model_audit/bridge_deck.jpg) |
| `bridge_draw` | Dobře čitelný; řetězy jsou ploché články, chybí brána a kladky, na které by vedly. | – | – | [list](model_audit/bridge_draw.jpg) |
| `bridge_log` | Tři hranaté kulatiny bez zábradlí a podpěr; bez kůry, čela stejná. | – | – | [list](model_audit/bridge_log.jpg) |
| `bridge_plank` | Solidní; zábradlí jen na jedné straně, trámy bez spojů s pilíři. | – | – | [list](model_audit/bridge_plank.jpg) |
| `bridge_plank_pier` | Dva holé kůly bez vzpěr a hlavice. | – | – | [list](model_audit/bridge_plank_pier.jpg) |
| `bridge_rail` | Tyč s příčkami, velmi tenké; z čela téměř zmizí. *(rub zdola: 1216/1216)* | – | – | [list](model_audit/bridge_rail.jpg) |
| `bridge_stone` | Klenba a parapet dobré; čelní řezy jsou hladké plochy (vidět jen při špatném napojení). | – | – | [list](model_audit/bridge_stone.jpg) |
| `bridge_stone_end` | Hladký kvádr z čela, kameny jen zezadu; bez křídel do břehu. | – | – | [list](model_audit/bridge_stone_end.jpg) |
| `bridge_stone_pier` | Tenká vysoká deska, z boku působí jako list papíru; bez ledolamu. | – | – | [list](model_audit/bridge_stone_pier.jpg) |
| `bridge_wood` | Solidní; prkna a zábradlí jednobarevné, sloupky zábradlí nezapuštěné. | – | – | [list](model_audit/bridge_wood.jpg) |
| `bridge_wood_end` | Hladký kvádr se třemi špalíky; nenavazuje na terén křídly. | – | – | [list](model_audit/bridge_wood_end.jpg) |
| `bridge_wood_pier` | Tři tenké kůly s vzpěrami jen nahoře; z boku jediná tyč. | – | – | [list](model_audit/bridge_wood_pier.jpg) |
| `ford_stones` | Devět téměř stejných osmiúhelníků v pravidelné mřížce – vypadá jako dlažba, ne brod. | – | – | [list](model_audit/ford_stones.jpg) |
| `pier` | Dva kůly vpředu nebo vzadu chybí – paluba je na jedné straně bez podpory; prkna nemají spodní plochu. *(rub zdola: 1370/1370)* | – | – | [list](model_audit/pier.jpg) |
| `riverboat` | Levý bok trupu neviditelný (obrácené vinutí jedné strany), zdola jen rám – loď je děravá. | – | – | [list](model_audit/riverboat.jpg) |
| `sailboat` | Trup je z jedné strany neviditelný (obrácené vinutí), loď vypadá jako prkno s krabicí; plachta plochý obdélník bez ráhna. | – | – | [list](model_audit/sailboat.jpg) |

## Příroda (22)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `autumn_tree_0` | Stejný tvar jako listnáč, jen oranžová nebo žlutá; odvrácená strana téměř černá. | – | – | [list](model_audit/autumn_tree_0.jpg) |
| `autumn_tree_1` | Stejný tvar jako listnáč, jen oranžová nebo žlutá; odvrácená strana téměř černá. | – | – | [list](model_audit/autumn_tree_1.jpg) |
| `autumn_tree_2` | Stejný tvar jako listnáč, jen oranžová nebo žlutá; odvrácená strana téměř černá. | – | – | [list](model_audit/autumn_tree_2.jpg) |
| `bush` | Jediný mnohostěn, spodek se zužuje – vypadá jako kámen natřený zeleně. | – | – | [list](model_audit/bush.jpg) |
| `conifer_0` | Tři kužely bez spodní plochy – zdola je koruna průhledná (zůstane jen protější plášť). *(rub zdola: 108/108)* | – | – | [list](model_audit/conifer_0.jpg) |
| `conifer_1` | Tři kužely bez spodní plochy – zdola je koruna průhledná (zůstane jen protější plášť). *(rub zdola: 108/108)* | – | – | [list](model_audit/conifer_1.jpg) |
| `conifer_2` | Tři kužely bez spodní plochy – zdola je koruna průhledná (zůstane jen protější plášť). *(rub zdola: 108/108)* | – | – | [list](model_audit/conifer_2.jpg) |
| `far_hills_0` | Pás nízkých mnohostěnů s jehlany stromků; zblízka stromky zčásti visí nad svahem. *(rub zdola: 2/2)* | – | – | [list](model_audit/far_hills_0.jpg) |
| `far_hills_1` | Pás nízkých mnohostěnů s jehlany stromků; zblízka stromky zčásti visí nad svahem. *(rub zdola: 2/2)* | – | – | [list](model_audit/far_hills_1.jpg) |
| `far_mountain_0` | Řada pěti stejných jehlanů s bílou špičkou; zuby v řadě, z boku jen jedna placka. | – | – | [list](model_audit/far_mountain_0.jpg) |
| `far_mountain_1` | Řada pěti stejných jehlanů s bílou špičkou; zuby v řadě, z boku jen jedna placka. | – | – | [list](model_audit/far_mountain_1.jpg) |
| `far_mountain_2` | Řada pěti stejných jehlanů s bílou špičkou; zuby v řadě, z boku jen jedna placka. | – | – | [list](model_audit/far_mountain_2.jpg) |
| `hedge` | Zelený kvádr se třemi koulemi nahoře; boky úplně hladké. | – | – | [list](model_audit/hedge.jpg) |
| `log` | Šestiboký hranol; jeden konec nemá čelo (je vidět dovnitř), bez kůry a suků. | – | – | [list](model_audit/log.jpg) |
| `mountain_cairn` | Čtyři komolé šestiboké stupně – věžička z dortu, ne hromada kamenů; bez dna. | – | – | [list](model_audit/mountain_cairn.jpg) |
| `orchard_tree_0` | Koule na tyčce s jablky nalepenými na povrchu; bez větví. | – | – | [list](model_audit/orchard_tree_0.jpg) |
| `orchard_tree_1` | Koule na tyčce s hruškami nalepenými na povrchu; bez větví. | – | – | [list](model_audit/orchard_tree_1.jpg) |
| `rock` | Jeden pravidelný mnohostěn; souměrný, fialový nádech. | – | – | [list](model_audit/rock.jpg) |
| `rock_big` | Zvětšený rock, stejný tvar. | – | – | [list](model_audit/rock_big.jpg) |
| `tree_0` | Rovný kmen bez větví a jedna až dvě koule koruny; varianty se liší hlavně barvou. | – | – | [list](model_audit/tree_0.jpg) |
| `tree_1` | Rovný kmen bez větví a jedna až dvě koule koruny; varianty se liší hlavně barvou. | – | – | [list](model_audit/tree_1.jpg) |
| `tree_2` | Rovný kmen bez větví a jedna až dvě koule koruny; varianty se liší hlavně barvou. | – | – | [list](model_audit/tree_2.jpg) |

## Podzemí (12)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `altar_self` | Stupně, stůl, kniha a svíce – přijatelné; boky hladké, krystal se vznáší, bez dna. | – | – | [list](model_audit/altar_self.jpg) |
| `chains` | Řada volných čtverečků bez ok, nedrží se na ničem. *(rub zdola: 432/432)* | – | – | [list](model_audit/chains.jpg) |
| `cobweb` | Celá visí pod počátkem (y −0,76 až 0), ale mapa ji klade na úroveň podlahy – ve hře je zřejmě pod zemí; pavučina jsou silné tyčky. | – | – | [list](model_audit/cobweb.jpg) |
| `crystal_0` | Ostré jehlany na mnohostěnu; čitelné, varianty se liší barvou a sklonem. | – | – | [list](model_audit/crystal_0.jpg) |
| `crystal_1` | Ostré jehlany na mnohostěnu; čitelné, varianty se liší barvou a sklonem. | – | – | [list](model_audit/crystal_1.jpg) |
| `crystal_2` | Ostré jehlany na mnohostěnu; čitelné, varianty se liší barvou a sklonem. | – | – | [list](model_audit/crystal_2.jpg) |
| `dungeon_pillar` | Hladký sloup se zelenou kostkou; spodek hlavice chybí. *(rub zdola: 1028/1028)* | – | – | [list](model_audit/dungeon_pillar.jpg) |
| `dungeon_wall` | Hladký kvádr se čtyřmi nálepkami cihel jen zepředu; boky a záda bez detailu, téměř černé. | – | – | [list](model_audit/dungeon_wall.jpg) |
| `rune_stone_0` | Obyčejný kvádr s nakreslenou runou jen zepředu; boky a záda holé, bez dna. | – | – | [list](model_audit/rune_stone_0.jpg) |
| `rune_stone_1` | Obyčejný kvádr s nakreslenou runou jen zepředu; boky a záda holé, bez dna. | – | – | [list](model_audit/rune_stone_1.jpg) |
| `rune_stone_2` | Obyčejný kvádr s nakreslenou runou jen zepředu; boky a záda holé, bez dna. | – | – | [list](model_audit/rune_stone_2.jpg) |
| `sarcophagus` | Dva kvádry a modrý obdélník; bez reliéfu, víko bez hran; bez dna. | – | – | [list](model_audit/sarcophagus.jpg) |

## Truhly a drobnosti (24)

| Model | Stav před | Co se změnilo | Stav po | Snímek |
|---|---|---|---|---|
| `banner_0` | Praporec je plochý obdélník s kostkou místo znaku, z boku mizí; bez ráhna, spodní hrana otevřená. *(rub zdola: 60/60)* | – | – | [list](model_audit/banner_0.jpg) |
| `banner_1` | Praporec je plochý obdélník s kostkou místo znaku, z boku mizí; bez ráhna, spodní hrana otevřená. *(rub zdola: 60/60)* | – | – | [list](model_audit/banner_1.jpg) |
| `banner_2` | Praporec je plochý obdélník s kostkou místo znaku, z boku mizí; bez ráhna, spodní hrana otevřená. *(rub zdola: 60/60)* | – | – | [list](model_audit/banner_2.jpg) |
| `bench` | Sedák, opěradlo a dvě nohy; bez hran a područek, jinak v pořádku. | – | – | [list](model_audit/bench.jpg) |
| `chest_boss` | Spodní díl truhly (bossova), víko se přidává zvlášť; hladké desky, od ostatních se liší jen barvou. | – | – | [list](model_audit/chest_boss.jpg) |
| `chest_boss_lid` | Víko (bossova): tři naskládané desky, hranaté; samostatný díl pro pant. | – | – | [list](model_audit/chest_boss_lid.jpg) |
| `chest_boss_open` | Otevřená truhla (bossova): prázdný vnitřek, víko se opírá bez pantů; tvar shodný s ostatními. | – | – | [list](model_audit/chest_boss_open.jpg) |
| `chest_cursed` | Spodní díl truhly (prokletá), víko se přidává zvlášť; hladké desky, od ostatních se liší jen barvou. | – | – | [list](model_audit/chest_cursed.jpg) |
| `chest_cursed_lid` | Víko (prokletá): tři naskládané desky, hranaté; samostatný díl pro pant. | – | – | [list](model_audit/chest_cursed_lid.jpg) |
| `chest_cursed_open` | Otevřená truhla (prokletá): prázdný vnitřek, víko se opírá bez pantů; tvar shodný s ostatními. | – | – | [list](model_audit/chest_cursed_open.jpg) |
| `chest_gold` | Spodní díl truhly (zlatá), víko se přidává zvlášť; hladké desky, od ostatních se liší jen barvou. | – | – | [list](model_audit/chest_gold.jpg) |
| `chest_gold_lid` | Víko (zlatá): tři naskládané desky, hranaté; samostatný díl pro pant. | – | – | [list](model_audit/chest_gold_lid.jpg) |
| `chest_gold_open` | Otevřená truhla (zlatá): prázdný vnitřek, víko se opírá bez pantů; tvar shodný s ostatními. | – | – | [list](model_audit/chest_gold_open.jpg) |
| `chest_iron` | Spodní díl truhly (železná), víko se přidává zvlášť; hladké desky, od ostatních se liší jen barvou. | – | – | [list](model_audit/chest_iron.jpg) |
| `chest_iron_lid` | Víko (železná): tři naskládané desky, hranaté; samostatný díl pro pant. | – | – | [list](model_audit/chest_iron_lid.jpg) |
| `chest_iron_open` | Otevřená truhla (železná): prázdný vnitřek, víko se opírá bez pantů; tvar shodný s ostatními. | – | – | [list](model_audit/chest_iron_open.jpg) |
| `chest_wood` | Spodní díl truhly (dřevěná), víko se přidává zvlášť; hladké desky, od ostatních se liší jen barvou. | – | – | [list](model_audit/chest_wood.jpg) |
| `chest_wood_lid` | Víko (dřevěná): tři naskládané desky, hranaté; samostatný díl pro pant. | – | – | [list](model_audit/chest_wood_lid.jpg) |
| `chest_wood_open` | Otevřená truhla (dřevěná): prázdný vnitřek, víko se opírá bez pantů; tvar shodný s ostatními. | – | – | [list](model_audit/chest_wood_open.jpg) |
| `city_arcade` | Sloupy, stěna a deska nahoře: deska i vazníky nemají spodní plochu a horní lišta se vznáší nad podpěrami. *(rub zdola: 1077/1161)* | – | – | [list](model_audit/city_arcade.jpg) |
| `fence` | Dva sloupky a dvě příčky; čela sloupků přesahují, po napojení se sloupky zdvojí. | – | – | [list](model_audit/fence.jpg) |
| `lantern_post` | Sloup s ramenem; lucerna je kvádr bez stříšky a dna. *(rub zdola: 512/778)* | – | – | [list](model_audit/lantern_post.jpg) |
| `torch` | Tyč s miskou, bez omotávky; plamen dodává až hra. | – | – | [list](model_audit/torch.jpg) |
| `waystone` | Obelisk s krystalem; runy jen jako tečky zepředu, boky holé. *(rub zdola: 4/4)* | – | – | [list](model_audit/waystone.jpg) |

## Objekty skládané ve skriptech

Nejsou v `assets/models/`, vznikají kódem. *Uzavřené* = má plochy ze všech stran. Cesty jsou v `game/scripts/`.

| Soubor:řádek | Co to je | Zespodu / zezadu |
|---|---|---|
| `world/grid_world.gd:280` | stěny útesu na hraně mapy (`CliffFaces`) | oboustranné (`CULL_DISABLED`); jen svislý pás, bez dna |
| `world/grid_world.gd:333` | svahové stěny útesu u vysokého reliéfu (stejný mesh) | oboustranné |
| `world/grid_world.gd:702` | hladina a dno u břehu | dno jen shora; hladina oboustranná (`river_surface`) |
| `world/grid_world.gd:752` | zem po typech (tráva, cesta, dlažba, prkna…) a hladina | zem jen shora, zdola neviditelná; hladina oboustranná |
| `world/grid_world.gd:877` | trsy trávy (MultiMesh) | oboustranné |
| `world/grid_world.gd:924` | plocha hladiny bez koryta | oboustranná (stejný shader) |
| `world/grid_world.gd:946` | zkosené břehy u vody | jen lícem do vody, zezadu neviditelné |
| `world/grid_world.gd:970` | květy na louce (ploché čtverce) | jen shora |
| `world/world_terrain.gd:329` | hrubý terén dálky | jen shora (blíž než 60 m se nekreslí) |
| `world/world_terrain.gd:382` | dálkové jehličnany (dva kužele bez kmene) | bez podstavy, zdola otevřené |
| `world/region_backdrop.gd:52` | krajina za okrajem mapy | jen shora |
| `world/region_backdrop.gd:134` | záložní rovina pod krajinou (`PlaneMesh`) | jen shora |
| `world/sunken_walkway.gd:21` | voda nad ponořeným ochozem (`PlaneMesh`) | jen shora |
| `world/sunken_walkway.gd:38`, `:45`, `:58`, `:65` | deska ochozu, zábradlí, pult, kniha (`BoxMesh`) | uzavřené |
| `world/broken_thing.gd:105`, `:112`, `:122` | zvonice: sloupky, trám, zvon (`Box`/`CylinderMesh`) | uzavřené (zvon má i spodní víko) |
| `world/broken_thing.gd:175`, `:185` | porouchaný most: prkna a zábradlí | uzavřené |
| `world/exploration_seal.gd:100` | světelná lávka (`BoxMesh`) | uzavřená |
| `world/adventure_fight.gd:318` | síň: podlaha, pilíře, zdi, dlaždice (`_block`) | uzavřené |
| `world/adventure_fight.gd:339` | světelná koule (efekt) | uzavřená |
| `world/region_adventure.gd:444` | vodní žlab v lese (`PlaneMesh`) | jen shora |
| `main/game.gd:612` | dominanty u bran: jeřáb, schody, pece, lucerny (`_landmark_beam`) | uzavřené kvádry |
| `enemies/boss.gd:83` | kamenný sokl štítového krystalu | uzavřený |
| `world/wisp_trail.gd:136`, `:155` | pařez a větvičky hnízda | uzavřené |
| `world/wisp_trail.gd:34`, `:55`, `:165` | stopa a záře světlušky (efekt) | stopa plochá, koule uzavřené |
| `world/loot_appearance.gd:115` | vytlačený 3D předmět kořisti z obrázku | uzavřený a oboustranný |
| `autoload/tutorial.gd:319` | kotouč značky výuky | uzavřený |
| `world/chest.gd:236` | jiskry z truhly (efekt) | uzavřené |
| `world/field_site.gd:203` | koule kouzla (efekt) | uzavřená |
| `world/boss_intro.gd:318`, `:336` | kruhy a rázové vlny na zemi (efekt) | ploché |
| `world/ambient_particles.gd:98`, `world/dust_puff.gd:23` | částice (efekt) | ploché čtverce |

Kouzla a bojové efekty (`combat/*.gd`, `enemies/boss.gd` částice) a billboardové sprity nejsou stavby ani předměty a v seznamu nejsou.
`world/bridges.gd` skládá mosty z modelů; jeho hranoly jsou jen kolize.
