"""Putovní divadlo Jiskra, oblast 8: Věž. Silák Vendelín odejde za světlem, které nikdy nezhasne."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r8_main", ("Představení nad oblaky", "A Show above the Clouds"),
        ("Vendelín se ztratil. Naposledy ho někdo zahlédl mířit k Věži. Arcimág Tobiáš tě naučí psát obecná kouzla, která poslouží na cokoli, a lidé z věže potřebují pomoc. "
         "Na vrcholu sídlí Generický Mág. Ten umí zahrát jakoukoli roli, a možná i tu, kterou Vendelínovi slíbili.",
         "Wendel is missing. He was last seen heading towards the Tower. Archmage Tobias teaches you to write general spells that serve anything, and the tower folk need help. "
         "At the top sits the Generic Mage. He can play any part at all, perhaps even the one Wendel was promised."))
    js.main("r8_boss", ("Mág, který hraje všechny role", "The Mage Who Plays Every Part"),
        ("Mág má šipkovou funkci, která čte násobek až při zavolání, sčítá runy pomocí reduce a předává funkci jiné funkci. V editoru kouzel (F) změň násobek, pravidlo pro slučování run nebo funkci či sílu předanou do pouzij.",
         "The Mage uses an arrow function that reads its multiplier when called, combines runes with reduce, and passes a function to another function. In the spell editor (F), change the multiplier, the rule for combining runes, or the function or strength passed to pouzij."))

    js.chain(8, SEPTAL, ("Vendelín je pryč a já mu nemám co napovídat.", "Wendel is gone and I have nothing to prompt him with."), [
        scout(("Vendelínův vzkaz na sudu", "Wendel's Message on the Barrel"),
            ("Ráno byla Vendelínova přikrývka prázdná. Na sudu u cesty zůstaly jeho paličky. Buben by neopustil ani při požáru. Běž se podívat, jestli nám na sudu nenechal vzkaz.",
             "Wendel's blanket was empty this morning. His drumsticks are on a barrel by the road. He wouldn't leave his drum in a fire. Go and see if he left us a message on the barrel."),
            ("Nechce tmu. Takže neutekl od nás, utekl od tmy. To je horší, té se nedá nic vysvětlit.",
             "He does not want the dark. So he did not run from us, he ran from the dark. That is worse, there is no reasoning with it."),
            object="barrel", prompt=("Prohlédnout sud s paličkami", "Inspect the barrel with the drumsticks"),
            found=("Do dřeva je vyryto Nechci tmu a pod tím je otisk opony.", "The words I don't want the dark are scratched into the wood. Below them is the mark of a curtain."),
            goal=("Sud u cesty do Věže", "Barrel by the road to the Tower")),
        gather(("Roztrhaný dopis", "The Torn Letter"),
            ("U cesty se válí cáry dopisu. Poznám Vendelínovo písmo, je šikmé a tečky má jako hrách. Posbírej útržky, ať vím, co nám chtěl říct.",
             "Scraps of a letter are lying by the road. I know Wendel's writing, all slanted, with dots like peas. Gather the scraps so I can see what he wanted to tell us."),
            ("Složil jsem to. Bál se, že ve tmě zapomene, jak vypadáme. Šeptal mu to mohl napovědět. Mohl jsem, a nenapověděl jsem.",
             "I have pieced it together. He was afraid he would forget our faces in the dark. A prompter could have whispered it to him. I could, and I did not."),
            object="find_papers", prompt=("Sebrat útržek", "Pick up the scrap"), notes=[
                ("Útržek: Ten pán má lampu, která nezhasne. Řekl mi, že bude svítit, dokud budu hrát.", "Scrap: The man has a lamp that never goes out. He said it will burn as long as I play."),
                ("Útržek: Kašpar mi nemůže nic říct, Echo říká jen mě. Báru to mrzí, ale nedořekne proč.", "Scrap: Kaspar cannot tell me a thing, Echo only says me. Barbara is sorry but never finishes why."),
                ("Útržek: Řekněte Šeptalovi, ať mi šeptá dál. Zítra.", "Scrap: Tell Whisper to go on whispering. Tomorrow.")],
            goal=("Útržky u cesty", "Scraps by the road")),
        hunt(("Kostlivci na cestě za lampou", "Skeletons on the Lamp Road"),
            ("Vydal se mezi stromy, kde jako naschvál straší. Prý tam zahlédl lampu. Vyčisti cestu. Půjdu za tebou a zkusím na něj zavolat, kdyby se vracel.",
             "He went into the trees, of all places, where the dead walk. He must have seen a lamp there. Clear the way. I'll follow and call out to him in case he's on his way back."),
            ("Viděl jsem ho shora. Šel vedle muže v kabátě slepeném z plakátů a ani se neotočil. Ten kabát měl na jménu prázdno.",
             "I saw him from above. He walked beside a man in a coat pasted together from posters and did not look back. Where the coat bore a name there was a blank."),
            enemy="skeleton", count=4, champion=("Stínové Páže", "Shadow Page"), strength=2.5, object="torch", goal=("Cesta za světlem", "Path towards the light")),
    ], guild=True)

    js.chain(8, person("Zvonařka Kunhuta Měděná", "Kunhuta Copper the Bell Founder", "npc_smith"),
        ("Ťukám na hrnek, než z něj piju. Jinak nevím, jaký má tón.", "I tap my cup before I drink, or I cannot know its pitch."), [
        repair(("Balvan na cestě ke zvonařce", "A Boulder on the Road to the Bell Founder"),
            ("U cesty se usadil balvan a s formou na zvon se kolem něj nedostanu. Tovaryš ho zkouší kouzlem odvalit, jenže kouzlo zazvoní a zhasne. Pomoz mu.",
             "A boulder has come to rest by the road and I can't get the bell mould past it. My apprentice tries to roll it away with a spell, but the spell rings and fizzles. Help him."),
            by=person("Tovaryš Bořek", "Bruno the Journeyman", "npc_villager"), obstacle="rock_big", prompt=("Opravit Bořkovo kouzlo", "Fix Bruno's spell")),
        defend(("Zvon pro poplach", "The Alarm Bell"),
            ("Nový zvon chladne a kostlivci se shlukují kolem, jako by čekali na první úder. Kdyby ho rozbili, Věž nebude umět křičet. Ubraň ho.",
             "The new bell is cooling and skeletons gather round as though waiting for the first strike. Break it and the Tower forgets how to shout. Hold it."),
            ("Zvon vydržel a ladí v A. Jeden kostlivec mi zazpíval B, ale to nebude přesné.",
             "The bell held and rings an A. One skeleton sang me a B, but that cannot be accurate."),
            object="event_bell", prompt=("Bránit zvon", "Guard the bell"), waves=[("skeleton", 3), ("golem", 2), ("skeleton", 3)], goal=("Chladnoucí zvon", "Cooling bell")),
    ])

    js.chain(8, person("Holubářka Vilemína Holubová", "Wilhelmina Dove the Pigeon Keeper", "npc_messenger"),
        ("Holubům mluvím ve verších, jinak nerozumějí.", "I speak to my pigeons in verse or they do not follow."), [
        gather(("Dopisy bez prostřední věty", "Letters Missing Their Middle Line"),
            ("Holubi nosí poštu a od rána v každém dopise chybí věta uprostřed. Sesbírej obálky, co poztráceli v lese, ať vím, komu se mám omluvit.",
             "The pigeons carry the post and since this morning every letter has been missing its middle line. Gather the envelopes they dropped in the woods so I know who to apologise to."),
            ("Tři vzkazy, všem chybí to samé: čí jméno to je. Komu se omluvím, když se to neví?",
             "Three messages, all missing the same thing: whose name it is. To whom do I apologise if nobody knows?"),
            object="find_letter", prompt=("Sebrat vzkaz", "Collect the message"), count=3, goal=("Vzkazy v lese", "Messages in the woods")),
        delivery(("Zpráva pro Tobiáše", "A Note for the Archmage"),
            ("Holubi se bojí letět k vrcholu, kde svítí to nezhasínající světlo. Dones arcimágovu pomocníkovi vzkaz, že okna Věže zkoušejí nové role. Dřív, než ho holubi přečtou sami.",
             "My pigeons will not fly near the top where that endless light burns. Take a note to the Archmage's helper: the Tower windows are rehearsing new parts. Before the pigeons read it themselves."),
            to=person("Tobiášův pomocník", "Tobias's Helper", "npc_teacher"), prompt=("Předat vzkaz", "Hand over the note"),
            found=("Pomocník: Okna zkoušejí? To vysvětluje, proč mě včera pozdravilo moje vlastní.", "Helper: Windows rehearsing? That explains why my own wished me good day yesterday.")),
    ])

    js.chain(8, person("Schodník Řehoř Stupeň", "Gregory Step the Stair Keeper", "npc_elder"),
        ("Každý schod spočítám nahlas. Jsou jich tisíce, tak mluvím hodně.", "I count every stair aloud. There are thousands, so I talk a lot."), [
        repair(("Kmen na cestě k Věži", "A Trunk on the Road to the Tower"),
            ("Kmen od tesařů se vzpříčil přes cestu a herci nemůžou dál. Neteř se ho snaží zvednout kouzlem, jenže nemá trpělivost a kouzlo to ví. Pomůžeš jí?",
             "A trunk from the carpenters has wedged itself across the road and the actors can't get through. My niece is trying to lift it with a spell, but she has no patience and the spell knows it. Can you help her?"),
            by=person("Neteř Zuzka", "Susie the Niece", "npc_villager"), obstacle="log", prompt=("Opravit Zuzčino kouzlo", "Fix Susie's spell")),
        cache(("Truhlička s počtem schodů", "The Stair Count Box"),
            ("Truhlička s klíči od pater je zamčená na celkový počet schodů, jak jsou za sebou v úsecích. Obsadili ji kostlivci a mně se ten součet nechce počítat nahlas.",
             "The box with the floor keys is locked on the total number of stairs across the flights. Skeletons sit on it and I do not fancy adding it aloud."),
            ("Sedí přesně. A klíč od horního patra tam je, taky jeden navíc, s oponou na uchu.",
             "Exactly right. The key to the top floor is there, and a spare one with a curtain on its bow."),
            enemy="skeleton", guards=2, prompt=("Sečíst schody na zámku", "Add up the stairs on the lock"), goal=("Truhlička s klíči", "The key box"),
            own=task(("Dostaneš počty schodů v jednotlivých úsecích. Vrať jejich součet. Pro prázdný seznam vrať 0.",
                      "You get the number of stairs in each flight. Return their total. Return 0 for an empty list."),
                entry="celkem",
                starter="function celkem(useky) {\n    return useky.reduce((s, u) => s + u);\n}\n",
                solution="function celkem(useky) {\n    return useky.reduce((s, u) => s + u, 0);\n}\n",
                tests=[show([[3, 4]], 7), show([[10]], 10), hide([[]], 0), hide([[1, 1, 1]], 3)])),
    ])

    js.chain(8, person("Sklář Prosper Čočka", "Prosper Lens the Glazier", "npc_merchant"),
        ("Všechno si prohlížím skrz čočku. Lidi taky, omlouvám se.", "I look at everything through a lens. People too, I am sorry."), [
        scout(("Lampa s cizím světlem", "The Lamp with the Strange Light"),
            ("Jedna lampa u cesty svítí i za dne a já do ní nenalil ani kapku oleje. Jdi se podívat, co v ní hoří. Jestli tam někdo hraje, nechci to slyšet.",
             "A lamp by the road burns in broad daylight and I haven't put a drop of oil in it. Go and see what's burning inside. If someone's putting on a show in there, I don't want to hear it."),
            ("Kulisy a židle pro siláka? Taková lampa mi na práci neposvítí. Ale třeba ještě někoho naláká.",
             "Scenery and a chair for a strongman? A lamp like that won't light my work. It might still lure someone in, though."),
            object="lantern_post", prompt=("Nahlédnout do lampy", "Look into the lamp"),
            found=("Ve skle lampy se míhají malované kulisy a prázdná židle. Na opěradle stojí Silák.", "Painted scenery and an empty chair flicker in the lamp glass. The chair has Strongman written on the back."),
            goal=("Lampa bez oleje", "Lamp without oil")),
        riddle(("Řazení barevných sklíček", "Sorting the Coloured Panes"),
            ("Učeň mi měl seřadit sklíčka podle velikosti a místo toho je seřadil po svém. Přečti si jeho program dřív, než je vsadím do okna pro představení.",
             "My apprentice was to put the panes in order of size and sorted them his own way instead. Read his program before I set them in the window for the show."),
            by=person("Učeň Hugo", "Hugo the Apprentice", "npc_villager"),
            question=("Hugo prohlašuje, že jsou seřazené správně. Co vypíše program?", "Hugo swears they are sorted. What does the program print?"),
            code="""
