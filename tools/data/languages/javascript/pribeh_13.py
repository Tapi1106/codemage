"""Putovní divadlo Jiskra, oblast 13: Paměťová kovárna. Echo si vybírá, co si bude pamatovat."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import changed, hide, show

ECHO = person("Loutka Echo", "Echo the Puppet", "npc_ada")


def fill(js):
    js.main("r13_main", ("Výheň, která si pamatuje", "The Forge That Remembers"),
        ("Mistr kovář Brok ti ukáže rozdíl mezi opisem a předáním a naučí tě, aby se nic neztratilo. A my u jeho výhně stojíme kvůli Echu, které má v hlavě víc hlasů, než patří jedné loutce. "
         "Kováři umí paměť přetavit, ale jen Echo může rozhodnout, co v ní zůstane.",
         "Master smith Brok shows you the difference between a copy and a handover and teaches you so that nothing is ever lost. We stand by his forge for Echo, who carries more voices in her head than one puppet should. "
         "The smiths can recast a memory, but only Echo can decide what stays in it."))

    js.chain(13, ECHO, ("Vzpomínám si na zvuk hoblíku. A na písničku, kterou nikdo nezpívá.", "I remember the sound of a plane. And a song nobody sings."), [
        gather(("Co si chci nechat", "What I Want to Keep"),
            ("Kovář ze mě umí vypálit cizí pokyny, ale mohla bych přitom ztratit i svoje vzpomínky. Posbírej mi lístky, na které jsem si je zapsala. Chci si je ještě jednou přečíst.",
             "The smith can burn the strange instructions out of me, but I might lose my own memories too. Gather the slips I wrote them on. I want to read them once more."),
            ("Tohle všechno jsem já. Na posledním lístku mám začátek písničky. Kdo ji zpíval, když mi vyřezával oči?",
             "All of this is me. The last slip has the start of a song on it. Who sang it while carving my eyes?"),
            object="find_papers", prompt=("Sebrat lístek se vzpomínkou", "Pick up a written memory"), notes=[
                ("Stuha od Kašpara, kterou mi uvázal v bažině. Říkal u toho nic, jen kreslil.", "The ribbon Kaspar tied in the swamp. He said nothing, only drew."),
                ("Vendelínův knoflík. Dal mi ho, když přestal brečet ve tmě.", "A button of Wendel's. He gave it me when he stopped crying in the dark."),
                ("Hoblina z lipového dřeva, která pořád voní po písničce o hvězdě.", "A shaving of limewood that still smells of a song about a star.")],
            goal=("Lístky s Echinými vzpomínkami", "Slips with Echo's memories")),
        riddle(("Opis, nebo jiná věc", "A Copy or Another Thing"),
            ("Kovář mi ukázal, že něco, co vypadá jako opis, může být táž věc pod jiným jménem. Než se rozhodnu, chci tomu porozumět. Podívej se na tenhle program se mnou.",
             "The smith showed me that something that looks like a copy may be the same thing under another name. Before I choose I want to understand. Look at this program with me."),
            by=ECHO,
            question=("Chci vědět, kolik položek mají obě řady. Co se vypíše?", "I want to know how many items both rows have. What gets printed?"),
            code="""
