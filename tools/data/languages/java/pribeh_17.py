"""Kávová kompanie, oblast 17: noc před podpisem zmizí poslední pytel Pamětnice."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
ROZALIE = person("Madam Levná", "Madame Bargain", "npc_merchant")
KILIAN = person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker")


def fill(j):
    j.main("r17_main", ("Smlouva pro celé království", "A Contract for the Whole Kingdom"),
        ("Rada má zítra podepsat smlouvu o stanicích po celém království, ale v noci zmizel poslední pytel Pamětnice. Johana dorazila do Síně Rady v botách od pobřeží. "
         "Kdo chce titul Arcimága, ať předloží celé dílo. Mistrová Vela ti pomůže s prvními díly.",
         "Tomorrow the Council signs the contract for stations across the whole kingdom, but in the night the last sack of Remembrancer vanished. Joanna reached the Council Hall in the boots she walked in from the coast. "
         "Whoever seeks the title of Archmage presents a whole work. Artisan Vela helps with the first pieces."))

    j.chain(17, JOHANA, ("Boty mám prošlapané. Jsou z cesty, kterou jsem šla pěšky od pobřeží.", "My boots are worn through. They are from the road I walked from the coast."), [
        scout(("Prázdné místo u dveří", "The Empty Spot by the Door"),
            ("Pytel Pamětnice stál u dveří síně a ráno tam zůstala jen kulatá stopa po dně. Bez něj zítra není co nalít Radě. Jdi se podívat, co v té stopě zbylo.",
             "The sack of Remembrancer stood by the hall doors and at dawn only a round mark remained. Without it there is nothing to pour the Council. Go see what is in the mark."),
            ("Zrnko a otisk podpatku. Ten podpatek znám. Rozálie nosí vyšší pravou botu od té doby, co si narazila kotník na Kometě.",
             "A bean and a heel print. I know that heel. Rosalie wears a higher right boot since she bruised her ankle aboard Kometa."),
            object="event_stump", prompt=("Prohlédnout stopu", "Study the mark"),
            found=("V prachu leží jedno zrnko Pamětnice a otisk bot s jedním vyšším podpatkem.", "In the dust lie one Remembrancer bean and a boot print with one higher heel."),
            goal=("Místo, kde stál pytel", "Where the sack stood")),
        gather(("Po stopách zrnek", "Following the Beans"),
            ("Pytel měl díru a zrnka jdou od dveří dál. Posbírej je a dovedou nás, kam sestra šla. Nikoho s sebou neber, chce být sama.",
             "The sack had a hole and the beans lead from the door. Gather them and they will take us where my sister went. Bring no one, she wishes to be alone."),
            ("Vedou dolů k vodě. Vaří ji sama, v malém kotlíku. To dělávala jako holka, když nemohla spát.",
             "They lead down to the water. She is brewing alone in a little kettle. She did that as a girl when she could not sleep."),
            object="crystal_1", prompt=("Sebrat zrnko", "Pick up a bean"), count=4, goal=("Zrnka na cestě", "Beans along the way")),
        delivery(("Boty od pobřeží", "The Boots from the Coast"),
            ("Vypila to sama a chce si vzpomenout sama. Dej jí tenhle vzkaz a moje ponožky od pobřeží, jsou suché. Zbytek řekne ona.",
             "She drank it alone and wants to recall alone. Give her this note and my dry coast socks. She will tell the rest."),
            to=ROZALIE, prompt=("Předat vzkaz", "Hand over the note"),
            found=("Rozálie pláče a směje se zároveň: Kometu nepotopilo moje kormidlo. Byla to bouře a ty jsi mě vytáhla za límec. Jdu zpátky.",
                   "Rosalie cries and laughs at once: My helm did not sink Kometa. It was the storm, and you dragged me out by the collar. I am coming back."),
            goal=("U vody", "By the water")),
        riddle(("Poslední účet smlouvy", "The Last Count of the Contract"),
            ("Než Rada podepíše, notářka chce vidět účet kompanie: kolik stanic má která oblast. Kilián to spočítal, ať ti to ukáže.",
             "Before the Council signs, the notary wants the company tally: stations per region. Kilian has counted, let him show you."),
            by=KILIAN,
            question=("Stanice se skupí podle oblasti. Kolik jich má hora?", "Stations group by region. How many in the mountains?"),
            code="""
