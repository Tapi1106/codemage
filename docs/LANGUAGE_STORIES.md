# Příběhy jazyků

Kdo dohraje CodeMage v jednom jazyce a začne v dalším, má hrát jinou hru, ne stejné úkoly s jiným zápisem (D-269). Svět, mapy, souboje a bossové jsou společné. Každý další jazyk má navíc **vlastní cech**, jeho příběh přes všech 17 oblastí a vlastní lidi, kteří v krajině čekají na pomoc. C++ a Python mají příběh původní.

Tady je kostra, podle které se píšou soubory `tools/data/languages/<id>/pribeh_NN.py` (jeden na oblast, volání v `errands.py`). Prozrazuje děj.

## Společná pravidla

- V každé oblasti je 5 až 7 zadavatelů a 12 až 16 kroků. Právě jeden zadavatel je z cechu (`guild=True`) a posouvá velký příběh, ostatní jsou místní s vlastní malou starostí.
- Kapitola cechu má 2 až 4 kroky, otevře se po dokončení předchozí a skončí náznakem, co bude dál. Hráč mezi nimi může být dlouho jinde, proto její text připomene, o co jde. Poslední v oblasti 17 příběh uzavře a hráč za ni dostane památku cechu.
- Místní lidé patří k místu (v horách pastevci a horníci, v bažině převozníci) a jejich příběhy se jazyka dotýkají náladou, ne výkladem. Zhruba třetina z nich na cech narazí: vidí následky toho, co cech řeší.
- Postavy mají jméno, povolání a jeden zvyk, podle kterého je hráč pozná. Žádná není jen „vesničan“.
- Žádný text se neopakuje a nikdo nemluví o tlačítkách ani o kódu tam, kde kód není. Humor ano, školometství ne.
- Hádanka (`riddle`) je krátký program a otázka, co vypíše. Učí totéž co oblast a špatné odpovědi jsou chyby, které lidé opravdu dělají.
- Hlavní úkoly oblastí (`rN_main`) a bossové (`rN_boss`) vyprávějí tutéž cestu z pohledu cechu. Rada, jak bosse porazit, zůstává přesná podle původního textu v `quests.csv` a podle kouzel jazyka.

## Bratrstvo Hlubiny (C)

**O čem to je.** Pod královstvím tiká prastarý stroj, Srdcostroj. Zpomaluje a zem se chvěje. Bratrstvo obchází sedmnáct šachet, každou podle čísla místa, a dává stroj znovu dohromady.

**Tón.** Poctivá práce, zima, železo a suchý humor horníků. Převažují opravy, zamčené bedny, obrana poklopů, golemové.

**Lidé.** Mistryně Ludmila (kovářka, mluví málo, ťuká na všechno kladívkem). Toník Krtek (kluk, který smí do šachty „až za rok“). Zeměměřič Olovnice (všechno měří dvakrát, zapisuje čísla míst do sešitu). Čtrnáctka (strážní stroj v rytířské zbroji, mluví v rozkazech a postupně se učí ptát). Dlužníci (lapkové, kteří si z hlubiny berou paměťové kameny a nikdy je nevracejí).

**Děj.** Oblasti 1 až 5: šachty se najdou, mapa sedí, ale z každé něco chybí. 6: v Propasti ožije Čtrnáctka a tvrdí, že stroj nesmí zastavit ani zrychlit. 7 až 9: Bratrstvo zjistí, že kameny kradou Dlužníci, a že stroj krade místo sebe: co se nevrátí, to v něm začne chybět. 10 až 13: hledání skladů s kameny, v Paměťové kovárně se Dlužníci prozradí, jejich vůdkyně Vilma Dlužná kdysi patřila k Bratrstvu a odešla, když jí šachta vzala bratra. 14: soud, kde Toník svědčí v její prospěch. 15 a 16: společně se učí, jak si od stroje půjčovat a vracet. 17: poslední šachta je pod síní Rady. Čtrnáctka zjistí, že chybějící součást je ona sama. Na hráči je dát dohromady díl, díky kterému zůstat nemusí.

