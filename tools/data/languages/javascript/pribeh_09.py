"""Putovní divadlo Jiskra, oblast 9: Jádro. Tichý režisér nabízí slávu a soubor se má rozhodnout."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")
SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r9_main", ("Zlatý plakát pod Věží", "A Golden Poster under the Tower"),
        ("Vendelín stál vedle muže v kabátě z plakátů a oba sestoupili k Jádru. Tam, kde přestávají platit pravidla jazyka, sídlí Undefined Behavior. "
         "Strážce Jádra tě naučí poslední zbraň prvního dějství, chytání chyb, a prověří všechno, co umíš. Režisér mezitím čeká se zlatým plakátem v ruce.",
         "Wendel stood beside the man in the poster coat and both went down to the Core. Where the rules of the language stop applying lives Undefined Behavior. "
         "The Keeper of the Core teaches you the last weapon of the first act, catching errors, and tests everything you know. Meanwhile the director waits, golden poster in hand."))
    js.main("r9_boss", ("Finále bez scénáře", "A Finale Without a Script"),
        ("V Jádru čeká Undefined Behavior, hra, kterou nikdo nenapsal do konce. Jeho kouzla stojí na tom, co jazyk neslibuje, a na chybách, které někdo vyhodí. "
         "Rozbij je (F): nech proměnnou bez hodnoty, vyhoď chybu rovnou do jeho záchytné sítě, nebo sáhni za konec řady.",
         "In the Core waits Undefined Behavior, a play nobody ever wrote to the end. His spells rest on what the language does not promise and on errors somebody throws. "
         "Break them (F): leave a variable without a value, throw an error straight into his catch, or reach past the end of a row."))

    js.chain(9, BARA, ("Já neříkám ano. Já jenom říkám, že je to hezký plakát, a že… no, je velký.",
                       "I am not saying yes. I am only saying it is a fine poster, and it is… well, big."), [
        gather(("Zlaté nabídky", "Golden Offers"),
            ("Po chrámu létají zlaté letáky: Vaše jméno na každém plakátu, navždy. Jeden spadl i do mé polévky. Posbírej je dřív, než je přečte celý soubor a začne si v hlavě pomalu dělat hvězdičky.",
             "Golden leaflets drift about the temple: Your name on every poster, for ever. One even fell into my soup. Gather them before the whole company reads them and starts fitting stars in their heads."),
            ("Dobře. Aspoň vím, že nabídka má čtyři strany. A na každé je dole malým písmem: a hru dostanu já.",
             "Good. At least I know the offer has four sides. And each has at the bottom in small letters: and the play will be mine."),
            object="banner_2", prompt=("Sebrat zlatý leták", "Pick up the golden leaflet"), count=4, goal=("Zlaté letáky", "The golden leaflets")),
        riddle(("Co bude, když se to pokazí", "What If It Goes Wrong"),
            ("Šeptal se bojí, že premiéra selže, a udělal si program, který říká, co se při tom stane. Chci vědět, jestli nám to zhroutí celou hru, nebo jen, no, trošku.",
             "Whisper fears the premiere will fail and has made a program telling what happens then. I want to know whether it sinks the whole play or only, well, a bit."),
            by=SEPTAL,
            question=("Zašeptám ti to do ucha. Co program vypíše?", "I shall whisper it in your ear. What does the program print?"),
            code="""
