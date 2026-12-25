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
        ("V Jádru čeká Undefined Behavior. Při jeho útoku otevři editor kouzel (F). Jedna rána použije dvojnásobek síly, druhá čte z pole a třetí volá utok v bloku try. Zkus snížit sílu, podívat se na výsledek čtení za koncem pole nebo vyvolat chybu, kterou zachytí catch.",
         "Undefined Behavior waits in the Core. Open the spell editor (F) when he attacks. One blow doubles a strength value, another reads from an array, and the third calls utok in a try block. Try lowering the strength, reading past the end of the array, or triggering an error that catch will handle."))

    js.chain(9, BARA, ("Já neříkám ano. Já jenom říkám, že je to hezký plakát, a že… no, je velký.",
                       "I am not saying yes. I am only saying it is a fine poster, and it is… well, big."), [
        gather(("Zlaté nabídky", "Golden Offers"),
            ("Po chrámovém nádvoří létají zlaté letáky: Vaše jméno na každém plakátu, navždy. Jeden mi přistál v polévce. Posbírej je dřív, než si celý soubor začne představovat vlastní jména zlatým písmem.",
             "Gold flyers are blowing round the temple courtyard: Your name on every poster, for ever. One landed in my soup. Gather them before the whole company starts picturing their names in gold letters."),
            ("Dobře. Aspoň vím, že nabídka má čtyři strany. A na každé je dole malým písmem: a hru dostanu já.",
             "Good. At least I know the offer has four sides. And each has at the bottom in small letters: and the play will be mine."),
            object="find_papers", prompt=("Sebrat zlatý leták", "Pick up the golden leaflet"), count=4, goal=("Zlaté letáky", "The golden leaflets")),
        riddle(("Co bude, když se to pokazí", "What If It Goes Wrong"),
            ("Šeptal se bojí, že premiéra selže. Napsal si program, aby zjistil, co se stane, když se něco pokazí. Podívej se na něj se mnou, já už v tom vidím jenom samé malé katastrofy.",
             "Whisper is afraid the premiere will go wrong. He wrote a program to see what happens when there's a mistake. Look at it with me. All I can see now is a string of little disasters."),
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
            ("Bára se rozhoduje, co se zlatým plakátem. Režisér ji zkouší vystrašit a kostlivci s golemy se už hrnou na nádvoří. Ubraň prapor souboru, ať má Bára klid na odpověď.",
             "Barbara is deciding what to do about the golden poster. The director is trying to frighten her, and skeletons and golems are already pouring into the courtyard. Guard the company's banner so she can give her answer in peace."),
            ("Řekla: Děkujeme, ale my si ji dohrajeme, no, sami. Režisér odpověděl: Tak vám zhasnu. A Vendelín se v tom světle ani neotočil.",
             "She said: Thank you, but we will finish it, well, ourselves. The director answered: Then I will put your lights out. And Wendel did not so much as turn in the glow."),
            object="banner_1", prompt=("Zvednout oponu a bránit soubor", "Raise the curtain and defend the company"),
            waves=[("skeleton", 3), ("golem", 2), ("skeleton", 4)], goal=("Prapor na chrámovém nádvoří", "Banner in the temple courtyard")),
    ], guild=True)

    js.chain(9, person("Svíčkařka Lucie Knotová", "Lucy Wick the Chandler", "npc_ada"),
        ("Na každý lek zapálím svíčku. Poslední dobou mám hodně světla.", "I light a candle for every fright. I have had a lot of light lately."), [
        repair(("Trám na chrámovém nádvoří", "A Beam in the Temple Courtyard"),
            ("Na nádvoří spadl trám a zastavil můj vozík s voskem. Pomocník ho zkouší kouzlem odsunout, ale kouzlo mu v půli zhasne. Spravíš mu ho?",
             "A beam fell in the courtyard and stopped my wax cart. My assistant is trying to shift it with a spell, but the spell fizzles halfway there. Can you fix it for him?"),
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
            ("U trubek na nádvoří se mi usadili brouci a cvakají v rytmu cizí básně. Jeden je tlustý jako koleno od potrubí. Vymeť je, ať tu zase jenom hučí pára.",
             "Beetles have settled by the pipes in the courtyard and click to the rhythm of somebody else's poem. One is as fat as a pipe elbow. Clear them out so all I can hear again is the hiss of steam."),
            ("Hučí, jak mají. A ten tlustý po sobě nechal na stěně zlatými písmeny nápis Vaše jméno. Nic dalšího, žádné jméno.",
             "They hum as they should. And the fat one left the words Your name in gold on the wall. Nothing else, no name."),
            enemy="bug", count=4, champion=("Trubkový Tlouštík", "Pipe Glutton"), strength=2.8, object="barrel", goal=("Brouci u chrámového potrubí", "Beetles by the temple pipes")),
        cache(("Skříňka s náhradními ventily", "The Valve Cabinet"),
            ("Náhradní ventily mám ve skříňce, kterou stráží golemové, co mi ji přivalili na klíč. Bez nich pod chrámem vybuchne tlak a s ním i zlatá sláva. Otevři ji.",
             "My spare valves are in a cabinet guarded by golems who have leaned on the key. Without them the pressure beneath the temple will burst, golden glory and all. Open it."),
            ("Ventily sedí. Kdo chce rozsvěcet divadla, může slibovat, co chce, ale bez páry tu nebude ani teplá voda.",
             "The valves fit. Anyone promising to light up theatres can say what they like, but without steam there won't even be hot water here."),
            enemy="golem", guards=2, goal=("Skříňka s ventily", "The valve cabinet")),
    ])

    js.chain(9, person("Kartářka Zora Tmavá", "Zora Dusk the Card Reader", "npc_monk"),
        ("Karty míchám, i když se zrovna nevykládá.", "I shuffle even when nobody is asking."), [
        scout(("Karta, která se sama otočila", "The Card That Turned by Itself"),
            ("Na nádvoří u oltáře leží karta z mého balíčku, jenže jsem ji tam nedala. Pořád se sama obrací. Jdi zjistit, co je na rubu, mně se ji brát do ruky nechce.",
             "A card from my deck is lying in the courtyard by the altar, but I didn't leave it there. It keeps turning over on its own. Go and see what's on the back. I don't fancy touching it."),
            ("Na rubu je hvězda z divadelního plakátu a slovo Sláva přeškrtnuté. Karty tedy nelžou, jen se rády opravují.",
             "On the back is a star from a theatre poster and the word Glory struck out. So the cards do not lie, they only like to correct themselves."),
            object="find_papers", prompt=("Prohlédnout kartu na oltáři", "Look at the card on the altar"),
            found=("Na kartě je muž v kabátě z plakátů. Na rubu je hvězda a červeným inkoustem přeškrtnuté slovo Sláva.",
                   "The card shows a man in a coat made of posters. On the back is a star and the word Fame crossed out in red ink."),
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
            ("Někdo nechal pod oponou svíčku a chytl od ní cíp látky. Slizové se hrnou k teplu. Ubraň oponu, ať ji stihnu polít vodou a divadlo má čím zavřít.",
             "Someone left a candle under the curtain and a corner caught fire. Slimes are drawn to the heat. Guard the curtain while I fetch water so the theatre still has one to close."),
            ("Uhasili jsme ji. Opona je očouzená, ale visí. Kouř voní po slávě, fuj.",
             "We put it out. The curtain is singed but it hangs. The smoke smells of glory, ugh."),
            object="banner_0", prompt=("Zvednout vědro a bránit oponu", "Lift the bucket and guard the curtain"),
            waves=[("slime", 3), ("slime_blue", 3), ("slime", 4)], goal=("Očouzená opona", "The singed curtain")),
        repair(("Kámen na únikové cestě", "A Stone on the Way Out"),
            ("Ze zdi se utrhl kámen a zatarasil cestu z nádvoří. Kolega ho zkouší kouzlem odvalit, ale kouzlo praskne dřív, než k němu doletí. Opravíš mu ho?",
             "A stone broke away from the wall and blocked the way out of the courtyard. My colleague is trying to roll it away, but his spell cracks before it gets there. Can you fix it?"),
            by=person("Kolega Radek", "Ralph the Colleague", "npc_villager"), obstacle="rock_big", prompt=("Opravit Radkovo kouzlo", "Fix Ralph's spell")),
    ])

    js.chain(9, person("Léčitelka Alžběta Obvazová", "Elizabeth Gauze the Healer", "npc_elder"),
        ("Obvazům se omlouvám, než je použiju.", "I apologise to bandages before I use them."), [
        gather(("Rozházené obvazy", "Scattered Bandages"),
            ("Bedničky s obvazy se mi rozkutálely po louce. Posbírej je, prosím. Až si někdo u zkoušky odře koleno, nechci mu ho vázat do kusu opony.",
             "My boxes of bandages rolled away across the meadow. Gather them, please. If someone grazes a knee at rehearsal, I'd rather not wrap it in a bit of curtain."),
            ("Mám je. Jeden je tak dlouhý, že by se z něj dala udělat opona. Zkusím ho na to nepoužít.",
             "I have them. One is so long it could make a curtain. I shall try not to use it that way."),
            object="crate", prompt=("Sebrat bednu s obvazy", "Pick up the bandage crate"), count=3, goal=("Bedny s obvazy", "Bandage crates")),
        cache(("Lékárnička s kapkami", "The Drop Cabinet"),
            ("Kapky na spánek mám v bedně, kterou teď hlídají kostlivci, a zámek chce dávku z lístku. Na některých lístcích je nesmysl a zámek musí to vzít s klidem. Otevři ji.",
             "My sleeping drops are in a chest now guarded by skeletons, and the lock wants the dose from a slip. Some slips carry nonsense and the lock must take that calmly. Open it."),
            ("Kapky jsou celé. Nechám si je pro někoho, kdo má večer plnou hlavu a nemůže usnout.",
             "The drops are intact. I'll keep them for someone who can't sleep because their mind won't settle."),
            enemy="skeleton", guards=2, prompt=("Zapsat dávku na zámek", "Enter the dose on the lock"), goal=("Bedna s kapkami", "The drop chest"),
            own=task(("Funkce davka přečte číslo z textu a u nesmyslu vyhodí chybu. Vrať v bezpecnaDavka to číslo, a při chybě 0.",
                      "Function davka reads a number from text and throws an error on nonsense. In bezpecnaDavka return that number, and 0 if it errors."),
                entry="bezpecnaDavka",
                starter="function davka(text) {\n    const kapky = Number(text);\n    if (Number.isNaN(kapky)) { throw new Error(\"není číslo\"); }\n    return kapky;\n}\nfunction bezpecnaDavka(text) {\n    return davka(text);\n}\n",
                solution="function davka(text) {\n    const kapky = Number(text);\n    if (Number.isNaN(kapky)) { throw new Error(\"není číslo\"); }\n    return kapky;\n}\nfunction bezpecnaDavka(text) {\n    try {\n        return davka(text);\n    } catch (chyba) {\n        return 0;\n    }\n}\n",
                tests=[show(["7"], 7), show(["pět"], 0), hide(["?"], 0), hide(["12"], 12)])),
    ])