void main() {
    var stanice = List.of("hora", "les", "hora", "moře");
    long hor = stanice.stream()
        .filter(s -> s.equals("hora"))
        .count();
    IO.println(hor + " z " + stanice.size());
}
""",
            answers=["2 z 4", "1 z 4", "2 z 3", "4 z 2"],
            hint=("Projdi seznam a spočítej jen slova hora. Délka je počet všech.", "Walk the list and count only hora. The size counts all."),
            why=("Přesně. Dvě hory ze čtyř stanic.", "Exactly. Two mountain stations out of four."),
            thanks=("Účet sedí. Rada se nemá čeho chytit a sestry taky ne. Sedíme spolu u jednoho stolu. Boty ti dám, šly od pobřeží až sem a teď jsou tvoje.",
                    "The count stands. The Council has nothing to pick at and neither do the sisters. We sit at one table. The boots are yours now, they walked from the coast to here.")),
    ], guild=True)

    j.chain(17, person("Mistrová Vela", "Artisan Vela", "npc_ada"),
        ("Dílo nehoním, ono si mě najde samo. Většinou v šest ráno.", "I do not chase the work, it finds me. Mostly at six."), [
        repair(("Vůz s rekvizitami", "The Cart of Fittings"),
            ("Vůz s pultem pro Radu zapadl před síní a učeň na něj volá kouzlo, které ví jen napůl. Doplň mu to.",
             "The cart with the Council's counter sank before the hall and the apprentice's spell is only half known. Finish it for him."),
            by=person("Učeň Vilík", "Willy the Apprentice", "npc_villager"), obstacle="cart", prompt=("Opravit Vilíkovo kouzlo", "Fix Willy's spell")),
        cache(("Pečeť v truhle", "The Seal in the Chest"),
            ("Pravá pečeť s hrnkem je v truhle a hlídají ji golemové, které nechali na památku padělatelé. Prolom zámek.",
             "The true mug seal is in a chest golems guard, left by the forgers as a souvenir. Break the lock."),
            ("Pečeť je v ruce. Rada s ní zítra podepíše a žádný dvojník se už neukáže.",
             "The seal is in hand. The Council will sign with it tomorrow and no twin will show again."),
            enemy="golem", guards=2,
            own=task(("Rada hlasuje. Vrať, kolik hlasů v poli je „ano“.",
                      "The Council votes. Return how many votes in the array are \"ano\"."),
                     entry="podpisu", starter="int podpisu(String[] hlasy) {\n    int n = 0;\n    for (String h : hlasy) {\n        if (h == \"ne\") n++;\n    }\n    return n;\n}\n",
                     solution="int podpisu(String[] hlasy) {\n    int n = 0;\n    for (String h : hlasy) {\n        if (h.equals(\"ano\")) n++;\n    }\n    return n;\n}\n",
                     tests=[show([["ano", "ne", "ano"]], 2), show([["ne"]], 0), hide([[]], 0)]),
            goal=("Truhla s pečetí", "The seal chest")),
    ])

    j.chain(17, person("Velmistr Rady Oldřich Kroužil", "Grandmaster Ulrich of the Council", "npc_elder"),
        ("Pečeť dávám až po třetím přečtení. Po druhém usínám.", "I seal after the third reading. After the second I nod off."), [
        defend(("Noční hlídka před podpisem", "A Night Watch before Signing"),
            ("Kdo vydělal na zapomnění, nechce, aby se podepisovalo. Ubraň vchod do síně až do svítání.",
             "Those who profited from forgetting do not want it signed. Hold the hall door until dawn."),
            ("Svítá a nikdo neprošel. Smlouva se může číst.",
             "Dawn comes and nobody got through. The contract may be read."),
            object="banner_0", prompt=("Vztyčit prapor Rady", "Raise the Council banner"),
            waves=[("bandit", 4), ("golem", 2), ("skeleton", 4), ("bandit", 4)], goal=("Vchod do síně", "The hall door")),
        hunt(("Poslední padělatel", "The Last Forger"),
            ("Jeden z padělatelů se schoval u sýpky se svými golemy a chystá se přijít s falešnou pečetí. Zastav ho.",
             "One forger hides by the granary with his golems and means to arrive with a false seal. Stop him."),
            ("Pečeť mu z ruky vypadla a rozbila se. Poslední kopie je pryč.",
             "The seal fell from his hand and broke. The last copy is gone."),
            enemy="golem", count=3, champion=("Mistr Falšík", "Master Falsely"), strength=3.8, goal=("Skrytý úkryt", "The hidden lair")),
    ])

    j.chain(17, person("Pisařka Rady Eliška Rozvrhová", "Elsie Timetable the Council Scribe", "npc_teacher"),
        ("Jednání zapisuju v pořadí, v jakém usínají radní.", "I record the session in the order the councillors nod off."), [
        gather(("Stránky smlouvy", "Pages of the Contract"),
            ("Vítr před síní rozfoukal listy smlouvy a zítra se podepisuje. Posbírej je a polož je v pořadí.",
             "The wind scattered the contract before the hall and it signs tomorrow. Gather the pages and order them."),
            ("Jsou tu i ty maminčiny dvě věty. Dám je na první stránku.",
             "The mother's two sentences are here. I shall put them on page one."),
            object="log", prompt=("Zvednout stránku", "Pick up a page"), count=3, goal=("Stránky před síní", "Pages before the hall")),
        delivery(("Zápis Velmistrovi", "Minutes for the Grandmaster"),
            ("Velmistr potřebuje zápis, ale spí v lavici. Polož mu ho na koleno, ať ho má, až se probudí.",
             "The Grandmaster needs the minutes but sleeps on the bench. Lay them on his knee so he has them on waking."),
            to=person("Velmistr Rady Oldřich Kroužil", "Grandmaster Ulrich of the Council", "npc_elder"), prompt=("Předat zápis", "Hand over the minutes"),
            found=("Velmistr otevře jedno oko: Jsme hotoví? Výborně. Podepíšu, než usnu.", "The Grandmaster opens an eye: Are we done? Excellent. I sign before I drop off.")),
    ])

    j.chain(17, person("Královská pražička Jiřina Pražanka", "Georgina Roast the Royal Roaster", "npc_baker"),
        ("Praží se sluchem. Vidět zrnko je pro začátečníky.", "Roasting is done by ear. Seeing the bean is for beginners."), [
        cache(("Poslední hrnky", "The Last Mugs"),
            ("Sto hrnků pro Radu je v bedně, kterou okupují skřeti. Bez nich by se pilo z dlaní. Otevři ji.",
             "A hundred mugs for the Council sit in a box goblins occupy. Without them one drinks from palms. Open it."),
            ("Hrnky jsou celé. Jeden má vyrytou vlnku, ten půjde sestrám.",
             "The mugs are whole. One bears a wave, that goes to the sisters."),
            enemy="goblin", guards=4, goal=("Bedna s hrnky", "The mug box")),
        repair(("Kmen před branou", "The Trunk before the Gate"),
            ("Před bránou síně leží kmen a hosté stojí venku. Můj pomocník na něj čaruje od úsvitu. Pomoz mu.",
             "A trunk lies before the hall gate and the guests wait outside. My helper has been casting since dawn. Help him."),
            by=person("Pomocník Matýsek", "Little Matt the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Matýskovo kouzlo", "Fix Matt's spell")),
    ])
