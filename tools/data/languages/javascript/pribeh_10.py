"""Putovní divadlo Jiskra, oblast 10: Brána kováren. Tichý režisér rozjíždí konkurenční představení."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r10_main", ("Dvě divadla u jedné Brány", "Two Theatres at One Gate"),
        ("Režisér postavil svůj stan hned za Bránou a hraje naše hry s našimi slovy. Za Branou už kouzla nepočítá herní svět, ale skutečný stroj ve tvém počítači, "
         "a skutečné programy čtou vstup a píšou výstup. Strážkyně Brány tě pustí dál, až to zvládneš, a my potřebujeme projít dřív, než prodá všechny lístky.",
         "The director has pitched his tent just past the Gate and performs our plays with our words. Beyond the Gate spells are no longer computed by the game world but by a real machine in your computer, "
         "and real programs read input and write output. The Gatekeeper lets you pass once you can do it, and we need to get through before he sells every seat."))

    js.chain(10, SEPTAL, ("Napovídám potichu i tomu, co už nikdo nehraje.", "I still whisper lines that nobody performs any more."), [
        scout(("Budka nápovědy u soupeře", "The Rival's Prompt Box"),
            ("Konkurence hraje O pekaři a hvězdě a z jejich budky někdo šeptá mým hlasem. Já mám hlas jen jeden a sedí mi v krku, tak co tam leží? Jdi se podívat.",
             "The rivals are playing The Baker and the Star and somebody in their prompt box whispers in my voice. I have but one voice and it sits in my throat, so what lies there? Go and see."),
            ("Moje sešity! Všechny moje poznámky od první sezony. Ukradl mi nejen nápovědu, ale i to, kam si dávám pauzy.",
             "My notebooks! All my notes from the very first season. He stole not only my cues but where I put my pauses."),
            object="bench", prompt=("Nahlédnout do budky", "Look into the prompt box"),
            found=("Uvnitř leží sešity se Šeptalovým jménem a vedle nich malá trubka, která opakuje zapsané věty.",
                   "Inside are notebooks bearing Whisper's name, and beside them a little horn that repeats the written lines."),
            goal=("Cizí budka nápovědy", "The rival prompt box")),
        hunt(("Hlídači cizí opony", "Guards of the Rival Curtain"),
            ("Kolem jejich jeviště se potloukají bandité, co hlídají, aby nikdo neodešel ze sálu dřív než řekne autor. Zaženeš je, abych se k Vendelínovi dostal za oponu?",
             "Bandits loiter round their stage to make sure nobody leaves the hall before the author says so. Will you drive them off so I can get behind the curtain to Wendel?"),
            ("Zmizeli. Za oponou je tma, kterou jim lampa nestačí zalít. A tam jsem zahlédl Vendelína.",
             "They are gone. Behind the curtain lies a dark the lamp cannot flood. And there I caught a glimpse of Wendel."),
            enemy="bandit", count=4, champion=("Uvaděč Kráťa", "Usher Shorty"), strength=2.8, object="banner_2", goal=("Cizí jeviště", "The rival stage")),
        delivery(("Vzkaz za kulisy", "A Note behind the Scenes"),
            ("Napsal jsem Vendelínovi: Tma není nepřítel, jen chyba v osvětlení. Dones mu to, já to nahlas neumím, na mě by se v tichu spustil potlesk.",
             "I wrote to Wendel: The dark is no enemy, only a fault in the lighting. Take it to him, I cannot say it aloud, in that hush I should set off applause."),
            to=person("Vendelín za oponou", "Wendel behind the Curtain", "npc_smith"), prompt=("Předat lístek", "Hand over the note"),
            found=("Vendelín: Tady nezhasínají, řekl mi. Jenže dnes došel olej a on se tvářil jako já v noci.", "Wendel: They never go dark here, he told me. But today the oil ran out and he looked the way I look at night.")),
    ], guild=True)

    js.chain(10, person("Celník Dobroš Pečeť", "Dobros Stamp the Customs Man", "npc_guard"),
        ("Orazím všechno, i vlastní dlaň. Abych věděl, že jsem tam byl.", "I stamp everything, even my own palm. So I know I was there."), [
        repair(("Vůz v celní frontě", "The Cart in the Customs Queue"),
            ("Vůz konkurence se rozjel a zaklínil se přímo před celnicí, takže náš stojí za ním. Můj pomocník ho zkouší kouzlem odsunout, ale neví, kolik kusů zboží vůz veze, a prázdný seznam mu to celé rozhodí. Pomoz mu.",
             "The rival's cart rolled off and wedged itself right before the customs house, so ours is stuck behind it. My helper tries a spell to shift it, but he does not know how many goods the cart carries, and an empty list throws it all off. Help him."),
            by=person("Pomocník Otík", "Otto the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Otíkovo kouzlo", "Fix Otto's spell"),
            own=task(("Dostaneš řádek se jmény zboží oddělenými čárkou, například „lampa,sud“. Vrať, kolik jich je. Prázdný řádek znamená 0.",
                      "You get a line of item names separated by commas, such as \"lampa,sud\". Return how many there are. An empty line means 0."),
                entry="pocet",
                starter="function pocet(radek) {\n    return radek.split(\",\").length;\n}\n",
                solution="function pocet(radek) {\n    if (radek === \"\") { return 0; }\n    return radek.split(\",\").length;\n}\n",
                tests=[show(["lampa,sud"], 2), show([""], 0), hide(["lampa"], 1), hide(["a,b,c,d"], 4)])),
        gather(("Zatoulané orazítkované listy", "Stray Stamped Papers"),
            ("Průvan mi vynesl z okénka celá potvrzení o pytlích a sudech. Posbírej je, než se z nich stane reklama na cizí představení.",
             "A draught carried my certificates for sacks and barrels out of the window. Gather them before they turn into advertisements for somebody else's show."),
            ("Pět listů, pět razítek. Šestý byl lístek na jejich představení, a ten jsem hodil do pece.",
             "Five sheets, five stamps. The sixth was a ticket to their show, which I threw into the stove."),
            object="crate", prompt=("Sebrat potvrzení", "Pick up the certificate"), count=5, goal=("Potvrzení za celnicí", "Certificates behind the customs house")),
    ])

    js.chain(10, person("Kupec Kamil Váček", "Camille Purse the Merchant", "npc_merchant"),
        ("Mince počítám dvakrát. Podruhé ze setrvačnosti.", "I count my coins twice. The second time from habit."), [
        riddle(("Účet, co se čte z řádku", "A Bill Read from a Line"),
            ("Kupci teď posílají účty jako jeden řádek textu a můj učedník ho rozebírá programem. Tvrdí, že součet je sedmatřicet zlatých. Takové peníze nemám ani v představách.",
             "Merchants now send bills as a single line of text and my apprentice takes them apart with a program. He claims the sum is thirty seven gold. I do not have such money even in my imagination."),
            by=person("Učedník Šimon", "Simon the Apprentice", "npc_villager"),
            question=("Šimon má pochybnosti. Co vypíše program?", "Simon has doubts. What does the program print?"),
            code="""