let zapis = "";
try {
    zapis += "a";
    throw new Error("b");
} catch (chyba) {
    zapis += chyba.message;
} finally { zapis += "c"; }
console.log(zapis);
""",
            answers=["abc", "ac", "ab", "bc"],
            hint=("Sleduj, co se přidá do zápisu před chybou, po jejím zachycení a nakonec vždycky.", "Follow what gets added before the error, after catching it and finally, always."),
            why=("Ano. Přidá se a, catch připíše zprávu b a finally doběhne pokaždé s c.", "Yes. a is added, catch appends the message b and finally always runs with c."),
            thanks=("Abc. Takže když se to pokazí, hraje se dál a s oponou na konci. To mě uklidňuje.", "Abc. So when it goes wrong the show goes on and the curtain falls. That calms me.")),
        defend(("Chvíle na rozmyšlenou", "A Moment to Think"),
            ("Bára se rozhoduje, jestli vezme zlatý plakát, a do té doby ji chce režisér vystrašit. Kostlivci a golemové jsou už na schodech. Dej jí klid, ať může říct svoje.",
             "Barbara is deciding whether to take the golden poster, and until she does the director means to frighten her. Skeletons and golems are already on the steps. Give her peace to say her piece."),
            ("Řekla: Děkujeme, ale my si ji dohrajeme, no, sami. Režisér odpověděl: Tak vám zhasnu. A Vendelín se v tom světle ani neotočil.",
             "She said: Thank you, but we will finish it, well, ourselves. The director answered: Then I will put your lights out. And Wendel did not so much as turn in the glow."),
            object="banner_1", prompt=("Zvednout oponu a bránit soubor", "Raise the curtain and defend the company"),
            waves=[("skeleton", 3), ("golem", 2), ("skeleton", 4)], goal=("Schody v chrámu", "The temple steps")),
    ], guild=True)

    js.chain(9, person("Svíčkařka Lucie Knotová", "Lucy Wick the Chandler", "npc_ada"),
        ("Na každý lek zapálím svíčku. Poslední dobou mám hodně světla.", "I light a candle for every fright. I have had a lot of light lately."), [
        repair(("Trám před dílnou", "The Beam before the Workshop"),
            ("Strop v chrámu pracuje a přede dveře mé dílny spadl trám. Pomocník ho zkouší kouzlem odsunout, ale kouzlo mu vždycky zhasne v půli a nikdo neví proč. Spraví ho někdo?",
             "The temple ceiling is shifting and a beam has fallen before my workshop door. My helper tries a spell to move it, but the spell always dies halfway and nobody knows why. Can anyone mend it?"),
            by=person("Pomocník Vavřík", "Laurence the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Vavříkovo kouzlo", "Fix Laurence's spell")),
        delivery(("Svíčky pro kronikáře", "Candles for the Chronicler"),
            ("Kronikář se ptá, kam se poděla světla, když píše o nocích. Dones mu svíčky dřív, než ze slov napsaných potmě udělá pravdu.",
             "The chronicler asks where the light has gone while he writes of nights. Take him candles before the words he wrote in the dark become true."),
            to=person("Kronikářův učeň", "The Chronicler's Apprentice", "npc_teacher"), prompt=("Předat svíčky", "Hand over the candles"),
            found=("Učeň: Svíčky! Mistr zrovna zapsal, že zhasla opona. Teď to přepíše na: opona svítí.", "Apprentice: Candles! The master has just written that the curtain went dark. Now he will rewrite it: the curtain shines.")),
    ])

    js.chain(9, person("Strojník Libor Pístek", "Lawrence Piston the Engineer", "npc_smith"),
        ("Ucho přiložím k trubce a hned vím, kdo v Jádru kýchl.", "I put my ear to a pipe and know at once who sneezed in the Core."), [
        hunt(("Brouci v potrubí", "Beetles in the Pipes"),
            ("Do potrubí pod chrámem se nastěhovali brouci a cvakají mi v rytmu cizí básně. Jeden z nich je tlustý jako koleno. Vymeť je, ať trubky zase jenom hučí.",
             "Beetles have moved into the pipes below the temple and click in the rhythm of a strange poem. One is thick as a knee. Sweep them out so the pipes only hum again."),
            ("Hučí, jak mají. A ten tlustý po sobě nechal na stěně zlatými písmeny nápis Vaše jméno. Nic dalšího, žádné jméno.",
             "They hum as they should. And the fat one left the words Your name in gold on the wall. Nothing else, no name."),
            enemy="bug", count=4, champion=("Trubkový Tlouštík", "Pipe Glutton"), strength=2.8, object="barrel", goal=("Potrubí pod chrámem", "Pipes beneath the temple")),
        cache(("Skříňka s náhradními ventily", "The Valve Cabinet"),
            ("Náhradní ventily mám ve skříňce, kterou stráží golemové, co mi ji přivalili na klíč. Bez nich pod chrámem vybuchne tlak a s ním i zlatá sláva. Otevři ji.",
             "My spare valves are in a cabinet guarded by golems who have leaned on the key. Without them the pressure beneath the temple will burst, golden glory and all. Open it."),
            ("Ventily sedí. Režisér si může slíbit, co chce, ale bez páry žádné světlo nebude.",
             "The valves fit. The director may promise what he likes, but with no steam there is no light."),
            enemy="golem", guards=2, goal=("Skříňka s ventily", "The valve cabinet")),
    ])

    js.chain(9, person("Kartářka Zora Tmavá", "Zora Dusk the Card Reader", "npc_monk"),
        ("Karty míchám, i když se zrovna nevykládá.", "I shuffle even when nobody is asking."), [
        scout(("Karta, která se sama otočila", "The Card That Turned by Itself"),
            ("Na oltáři leží moje karta, kterou jsem tam nedala, a obrací se sama. Já na ni nesahám, jsem na ní namalovaná. Jdi zjistit, co je na rubu.",
             "A card of mine lies on the altar where I never put it, turning by itself. I will not touch it, I am painted on it. Go and find what is on the back."),
            ("Na rubu je hvězda z divadelního plakátu a slovo Sláva přeškrtnuté. Karty tedy nelžou, jen se rády opravují.",
             "On the back is a star from a theatre poster and the word Glory struck out. So the cards do not lie, they only like to correct themselves."),
            object="rune_stone_0", prompt=("Prohlédnout kartu na oltáři", "Look at the card on the altar"),
            found=("Karta ukazuje muže v kabátě z plakátů. Na rubu je červeným inkoustem napsáno Nikdo mě nikdy nepochválil.",
                   "The card shows a man in a coat of posters. In red ink on the back: Nobody ever praised me."),
            goal=("Oltář s kartou", "The altar with the card")),
        riddle(("Co karta ví", "What the Card Knows"),
            ("Učnice si hraje na věštkyni a tvrdí, že umí spočítat, co se v jakém pořadí stane, když se výklad obrátí. Poslechni si ji, ať vím, jestli jí svěřit balíček.",
             "My apprentice plays at fortune telling and claims she can tell in what order things happen when a reading turns round. Hear her out so I know whether to trust her with the deck."),
            by=person("Učnice Sára", "Sara the Apprentice", "npc_villager"),
            question=("Sára tvrdí, že to dopadne takhle. Co program opravdu vypíše?", "Sara says it ends like this. What does the program really print?"),
            code="""
