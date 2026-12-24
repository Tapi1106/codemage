"""Velký turnaj Sedmi praporů, oblast 11: Město hlaviček."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

LOJZIK = person("Panoš Lojzík", "Louie the Squire", "npc_villager")


def fill(c):
    c.main("r11_main", ("Tábor ve čtvrtích", "The Camp in the Quarters"),
        ("Turnaj se přestěhoval do Města Hlaviček, kde má každá čtvrť vlastní soubor a ulice mezi nimi vedou přes dohodnutá jména. Finalisté tu bydlí po čtvrtích "
         "a nikdo neví, kdo komu nahlásil pořadí zápasů. Starostka Ota chce, aby se čtvrti domluvily dřív, než se pořadí domluví samo.",
         "The tourney has moved into the City of Headers, where every quarter has its own file and the streets between them run on agreed names. The finalists lodge by quarter "
         "and nobody knows who told whom the order of the bouts. Mayor Ota wants the quarters to agree before the order agrees itself."))

    c.chain(11, LOJZIK, ("Účty mi vypadávají z kapes, tak si je přišívám ke košili.", "My bills keep falling out of my pockets, so I stitch them to my shirt."), [
        scout(("Tabule v obou čtvrtích", "Two Boards in Two Quarters"),
            ("Ve dvou čtvrtích visí pořadí zápasů a neshodují se. Buď jeden pisatel neumí počítat, nebo jeden pracuje pro Pankráce. Jdi se podívat na tabuli v tiché čtvrti.",
             "The bout order hangs in two quarters and they do not agree. Either one writer cannot count or one works for Pancras. Go and see the board in the quiet quarter."),
            ("Takže druhá tabule je pozdější a má nové jméno na mé místo. To já si v účtu nepíšu. Někdo mi ho dopsal.",
             "So the second board is newer and has a new name where mine stood. I did not write that on my bill. Somebody added it."),
            object="notice_board", prompt=("Porovnat tabuli", "Compare the board"),
            found=("Na tabuli je jméno Lojzík přepsané na Pankrác a pod tím kurz sto ku jedné.", "Louie's name has been written over with Pancras and odds of a hundred to one below."),
            goal=("Tabule v tiché čtvrti", "The quiet quarter board")),
        cache(("Skříňka čtvrtí", "The Quarter Box"),
            ("Pečetě čtvrtí, bez nichž žádná listina neplatí, někdo zamkl do skříňky mezi stromy. Hlídají ji lapkové. Zažeň je a otevři ji.",
             "Somebody has locked the quarter seals, without which no list is valid, in a box among the trees. Bandits guard it. Drive them off and open it."),
            ("Tři pečetě jsou v pořádku, čtvrtá chybí a je nahrazená voskem s usměvavou tváří. To už není jen sázení, to je falšování.",
             "Three seals are intact, the fourth is missing and replaced by wax with a smiling face. That is not betting any more, that is forgery."),
            enemy="bandit", guards=3, goal=("Skříňka s úředními pečetěmi", "The official seal box")),
        defend(("Obrana účtu", "Defending the Bill"),
            ("Pankrácovi muži si přišli pro účet, na kterém mám všechny výsledky. Zeptali se zdvořile dvakrát, potřetí už přijdou s holemi. Ubraň mě i účet.",
             "Pancras's men have come for the bill holding all my results. They asked politely twice and the third time come with sticks. Defend me and the bill."),
            ("Účet je celý a já taky, i když se mi trochu třesou nohy. Tohle jde do soudu, nebo aspoň k Tří žejdlíkům.",
             "The bill is whole and so am I, though my legs are shaking. This goes to court, or at least to the Three Tankards."),
            object="bench", prompt=("Sednout si na účet a bránit", "Sit on the bill and defend"), waves=[("bandit", 3), ("goblin", 3), ("bandit", 2)],
            goal=("Lavička s účtem u cesty", "The roadside bench with the bill")),
    ], guild=True)

    c.chain(11, person("Notářka Simona", "Simone the Notary", "npc_teacher"),
        ("Každý list opatřím pečetí, i nákupní seznam.", "I seal every sheet, even my shopping list."), [
        riddle(("Jméno v jiné čtvrti", "A Name in Another Quarter"),
            ("Sepsala jsem pravidlo pro dvě čtvrti, ale nevím, která odpověď vyjde. Ověř mi to před pečetí.",
             "I wrote a rule for two quarters but I do not know which answer comes out. Check it before I seal."),
            by=person("Notářka Simona", "Simone the Notary", "npc_teacher"),
            question=("Jak se vypíše výsledek porovnání obou zápisů?", "How does the program print the result of comparing the two records?"),
            code="""