**Památka.** Lampa Hlubiny (helma).

## Putovní divadlo Jiskra (JavaScript)

**O čem to je.** Divadlu ožívají loutky, sotva se rozsvítí. Někdo jim přepisuje hru a lidem v publiku pak chybějí slova. Divadlo jede přes celé království na slavnostní představení před Radou a cestou honí svého neviditelného režiséra.

**Tón.** Rychlý, hlučný, trochu bláznivý, všechno se hýbe a děje najednou. Převažuje hledání rekvizit a uprchlých loutek, hádanky Šeptala, obrana jeviště při představení.

**Lidé.** Principálka Bára Jiskrová (nikdy nedořekne větu, už běží jinam). Loutkář Kašpar Nit (mluví s loutkami víc než s lidmi). Šeptal (nápověda, zná všechny hry a nikdy neviděl jeviště zepředu). Silák Vendelín Buben (bojí se tmy). Echo (loutka, která ožila doopravdy, opakuje po lidech poslední slovo a postupně mluví za sebe). Tichý režisér (bývalý autor souboru Ignác Opona, jehož jméno nikdy nestálo na plakátu).

**Děj.** 1 až 3: loutky utíkají, na plakátech se mění názvy her, někomu zmizí hlas. 4: ve Městě Bára najde první přepsaný scénář. 5 a 6: Echo ožije a prozradí, že dostává pokyny odjinud. 7 až 9: soubor se pohádá, Vendelín odejde, Tichý režisér jim nabídne, že je udělá slavnými. 10 až 12: konkurenční představení, sklady plné kradených kulis a hlasů v lahvích. 13: Echo si musí vybrat, co si bude pamatovat. 14: soud o to, komu patří hra, kterou napsali dva a hrálo deset. 15 a 16: společné psaní konce, který režisér nemůže předem znát. 17: premiéra před Radou, hra se rozbije a zachrání ji improvizace. Ignác dostane své jméno na plakát.

**Památka.** Jiskra první opony (amulet).

## Kancelář ztracených záznamů (SQL)

**O čem to je.** Detektivka. V královských knihách mizí lidé: koho někdo vymaže ze záznamů, na toho všichni do rána zapomenou. Vyšetřovatelka hledá Bílého písaře.

**Tón.** Klidný, zvědavý, mlha a kapky na okně kanceláře. Převažují stopy (`gather` s `notes`), svědectví, prohlídky, hádanky, doručení předvolání. Boje je málo a má důvod.

**Lidé.** Inspektorka Otýlie Rejstříková (nosí tři páry brýlí, každé na něco jiného). Posel Matěj Spis (pamatuje si všechno, protože si to píše na rukávy). Podezřelí: archivář Blažej Kolek (tiskne razítka i na chleba), kupec Norbert Váha (dvoje účetní knihy), notářka Judita Pečetní (nikdy nelže, jen mlčí), hvězdář Augustin Kruh (eviduje hvězdy, které nikdo jiný nevidí). Bílý písař.

**Děj.** 1 až 3: ve vesnici chybí v knize pekař, který tam pořád peče, v lese hajný, na horách celá salaš. 4: ve Městě se kancelář dozví o čtyřech lidech s klíčem od knih. 5 a 6: každý má výpověď a každá v něčem nesedí s jinou, záznamy se musí porovnat. 7: Bílý písař vymaže Matěje a Otýlie si ho pamatuje jen podle rukávu. 8 a 9: podezřelí odpadají jeden po druhém, protože byli sami v něčem vymazáni. 10 až 12: past na písaře, sklad vyškrabaných jmen. 13: záznam se dá vrátit, ale jen celý, nebo vůbec. 14: soud. Na lavici sedí člověk bez jména, bez věku, bez domova: Písař je první, koho kdysi někdo vymazal omylem, prázdné místo v tabulce, na které nikdo nemyslel, a mazal lidi, aby nebyl sám. 15 a 16: hledání, kým byl. 17: Rada ho zapíše zpátky a hráč najde poslední chybějící údaj, jeho jméno.