let poradi = "";
function vylozit() {
    try { poradi += "1"; return "2"; }
    finally { poradi += "3"; }
}
const karta = vylozit();
console.log(`${poradi} ${karta}`);
""",
            answers=["13 2", "1 2", "12 3", "3 2"],
            hint=("Blok finally doběhne i po return. Hodnota, co se vrací, je už dávno daná.", "The finally block runs even after return. The value being returned is already decided."),
            why=("Ano. Nejdřív jednička, pak return uchová dvojku, a finally ještě přidá trojku do zápisu.", "Yes. First the one, then return holds the two, and finally still adds three to the record."),
            thanks=("Tak balíček ti svěřím až zítra. Dnes by si vyvěštila sama sebe.", "Then I shall trust you with the deck tomorrow. Today you would only tell your own fortune.")),
    ])

    js.chain(9, person("Hasič Zdeněk Žár", "Zdenek Blaze the Firewatcher", "npc_guard"),
        ("Kouř cítím dřív, než ho někdo udělá.", "I smell smoke before anyone makes it."), [
        defend(("Oheň u opony", "A Fire by the Curtain"),
            ("Od zlatého plakátu se chytla opona a slizi ji chtějí oblízat, protože je teplá. Kdyby shořela, divadlo nemá ani čím zavřít. Ubraň ji, já donesu vodu.",
             "The curtain caught light from the golden poster and slimes want to lick it because it is warm. If it burns, the theatre has nothing to close with. Hold it, I shall fetch water."),
            ("Uhasili jsme ji. Opona je očouzená, ale visí. Kouř voní po slávě, fuj.",
             "We put it out. The curtain is singed but it hangs. The smoke smells of glory, ugh."),
            object="banner_0", prompt=("Zvednout vědro a bránit oponu", "Lift the bucket and guard the curtain"),
            waves=[("slime", 3), ("slime_blue", 3), ("slime", 4)], goal=("Očouzená opona", "The singed curtain")),
        repair(("Kámen ze stropu", "Stone from the Ceiling"),
            ("Ze stropu se utrhl kámen a leží přes únikové dveře. Můj kolega ho zkouší kouzlem odvalit, ale kouzlo mu pokaždé praskne dřív, než k němu doletí. Opravíš mu ho?",
             "A stone broke from the ceiling and lies across the escape door. My colleague tries to roll it away with a spell, but the spell bursts every time before it even reaches the stone. Will you fix it?"),
            by=person("Kolega Radek", "Ralph the Colleague", "npc_villager"), obstacle="rock_big", prompt=("Opravit Radkovo kouzlo", "Fix Ralph's spell")),
    ])

    js.chain(9, person("Léčitelka Alžběta Obvazová", "Elizabeth Gauze the Healer", "npc_elder"),
        ("Obvazům se omlouvám, než je použiju.", "I apologise to bandages before I use them."), [
        gather(("Rozházené obvazy", "Scattered Bandages"),
            ("Ve zmatku se mi po chrámu rozkutálely bedničky s obvazy. Posbírej je, než je bude mít Vendelín potřeba, i když ho zatím vídáme jen v cizím světle.",
             "In the confusion my little crates of bandages rolled all over the temple. Gather them before Wendel needs them, though so far we only see him in somebody else's light."),
            ("Mám je. Jeden je tak dlouhý, že by se z něj dala udělat opona. Zkusím ho na to nepoužít.",
             "I have them. One is so long it could make a curtain. I shall try not to use it that way."),
            object="crate", prompt=("Sebrat bednu s obvazy", "Pick up the bandage crate"), count=3, goal=("Bedny s obvazy", "Bandage crates")),
        cache(("Lékárnička s kapkami", "The Drop Cabinet"),
            ("Kapky na spánek mám v bedně, kterou teď hlídají kostlivci, a zámek chce dávku z lístku. Na některých lístcích je nesmysl a zámek musí to vzít s klidem. Otevři ji.",
             "My sleeping drops are in a chest now guarded by skeletons, and the lock wants the dose from a slip. Some slips carry nonsense and the lock must take that calmly. Open it."),
            ("Kapky jsou celé. Vendelínovi by se hodily, ale nejdřív se musí najít a teprve potom spát.",
             "The drops are whole. Wendel could use them, but first he has to be found and only then sleep."),
            enemy="skeleton", guards=2, prompt=("Zapsat dávku na zámek", "Enter the dose on the lock"), goal=("Bedna s kapkami", "The drop chest"),
            own=task(("Funkce davka přečte číslo z textu a u nesmyslu vyhodí chybu. Vrať v bezpecnaDavka to číslo, a při chybě 0.",
                      "Function davka reads a number from text and throws an error on nonsense. In bezpecnaDavka return that number, and 0 if it errors."),
                entry="bezpecnaDavka",
                starter="function davka(text) {\n    const kapky = Number(text);\n    if (Number.isNaN(kapky)) { throw new Error(\"není číslo\"); }\n    return kapky;\n}\nfunction bezpecnaDavka(text) {\n    return davka(text);\n}\n",
                solution="function davka(text) {\n    const kapky = Number(text);\n    if (Number.isNaN(kapky)) { throw new Error(\"není číslo\"); }\n    return kapky;\n}\nfunction bezpecnaDavka(text) {\n    try {\n        return davka(text);\n    } catch (chyba) {\n        return 0;\n    }\n}\n",
                tests=[show(["7"], 7), show(["pět"], 0), hide(["?"], 0), hide(["12"], 12)])),
    ])