var a = new Zaznam("Lojzík", 3);
var b = new Zaznam("Lojzík", 3);
Console.WriteLine(a == b);

record Zaznam(string Jmeno, int Poradi);
""",
            answers=["True", "False", "true"],
            hint=("Záznam porovnává obsah svých polí, ne to, jestli jde o tentýž kousek paměti.", "A record compares the contents of its fields, not whether it is the same piece of memory."),
            why=("Záznamy mají stejné hodnoty, takže == vrátí true. Console.WriteLine vypíše logickou hodnotu jako True s velkým T.",
                 "The records have equal values, so == returns true. Console.WriteLine prints the Boolean value as True with a capital T."),
            thanks=("Shodují se. Pečetím. Ačkoli tu druhou kopii bych raději viděla spálenou.", "They match. I seal it. Though I would rather see the second copy burnt.")),
        delivery(("Zápis pro starostku", "A Record for the Mayor"),
            ("Vezmi starostce ověřený zápis o dvou pořadích, ať ví, že někdo psal dvakrát. Neohýbej ho, já pečetím na rovném.",
             "Take the mayor the verified record of the two orders so she knows someone wrote twice. Do not fold it, I seal only flat paper."),
            to=person("Starostčin sluha Kamil", "Kamil the Mayor's Man", "npc_messenger"), prompt=("Předat zápis", "Hand over the record"),
            found=("Kamil: Paní starostka prý svolává čtvrti na zítřek a přinesla si sýr, aby to vydržela.",
                   "Kamil: Her Worship is calling the quarters together tomorrow and has brought cheese to see her through.")),
        repair(("Kmen na cestě k radnici", "A Fallen Tree on the Road to the Town Hall"),
            ("Kmen zahradil cestu na radnici, a teď nám tam nedojde ani jediný list. Úředník má kouzlo se statickou metodou, ale volá ji špatně. Ukaž mu, jak ji použít.",
             "A fallen tree has cut off the road to the town hall, and now we can't get a single page through. The clerk has a spell with a static method, but he's calling it incorrectly. Show him how to use it."),
            by=person("Úředník Vladimír", "Vladimir the Clerk", "npc_merchant"), obstacle="log", prompt=("Opravit Vladimírovo kouzlo", "Fix Vladimir's spell"),
            own=task(("Vrať číslo na dvojnásobek pomocí statické metody Dvoj.", "Return the number doubled using the static method Dvoj."),
                entry="Dvojnasobek",
                starter=code("""
                    int Dvojnasobek(int x) => Pomoc.Dvoj(x) + 1;

                    static class Pomoc
                    {
                        public static int Dvoj(int x) => x * 2;
                    }
                """),
                solution=code("""
                    int Dvojnasobek(int x) => Pomoc.Dvoj(x);

                    static class Pomoc
                    {
                        public static int Dvoj(int x) => x * 2;
                    }
                """),
                tests=[show([4], 8), show([10], 20), hide([0], 0), hide([-3], -6)])),
    ])

    c.chain(11, person("Mostař Zikmund", "Sigmund the Bridge Keeper", "npc_guard"),
        ("Mosty přejíždím jen po pravé straně, a to i pěšky.", "I cross bridges only on the right, even on foot."), [
        gather(("Kopie pozvánek", "Copied Invitations"),
            ("Cestou podél vody se válí kopie pozvánek s jiným pořadím. Posbírej je, než si je finalisté přečtou a půjdou bojovat v noci.",
             "Copies of invitations with another order litter the path by the water. Gather them before finalists read them and turn up to fight at night."),
            ("Všechny, čtyři, se stejnou chybou v datu. Kdo dělá kopie, kopíruje i chyby. To je jako otisk prstu.",
             "All four with the same mistake in the date. Whoever copies copies mistakes too. That is as good as a fingerprint."),
            object="find_letter", prompt=("Sebrat pozvánku", "Pick up the invitation"), count=4, goal=("Pozvánky u vody", "Invitations by the water")),
        hunt(("Výběrčí falešného mýta", "The Bogus Toll Collectors"),
            ("U cesty k vodě vybírá mýto parta se sázkovými lístky. Jejich šéf mýto bere i od koní. Zastav je.",
             "A gang with betting slips levies a toll on the way to the water. Their chief takes it even from horses. Stop them."),
            ("Mýto zrušeno. Koni vrátím peníze, jestli je přijme.", "The toll is abolished. I shall refund the horse, if it will take it."),
            enemy="bandit", count=3, champion=("Mýtný Kurzík", "Toll Little Kurz"), strength=2.9, goal=("Falešné mýto u cesty", "The bogus roadside toll")),
    ])

    c.chain(11, person("Zeměměřička Jindřiška", "Henrietta the Surveyor", "npc_ada"),
        ("Měřím vzdálenosti krokem a pokaždé mi vyjde jinak.", "I measure distances in paces and get a different answer every time."), [
        repair(("Balvan na hranici čtvrtí", "The Boulder on the Boundary"),
            ("Balvan leží přesně na hranici čtvrtí a obě radnice ho nechtějí. Učeň kouzlí, ale balvan se posune vždycky jen na tu druhou stranu hranice a zpátky. Napravit.",
             "A boulder lies right on the boundary and neither town hall wants it. My apprentice is casting, but the boulder only shifts over the boundary and back again. Correct him."),
            by=person("Učeň Štěpánek", "Little Stephen", "npc_villager"), obstacle="rock_big", prompt=("Opravit Štěpánkovo kouzlo", "Fix Stephen's spell")),
        cache(("Mapa tábora", "The Camp Map"),
            ("Mapu tábora s vyznačenými stany finalistů mi ukradli a schovali do truhly. Hlídají ji kostlivci. Vrať ji, než se někdo ztratí schválně.",
             "My camp map marking the finalists' tents was stolen and put in a chest, guarded by skeletons. Recover it before someone gets lost on purpose."),
            ("Mapa je tu a někdo na ni kreslil šipky ke skladu. To tam včera nebylo. Sklady, tam se bude jít.",
             "The map is here with arrows drawn to the warehouses. They were not there yesterday. So the warehouses it is."),
            enemy="skeleton", guards=3, found=("Na mapě jsou nakreslené šipky ke skladům a u nich úsměvavá tvář.", "Arrows to the warehouses are drawn on the map, with a smiling face beside them."),
            goal=("Truhla s mapou", "The map chest")),
    ])

    c.chain(11, person("Strážný Prokop", "Prokop the Watchman", "npc_knight"),
        ("Hodiny hlásím nahlas i tehdy, když nikdo neposlouchá.", "I call the hours aloud even when nobody is listening."), [
        defend(("Pochodeň noční hlídky", "The Night Watch Torch"),
            ("V noci se k finalistům snaží dostat podivná družina s jejich novými zbraněmi. Nepusť je dovnitř, ani když se tváří jako příbuzní.",
             "At night a strange company tries to reach the finalists carrying their new weapons. Do not let them in, even if they look like relatives."),
            ("Odešli a nechali tu dva meče, oba stejné. Jeden je tupý jako lžíce. Ten druhý ne.",
             "They left behind two swords, both alike. One is blunt as a spoon. The other is not."),
            object="torch", prompt=("Zapálit pochodeň na hlídce", "Light the watch torch"), waves=[("bandit", 3), ("skeleton", 2), ("bandit", 3)],
            goal=("Místo noční hlídky", "The night watch post")),
        gather(("Ztracené záznamy hlídky", "The Lost Watch Records"),
            ("Ztratil jsem lístky, kam píšu, kdo kdy prošel. Posbírej je, jinak si budu muset vzpomenout, jestli jsem včera počítal lidi, nebo ovce.",
             "I've lost the slips where I write down who passed and when. Gather them up, or I'll have to remember whether I was counting people or sheep yesterday."),
            ("Takže někdo prošel dvakrát ve stejnou chvíli. Buď má dvojče, nebo dvojí kopii.",
             "So someone passed twice at the same minute. Either they have a twin, or a second copy."),
            object="find_papers", prompt=("Sebrat lístek", "Pick up the slip"), count=3, goal=("Poházené záznamy stráže", "The scattered watch records")),
    ])