**Památka.** Pečeť nalezených jmen (prsten).

## Velký turnaj Sedmi praporů (C#)

**O čem to je.** Řád Arény pořádá po třiceti letech turnaj přes celé království. Hráč se nečekaně ocitne v soutěži a někdo výsledky zápasů prodává předem.

**Tón.** Slavnostní, soutěživý, s vlajkami a pokřiky. Převažují pojmenovaní soupeři (`hunt` s `champion`), obrana tábora, tréninkové oříšky, sázky a sabotáže.

**Lidé.** Pořadatelka Kordula Praporcová (má na všechno řád a paragraf). Rytíř Vavřinec Blýskavý (soupeř, leští si brnění i v bažině, prohrává s výmluvou). Trenérka Silvie Jestřábová (dřív šampionka, chodí o holi, vidí každou chybu). Panoš Lojzík (vede tabulku výsledků na zadní straně účtu z hospody). Bookmaker Pankrác Kurz (usmívá se, i když prohrává). Maskovaný zápasník Nikdo.

**Děj.** 1 až 4: kvalifikace, každá oblast má svou disciplínu a svůj prapor. 5: soupeřům se před zápasem kazí výzbroj. 6 až 8: vyřazovací boje, Vavřinec prohraje zápas, který vyhrát měl, a nemluví o tom. 9: Nikdo zachrání hráče a zmizí. 10 až 12: tábor turnaje, sklady s vyměněnou výzbrojí, stopy vedou k Pankrácovi. 13: v kovárně se ukáže, že někdo kuje dvě stejné zbraně, jednu pravou a jednu pro diváky. 14: soud o čest turnaje, Vavřinec přizná, že ho vydírali. 15 a 16: příprava na finále, Silvie sundá masku: Nikdo byla ona, chtěla vědět, jestli ještě umí prohrát. 17: finále před Radou proti šampionce a turnaj, který konečně nikdo nekoupil.

**Památka.** Rukavice šampiona (rukavice).

## Kávová kompanie (Java)

**O čem to je.** Johana chce spojit království řetězcem stanic, kde pocestný dostane hrnek něčeho horkého, postel a čerstvé zprávy. Kdo splní smlouvu, smí se přidat. Jenže se objevuje zboží, které vypadá stejně, a stejné není.

**Tón.** Cesta, moře, vůně pražírny, handrkování a přípitky. Převažuje doručování, hlídané náklady, prohlídky míst pro stanici, vyjednávání hádankami.

**Lidé.** Kapitánka Johana Přístavní (přišla o loď, ne o klobouk). Pražič Kilián Zrno (pozná původ zrnka podle zvuku). Mapař Felix Kompas (na sever ukazuje palcem a mívá pravdu). Notář Benedikt Paragraf (smlouvu umí i zazpívat). Plavčík Pepík (bojí se vody). Madam Levná (majitelka kompanie Levná ruka, Johanina sestra).

**Děj.** 1 až 4: první stanice, každá jiná, ale všechny podle jedné smlouvy. 5: v Bažině se objeví pytle, které mají stejnou pečeť a uvnitř piliny. 6: v Propasti se ztratí karavana, protože dvě mapy ukazovaly na totéž místo. 7 až 9: Levná ruka otevírá stanice naproti těm Johaniným, lidé po její kávě zapomínají den. 10 až 12: přístav, sklady, počítání beden, Pepík se dostane do Levné ruky jako zvěd. 13: v kovárně se razí falešné pečeti. 14: soud dvou sester a jedna starší smlouva, o které ani jedna nevěděla. 15 a 16: společná stanice na zkoušku, Kilián hledá směs, která nikomu nic nevezme. 17: Rada má podepsat smlouvu pro celé království a v noci zmizí poslední pytel zrn.

**Památka.** Boty dálkových cest (boty).