const radek = "3 zl 7 gr";
const casti = radek.split(" ");
const soucet = Number(casti[0]) + Number(casti[2]);
console.log(`${casti.length} ${soucet}`);
""",
            answers=["4 10", "4 37", "2 10", "3 10"],
            hint=("Spočítej, na kolik kousků se řádek rozdělí, a pak sečti čísla jako čísla, ne jako písmena.",
                  "Count how many pieces the line breaks into, then add the numbers as numbers, not as letters."),
            why=("Ano. Mezery rozdělí řádek na čtyři kusy a Number z textu udělá čísla, takže tři a sedm je deset.",
                 "Yes. The spaces cut the line into four pieces and Number turns the text into numbers, so three and seven make ten."),
            thanks=("Deset! Sedmatřicet by bylo lepší, ale to si ještě musím vydělat.", "Ten! Thirty seven would be nicer, but that I still have to earn.")),
        cache(("Truhlička na účty", "The Bill Chest"),
            ("Účty za látky na naše kostýmy mám v truhličce, a u ní dřepí bandité, co sbírají peníze pro cizí divadlo. Zažeň je a otevři ji, než je prodají za lístky.",
             "My bills for the costume cloth are in a chest and bandits are squatting beside it, collecting money for the other theatre. Drive them off and open it before they sell them for tickets."),
            ("Účty jsou v pořádku a žádný lístek uvnitř. Peníze zůstávají u nás, a ti ať si hrají zadarmo.",
             "The bills are in order and no ticket inside. The money stays with us, and they may play for nothing."),
            enemy="bandit", guards=3, goal=("Truhlička s účty", "The bill chest")),
    ])

    js.chain(10, person("Kovářka Gertruda Výheň", "Gertrude Forge the Smith", "npc_smith"),
        ("Kladivem buším po dvou. Liché údery se mi nelíbí.", "I strike in pairs. Odd blows I cannot abide."), [
        repair(("Kmen u výhně", "The Trunk by the Forge"),
            ("Dubový kmen se svalil přede dveře mé výhně a kovadlina bez dřeva mlčí. Učnice na něj zkouší kouzlo, ale každý druhý pokus skončí kouřem. Pomoz jí.",
             "An oak trunk has rolled before my forge door and the anvil is silent without wood. My apprentice tries a spell on it, but every other go ends in smoke. Help her."),
            by=person("Učnice Rozálie", "Rosalie the Apprentice", "npc_villager"), obstacle="log", prompt=("Opravit Rozáliino kouzlo", "Fix Rosalie's spell")),
        defend(("Noční výheň", "The Night Forge"),
            ("Kovám nové háky na naše kulisy, a režisérovi slizi se hrnou k teplu. Buším, dokud je kov rudý, a nemám kdy se otočit. Hlídej mi záda.",
             "I forge new hooks for our scenery and the director's slimes crowd to the warmth. I hammer while the iron is red and have no time to turn. Watch my back."),
            ("Šest háků, sudý počet, krása. Kdyby jich bylo sedm, nevěděla bych, co s tím.",
             "Six hooks, an even number, lovely. If there were seven I would not know what to do with it."),
            object="event_forge_blocks", prompt=("Rozdmýchat výheň a bránit ji", "Stoke the forge and guard it"),
            waves=[("slime", 3), ("bandit", 2), ("slime_blue", 3)], goal=("Výheň u Brány", "The forge by the Gate")),
    ])

    js.chain(10, person("Muzikant Jaromír Struna", "Jerome String the Fiddler", "npc_elder"),
        ("Ladím podle hluku na ulici. Dnes je to hrozné.", "I tune to the noise of the street. Today it is dreadful."), [
        defend(("Zkušební koncert", "A Rehearsal Concert"),
            ("Hraju k našemu představení, a cizí diváci mi hází po strunách. Skřeti si myslí, že takhle vypadá potlesk. Ubraň mě, než přetrhnou i smyčec.",
             "I play for our show and the rival crowd throws things at my strings. Goblins think that is what applause looks like. Defend me before they snap the bow too."),
            ("Dohrál jsem. Poslední tón byl čistý, i když jeden ze skřetů pískal mezi tím.",
             "I finished. The last note was clean, though one goblin whistled along."),
            object="bench", prompt=("Zahrát a bránit muzikanta", "Strike up and defend the fiddler"),
            waves=[("goblin", 3), ("goblin", 2), ("bandit", 2)], goal=("Hudebníkovo místo", "The fiddler's spot")),
        cache(("Pouzdro na noty", "The Music Case"),
            ("Noty mi vzali bandité a zavřeli do pouzdra se zámkem. Heslo se skládá z čísel zapsaných za sebou v jednom řádku. Sečti je a pouzdro povolí.",
             "Bandits took my sheet music and locked it in a case. The code is made of numbers written one after another on a line. Add them up and the case gives."),
            ("Noty jsou celé a v poslední sloce je cizí verš. Smažu ho, hudbu si píšu sám.",
             "The music is whole, though the last verse has a strange line in it. I shall rub it out, I write my own music."),
            enemy="bandit", guards=2, prompt=("Sečíst čísla na zámku", "Add up the numbers on the lock"), goal=("Pouzdro na noty", "The music case"),
            own=task(("Dostaneš řádek čísel oddělených mezerou, například „3 5 10“. Vrať jejich součet. Pro prázdný řádek vrať 0.",
                      "You get a line of numbers separated by spaces, such as \"3 5 10\". Return their sum. Return 0 for an empty line."),
                entry="soucet",
                starter="function soucet(radek) {\n    return radek.split(\" \").reduce((s, x) => s + x, 0);\n}\n",
                solution="function soucet(radek) {\n    return radek.split(\" \").reduce((s, x) => s + Number(x), 0);\n}\n",
                tests=[show(["3 5 10"], 18), show(["7"], 7), hide([""], 0), hide(["0 0"], 0)])),
    ])

    js.chain(10, person("Písař dopisů Oktavián Škrt", "Octavian Strike the Letter Writer", "npc_teacher"),
        ("Píšu a hned škrtám. Zbyde mi vždycky jen podpis.", "I write and strike out at once. Only the signature ever survives."), [
        delivery(("Dopis bez jediného slova", "A Letter without a Word"),
            ("Paní z druhého konce Brány mi nadiktovala dopis, a od představení jí ze všech vět zůstala jen čárka. Dones jí čistý arch, ať to zkusí znovu dřív, než na to zapomene úplně.",
             "A lady at the far end of the Gate dictated me a letter, and since the show only the commas are left of her sentences. Take her a clean sheet so she can try again before she forgets altogether."),
            to=person("Paní Ludvika Čárková", "Mrs Ludwiga Comma", "npc_villager"), prompt=("Podat čistý arch", "Hand over a clean sheet"),
            found=("Ludvika: Arch! Už vím, co chci. Chci, aby mi vrátili slova, ne lístek.", "Ludwiga: A sheet! Now I know what I want. I want my words back, not a ticket.")),
        riddle(("Zpráva rozdělená čárkou", "The Message Split by a Comma"),
            ("Učeň mi rozděluje pozdravy programem a tvrdí, že po rozdělení jsou dva kusy a druhý je čisté slovo. Přečti si to, než mu dovolím psát za mě zákazníkům.",
             "My apprentice splits greetings with a program and claims that there are two pieces and the second is a clean word. Read it before I let him write to customers in my name."),
            by=person("Učeň Ferda", "Freddie the Apprentice", "npc_villager"),
            question=("Ferda si je jistý. Co program vypíše?", "Freddie is certain. What does the program print?"),
            code="""
const slova = "zdravím, vás".split(",");
console.log(`${slova.length} ${slova[1].trim()}`);
""",
            answers=["2 vás", "2 zdravím", "1 vás", "3 vás"],
            hint=("Rozděluje se jen na čárce a trim odřízne mezery na krajích.", "It splits only at the comma, and trim cuts the spaces off the ends."),
            why=("Ano. Čárka udělá dva kusy a druhý po ořezání začíná rovnou slovem vás.", "Yes. The comma makes two pieces and the second, once trimmed, begins straight with vás."),
            thanks=("Dva a čisté slovo! Tak mi snad mistr svěří zákazníky. Podpis si ale nechá.", "Two and a clean word! Perhaps my master will trust me with the customers now. He keeps the signature, mind.")),
    ])