const puvodni = ["a", "b"];
const kopie = [...puvodni];
const tentyz = puvodni;
tentyz.push("c");
kopie.push("d");
console.log(`${puvodni.length} ${kopie.length}`);
""",
            answers=["3 3", "2 3", "4 3", "3 4"],
            hint=("Jedno jméno ukazuje na původní seznam a jiné na nový opis. Sleduj, kam se který prvek přidal.", "One name points to the original list and another to a fresh copy. Follow where each item went."),
            why=("Ano. tentyz je jen jiné jméno, proto se c přidalo do původního a d jen do kopie.", "Yes. tentyz is just another name, so c went into the original and d only into the copy."),
            thanks=("Takže já nejsem jeho opis. Kdyby do mě přidal, přidá do sebe. Ale moje stuha je jen moje.", "So I am not his copy. If he adds to me, he adds to himself. But my ribbon is only mine.")),
        defend(("Noc nad kovadlinou", "A Night over the Anvil"),
            ("Kovář musí pracovat až do svítání a režisér posílá kostlivce, aby mu výheň zhasili. Když kladivo ztichne v půli práce, zůstanu napůl vaše a napůl jeho. Ubraň výheň.",
             "The smith must work until dawn and the director sends skeletons to put out his forge. If the hammer falls silent halfway through, I stay half yours and half his. Hold the forge."),
            ("Nechala jsem si všechno, i písničku. Zpíval ji Ignác Opona, když mě vyřezával. Bára to zaslechla ve dveřích: Ignác? To je ten, co nám psal… a nedořekla.",
             "I kept everything, the song too. Ignác Curtain sang it while he carved me. It caught Barbara at the door: Ignác? The one who wrote our… and she did not finish."),
            object="event_forge_blocks", prompt=("Rozžhavit výheň a bránit ji", "Heat the forge and guard it"),
            waves=[("skeleton", 3), ("golem", 2), ("skeleton", 4)], goal=("Výheň s Echem", "The forge with Echo")),
    ], guild=True)

    js.chain(13, person("Tavič Roman Struska", "Roman Slag the Smelter", "npc_smith"),
        ("Do tavby házím sůl pro štěstí. Jednou jsem dal pepř, to nebylo ono.", "I toss salt into the melt for luck. Once I used pepper, it was not the same."), [
        repair(("Trám na cestě k peci", "A Beam on the Way to the Furnace"),
            ("Trám se sesunul na dlažbu a já se s nákladem nedostanu k peci. Pomocník zkouší kouzlo, ale trám se ani nehne, jen se z něj práší. Pomoz mu.",
             "A beam slid onto the paving and I can't get my load to the furnace. My assistant is trying a spell, but all the beam does is shed dust. Help him."),
            by=person("Pomocník Slávek", "Slavek the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Slávkovo kouzlo", "Fix Slavek's spell")),
        hunt(("Slizové v hromadě popela", "Slimes in the Ash Heap"),
            ("V popelu, co jsem vynesl od pece, se rozlezli slizové. Polykají kousky strusky a já je pak nemůžu najít. Ten největší vypadá jako vyhaslý uhlík. Vyžeň je, než mi sežerou poklad.",
             "Slimes have spread through the ash I brought out from the furnace. They swallow lumps of slag and then I can't find them. The biggest looks like a dead ember. Drive them off before they eat my treasure."),
            ("Vyplivl tři hrudky a jeden kus zlata, o kterém jsem nevěděl. Ten sliz by měl dostat odměnu, ale ne.",
             "It spat out three lumps and a bit of gold I did not know about. The slime ought to be rewarded, but no."),
            enemy="slime", count=4, champion=("Uhlík", "The Old Coal"), strength=3.0, object="rock", goal=("Vyvezený popel", "Discarded ash")),
    ])

    js.chain(13, person("Rytkyně Eliška Dláto", "Eliza Chisel the Engraver", "npc_ada"),
        ("Vyryju jméno na všechno, co udržím. Tebe zatím ne.", "I engrave my name on everything I can hold. Not you, so far."), [
        gather(("Ztracená rydla", "Lost Gravers"),
            ("Rydla mi zmizela z ponku a bez nich nevyryju novou ceduli pro loutkáře. Posbírej je, ať můžu dokončit zakázku a zase podepisovat věci, které mi patří.",
             "My engraving tools vanished from the bench and I can't carve the puppeteers' new sign without them. Gather them so I can finish the job and get back to signing things that belong to me."),
            ("Všechna rydla jsou zpátky. Na jednom je cizí jméno, které tam vyryl někdo, když jsem spala. Já ho neznám.",
             "All my gravers are back. One has a strange name on it that somebody engraved while I slept. I do not know it."),
            object="find_tools", prompt=("Sebrat rydlo", "Pick up the graver"), count=4, goal=("Rydla na zemi", "Gravers on the floor")),
        cache(("Skříňka se značkami", "The Mark Cabinet"),
            ("Razítka s mými značkami jsou v skříňce, kterou hlídají golemové, že prý si je chtějí půjčit. Zámek chce, aby věc dostala značku, ale tu starou nechal nedotčenou.",
             "My mark stamps are in a cabinet guarded by golems who claim they only mean to borrow them. The lock wants a thing to get a mark while the old one stays untouched."),
            ("Značky mám. Kdyby Echo chtěla, vyryju jí tam její vlastní, malé e, aby ji nikdo nepřepsal.",
             "I have my marks. If Echo likes I shall engrave her own on her, a little e, so nobody rewrites her."),
            enemy="golem", guards=2, prompt=("Vyrýt značku na zámek", "Engrave the mark on the lock"), goal=("Skříňka se značkami", "The mark cabinet"),
            own=task(("Dostaneš předmět jako záznam. Vrať nový záznam, který má navíc značku „E“. Původní záznam se nesmí změnit.",
                      "You get an item as a record. Return a new record that also carries the mark \"E\". The original record must not change."),
                entry="oznac",
                starter="function oznac(predmet) {\n    predmet.znacka = \"E\";\n    return predmet;\n}\n",
                solution="function oznac(predmet) {\n    return { ...predmet, znacka: \"E\" };\n}\n",
                tests=[show([{"nazev": "nuz"}], {"nazev": "nuz", "znacka": "E"}), changed([{"nazev": "pečeť"}], [{"nazev": "pečeť"}]),
                       hide([{}], {"znacka": "E"})])),
    ])

    js.chain(13, person("Uhlonoš Zbyšek Popel", "Zbyshek Ash the Coal Carrier", "npc_villager"),
        ("Pytel nosím na zádech i ve spaní. Nevím, jestli spím.", "I carry my sack even asleep. I cannot tell whether I sleep."), [
        delivery(("Uhlí pro kováře", "Coal for the Smith"),
            ("Brokovi dochází uhlí a já už s pytlem daleko nedojdu. Dones ho jeho pomocníkovi, ať se výheň nezadusí zrovna uprostřed práce.",
             "Brok's running out of coal and I can't carry the sack much farther. Take it to his assistant so the forge doesn't die halfway through the work."),
            to=person("Brokův učeň", "Brok's Apprentice", "npc_smith"), prompt=("Předat pytel", "Hand over the sack"),
            found=("Učeň: Uhlí! Mistr právě řekl, ať dnes topíme do bílého žáru, něco prý bude kovat poprvé.", "Apprentice: Coal! The master has just said to heat it white today, he means to forge something for the first time.")),
        defend(("Zásoba uhlí pod plachtou", "Coal Under the Tarpaulin"),
            ("Vlci a skřeti mi obcházejí pytle s uhlím. Jestli je roztrhají a uhlí rozhází po mokřadu, ráno budu nosit akorát bláto. Postav se k pytlům a zažeň je.",
             "Wolves and goblins are circling my sacks of coal. If they rip them open and scatter the coal across the marsh, I'll be carrying nothing but mud in the morning. Stand by the sacks and drive them off."),
            ("Uhlí zůstalo suché. A můj pytel se mi poprvé v životě zdá lehký.",
             "The coal's still dry. And for the first time in my life my sack feels light."),
            object="find_pouch", prompt=("Bránit pytle s uhlím", "Guard the coal sacks"),
            waves=[("wolf", 2), ("goblin", 3), ("wolf", 3)], goal=("Pytle s uhlím", "Sacks of coal")),
    ])

    js.chain(13, person("Formíř Bonifác Hlína", "Boniface Clay the Mould Maker", "npc_elder"),
        ("Formám šeptám, co z nich má být. Ony si to občas pamatují.", "I whisper to my moulds what they are to be. Now and then they remember."), [
        scout(("Forma s cizí tváří", "A Mould with a Strange Face"),
            ("Našel jsem formu na loutčí obličej, kterou jsem nevyřezal. Šeptal jsem jí, aby mlčela, a ona mluví. Jdi se na ni podívat, mně se to nelíbí.",
             "I found a mould for a puppet's face that I didn't carve. I whispered to it to keep quiet, and now it talks. Go and have a look. I don't like it."),
            ("Tvář jako Echo, jen mladší. A na rubu je I. O. a pod tím slovo první. To bude nejspíš její první podoba.",
             "It's Echo's face, only younger. On the back are the initials I. O. and the word first. This must be an early version of her."),
            object="find_mask", prompt=("Prohlédnout formu", "Examine the mould"),
            found=("Forma má Echinu tvář bez úsměvu a na dně vyryté I. O. a pod tím: první.", "The mould bears Echo's face without the smile, and on the bottom I. O. and below it: first."),
            goal=("Zapomenutá forma", "The forgotten mould")),
        repair(("Balvan přes formířovu cestu", "A Boulder on the Mould Maker's Path"),
            ("Ze svahu se uvolnil balvan a nedostanu se s formami na druhou stranu. Dcera ho zkouší kouzlem odsunout, ale kouzlo cinkne o kámen a zmizí. Pomoz jí.",
             "A boulder came down the slope and I can't get my moulds past it. My daughter tries to shift it with a spell, but the spell clinks against the stone and vanishes. Help her."),
            by=person("Dcera Jitka", "Judith the Daughter", "npc_villager"), obstacle="rock_big", prompt=("Opravit Jitčino kouzlo", "Fix Judith's spell")),
    ])

    js.chain(13, person("Zlatnice Pavla Ryzí", "Paula Fine the Goldsmith", "npc_merchant"),
        ("Zlato zkouším zubem. Zubař mě nemá rád.", "I test gold with my teeth. My dentist dislikes me."), [
        riddle(("Co si pamatuje váha", "What the Scales Remember"),
            ("Koupila jsem si programové váhy, které si prý pamatují všechno, co se na ně kdy položí. Zkontroluj to za mě, než jim svěřím prstýnky.",
             "I bought scales run by a program that is said to remember everything you put on them. Check for me before I trust them with rings."),
            by=person("Zlatnický učeň Vojta", "Vojta the Goldsmith's Boy", "npc_villager"),
            question=("Kolik položek si váha pamatuje po druhém zvážení?", "How many items do the scales remember after the second weighing?"),
            code="""