const velikosti = [10, 9, 1];
velikosti.sort();
console.log(velikosti.join(" "));
""",
            answers=["1 10 9", "1 9 10", "10 9 1", "9 10 1"],
            hint=("Bez porovnávací funkce se čísla porovnávají jako text, znak po znaku.", "Without a comparing function numbers are compared as text, character by character."),
            why=("Ano. Řadí se jako slova, proto desítka začínající jedničkou skončí před devítkou.", "Yes. They are sorted like words, so ten, which starts with a one, lands before nine."),
            thanks=("Takže deset je menší než devět! V oknech by z toho bylo pěkné divadlo.", "So ten is smaller than nine! It would make a fine show in the windows.")),
    ])

    js.chain(8, person("Zahradnice Justýna Rosa", "Justine Dew the Roof Gardener", "npc_villager"),
        ("Kytkám čtu básně. Které rostou rychleji, tvrdím nahlas.", "I read poems to my flowers. Which grow faster I say out loud."), [
        cache(("Zahradničin truhlík se semeny", "The Gardener's Seed Box"),
            ("Semena mám v truhlíku se zámkem a kostlivci si do něj udělali postel. Zažeň je a otevři, než mi ze semen vyrostou kosti místo mrkve.",
             "My seeds are in a locked trough and skeletons have made their bed in it. Drive them out and open it before bones grow from my seeds instead of carrots."),
            ("Všechny sáčky jsou suché. Jeden je nadepsaný Vendelín, opatrně s ním, asi je to hrách.",
             "Every packet is dry. One is marked Wendel, handle it with care, I think it is peas."),
            enemy="skeleton", guards=2, goal=("Truhlík se semeny", "Seed box")),
        riddle(("Funkce, která si pamatuje pět", "The Function That Remembers Five"),
            ("Vnučka mi ukázala kouzlo na zalévání, které si prý pamatuje, kolik jsme přidali. Já jí nevěřím. Podívej se, co vyjde, než jí dám vědra.",
             "My granddaughter showed me a watering spell that she says remembers how much we added. I do not believe her. See what comes out before I hand her the buckets."),
            by=person("Vnučka Hanička", "Hannah the Granddaughter", "npc_villager"),
            question=("Kolik věder vyjde dohromady?", "How many buckets come out altogether?"),
            code="""
const pridej = (a) => (b) => a + b;
const pet = pridej(5);
console.log(pet(2) + pet(3));
""",
            answers=["15", "10", "7 8", "25"],
            hint=("První volání vrátí funkci, která si pětku pamatuje. Každá z dalších volání ji použije znovu.",
                  "The first call returns a function that remembers the five. Each later call uses it again."),
            why=("Ano. pet(2) je sedm a pet(3) osm. Dvě čísla se sečtou na patnáct.", "Yes. pet(2) is seven and pet(3) eight, and the two add up to fifteen."),
            thanks=("Patnáct! Vnučka má pravdu. Teď jí bude muset někdo ta vědra taky donést.", "Fifteen! My granddaughter is right. Now somebody will have to carry the buckets for her.")),
    ])