function pamet() {
    const zapis = [];
    return (x) => { zapis.push(x); return zapis.length; };
}
const vaha = pamet();
vaha("zlato");
console.log(vaha("stříbro"));
""",
            answers=["2", "1", "0", "stříbro"],
            hint=("Seznam uvnitř přežije mezi voláními a každé volání do něj přidá jednu věc.", "The list inside survives between calls and each call adds one thing."),
            why=("Ano. Funkce si nese svůj seznam s sebou, takže po druhém volání v něm jsou dvě věci.", "Yes. The function carries its own list with it, so after the second call it holds two things."),
            thanks=("Dvě! Takže váha má lepší paměť než já. Zapamatuju si to, vlastně ne, to je její práce.", "Two! So the scales have a better memory than I. I shall remember that, well no, that is their job.")),
        cache(("Trezor s prsteny", "The Ring Coffer"),
            ("Prstýnky mám v trezoru, který ode dneška hlídají slizi, co se tváří jako cukroví. Bez prstýnků nemám na čem zkoušet zuby. Zažeň je a otevři ho.",
             "My rings are in a coffer now guarded by slimes passing themselves off as sweets. With no rings I have nothing to try my teeth on. Drive them off and open it."),
            ("Všechny prstýnky jsou tu. Jeden je z mosazi a ten je na divadlo, ať ho mají na korunu.",
             "All the rings are there. One is brass, that one goes to the theatre for a crown."),
            enemy="slime_blue", guards=3, goal=("Trezor s prsteny", "The ring coffer")),
    ])
