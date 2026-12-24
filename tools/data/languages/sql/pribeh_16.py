"""Kancelář ztracených záznamů, oblast 16: dotazy po krocích a sama ze sebe. Rozálie pozná lodičku, syna ještě ne."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")


def fill(s):
    s.main("r16_main", ("Čtyřicet let po krocích", "Forty Years, Step by Step"),
        ("Děkanka Moderna učí na Akademii skládat dlouhý dotaz z menších pojmenovaných kroků a některé kroky se opakují samy, dokud nedojdou na konec řetězu. "
         "Přesně to potřebujeme: vrátit se čtyřicet let zpátky po jednom článku a žádný nepřeskočit.",
         "At the Academy Dean Moderna teaches how to build a long query out of smaller named steps, and some steps repeat themselves until they reach the end of the chain. "
         "That is just what we need: to go forty years back one link at a time and skip none."))

    s.chain(16, OTYLIE, ("Čtyřicet let je dlouho. Pro mě i pro kávu.", "Forty years is a long time. For me and for coffee."), [
        gather(("Zápisy o Velké vodě", "Records of the Great Flood"),
            ("Z akademického sklepa vynesli zápisy od Velké vody a každý ví kousek jiného. Posbírej je, dokud je plíseň nesežere celé.",
             "Records from the Great Flood have been carried up from the Academy cellar and each one knows a different bit. Gather them before the mould eats them whole."),
            ("Takže měl dům, měl mámu a čekal na něj řádek. Jen ho nikdo nedopsal.",
             "So he had a house, he had a mother and a line was waiting for him. Nobody ever finished it."),
            object="find_papers", prompt=("Sebrat zápis", "Pick up the record"), notes=[
                ("Zápis z Polna: voda přišla v noci a odnesla mlýn a dvanáct domů.", "A Polno record: the water came at night and took the mill and twelve houses."),
                ("Lístek učně: škrtat podle seznamu domů. Kdo dům nemá, škrtá se s ním.", "An apprentice's slip: strike out by the list of houses. Whoever has no house goes with it."),
                ("Rybář: viděl jsem chlapce v člunu, držel papírovou loď.", "A fisherman: I saw a boy in a boat, holding a paper boat."),
                ("Matrika, Polno, dům u brodu: Rozálie a dítě. Jméno dítěte doplnit.", "Register, Polno, the house by the ford: Rosalie and a child. Add the child's name.")],
            goal=("Zápisy ze sklepa", "Records from the cellar")),
        riddle(("Lodičky na proudu", "Boats on the Current"),
            ("Rozálie o výročí Velké vody pouští lodičky po řece, první rok jednu, druhý dvě a tak dál. Matěj to zkusil spočítat za první čtyři roky a neví, jestli to sedí.",
             "On the anniversary of the Great Flood Rosalie sets paper boats on the river, one the first year, two the second and so on. Matthew has tried adding up "
             "the first four years and is not sure he has it right."),
            by=person("Posel Matěj Spis", "Matthew Docket the Messenger", "npc_messenger"),
            question=("Co se vypíše?", "What does it print?"),
            code="WITH RECURSIVE rok(r) AS (\n  SELECT 1\n  UNION ALL\n  SELECT r + 1 FROM rok WHERE r < 4\n)\nSELECT SUM(r) FROM rok;",
            answers=["10", "4", "15", "1"],
            hint=("Nejdřív vyrob všechna čísla jedno po druhém a teprve potom je sečti.", "First make all the numbers one after another and only then add them."),
            why=("Rekurze vyrobí 1, 2, 3 a 4, pak se zastaví, protože podmínka r < 4 už neplatí. Součet je deset.",
                 "The recursion makes 1, 2, 3 and 4, then stops because r < 4 no longer holds. The sum is ten."),
            thanks=("Deset za čtyři roky. A ona to dělá čtyřicet. Ta řeka toho už musí mít plné koryto.", "Ten in four years. And she has done it for forty. That "
            "river must be full of them.")),
        delivery(("Lodička pro Rozálii", "A Boat for Rosalie"),
            ("Bílý písař ti dá čerstvou lodičku. Odnes ji Rozálii a nic k tomu neříkej. Jen se dívej.",
             "The White Scribe will give you a fresh paper boat. Take it to Rosalie and say nothing about it. Just watch."),
            to=person("Stará Rozálie", "Old Rosalie", "npc_villager"), prompt=("Podat lodičku", "Offer the boat"),
            found=("Rozálie: Takhle ohnutý růžek skládám jen já. Kdo to udělal? Odněkud ho znám, jen mi to jméno vypadlo z hlavy.",
                   "Rosalie: Only I fold the corner like that. Who did this? I know it from somewhere, only the name has slipped out of my head.")),
    ], guild=True)

    s.chain(16, person("Student Jaromír", "Jeremy the Student", "npc_villager"),
        ("Píšu práci o nekonečnu. Zatím mám půl stránky.", "I am writing a thesis on infinity. So far I have half a page."), [
        cache(("Očíslované stránky", "Numbered Pages"),
            ("Stránky mé práce rozfoukal průvan a brouci je teď žerou v bedně. Zámek na bedně chce čísla od jedné po tolik, kolik stránek jich bylo.",
             "The draught scattered my thesis pages and beetles are now eating them in the chest. The lock on the chest wants the numbers from one up to as many pages as there were."),
            ("Stránky v pořádku. Tedy ve správném pořadí. Obsah je pořád ten samý, bohužel.",
             "The pages are in order. In the right order, anyway. The contents are still the same, alas."),
            enemy="bug", guards=3, found=("V bedně leží stránky bez čísel.", "In the chest lie pages without numbers."),
            own=task(("Tabulka mez má jediný sloupec n. Vypiš čísla od 1 do n, každé na vlastní řádek, pomocí WITH RECURSIVE.",
                      "The table mez has one column, n. Print the numbers from 1 to n, one per row, with WITH RECURSIVE."),
                starter="WITH RECURSIVE cisla(c) AS (\n  SELECT 1\n)\nSELECT c FROM cisla;\n",
                solution="WITH RECURSIVE cisla(c) AS (\n  SELECT 1\n  UNION ALL\n  SELECT c + 1 FROM cisla WHERE c < (SELECT n FROM mez)\n)\nSELECT c FROM cisla;\n",
                tests=[show_rows({"mez": table("n", [3])}, [[1], [2], [3]], ordered=True),
                       show_rows({"mez": table("n", [5])}, [[1], [2], [3], [4], [5]], ordered=True),
                       hide_rows({"mez": table("n", [1])}, [[1]], "jediná stránka", ordered=True)]),
            goal=("Bedna se stránkami", "The chest of pages")),
        repair(("Kámen cestou do knihovny", "The Stone on the Library Path"),
            ("Na cestu do knihovny spadl kus římsy a studenti chodí oklikou přes záhony. Spolubydlící to zkouší odkouzlit, ale kámen jen poskakuje na místě.",
             "A piece of the cornice has fallen on the way to the library and students are cutting across the flower beds. My roommate tries to spell it off, but "
             "the stone just hops on the spot."),
            by=person("Jaromírův spolubydlící Standa", "Jeremy's roommate Stan", "npc_villager"), obstacle="rock_big", prompt=("Opravit kouzlo spolubydlícího", "Fix "
            "the roommate's spell")),
    ])

    s.chain(16, person("Knihovnice Svatava", "Sybil the Librarian", "npc_elder"),
        ("Tiše. Nebo aspoň potichu nahlas.", "Quiet. Or at least be loud quietly."), [
        gather(("Zatoulané knihy", "Strayed Books"),
            ("Studenti vracejí knihy, kam je zrovna napadne. Posbírej je, než zmoknou, ať někdo nedostane pokutu, o které neví.",
             "Students return books wherever the fancy takes them. Gather them before the rain does, so nobody gets a fine they know nothing about."),
            ("Tři knihy o rodokmenech a jedna o tom, jak skládat papírové lodě. Ta poslední nemá nikoho zapsaného.",
             "Three books on family trees and one on folding paper boats. That last one is signed out to nobody."),
            object="find_book", prompt=("Sebrat knihu", "Pick up the book"), count=4, goal=("Odložené knihy", "The abandoned books")),
        scout(("Rodokmen zakladatelů", "The Founders' Family Tree"),
            ("Na nástěnce visí rodokmen zakladatelů Akademie a jedna větev končí prázdným rámečkem. Podívej se na něj zblízka.",
             "A family tree of the Academy's founders hangs on a notice board, and one branch ends in an empty frame. Look at it closely."),
            ("Aha, zakladatel nedopsal vlastního syna. Takové věci se dějí i bez Velké vody.",
             "Ah, the founder never wrote in his own son. Such things happen without any Great Flood."),
            object="notice_board", prompt=("Prohlédnout rodokmen", "Study the family tree"),
            found=("Poslední rámeček je prázdný, pod ním stojí jen rok a slovo syn.", "The last frame is empty, under it stand only a year and the word son."),
            goal=("Nástěnka s rodokmenem", "The family tree")),
        cache(("Zamčené mapy", "The Locked Maps"),
            ("Truhlu se starými mapami hlídají kostlivci. Nevím, kdo je tam dal, ale za jejich služby nikdo neplatí. Vyžeň je a otevři ji.",
             "Skeletons guard the chest of old maps. I do not know who put them there, but nobody pays them. Drive them off and open it."),
            ("Mapa Polna před vodou. Brod, mlýn, dům s modrými vraty. Tady bydlela Rozálie.",
             "A map of Polno before the water. The ford, the mill, a house with a blue gate. Rosalie lived here."),
            enemy="skeleton", guards=3, goal=("Truhla s mapami", "The map chest")),
    ])

    s.chain(16, person("Vrátný Oskar", "Oswald the Porter", "npc_guard"),
        ("Studenty poznám po kroku. Profesory po kašli.", "I know students by their step. Professors by their cough."), [
        hunt(("Inkoustová kaňka", "The Ink Blot"),
            ("Ze sklepa vylezla kaňka velká jako káď a s ní několik menších. Profesoři tvrdí, že je to experiment. Já tvrdím, že je na podlaze.",
             "A blot as big as a tub has crawled out of the cellar with several smaller ones. The professors say it is an experiment. I say it is on my floor."),
            ("Kaňka je pryč. Na podlaze po ní zbyl otisk, který vypadá jako písmeno. Utřel jsem ho, než se někdo začne ptát jaké.",
             "The blot is gone. It left a mark on the floor shaped like a letter. I wiped it before anybody asked which."),
            enemy="slime", count=4, champion=("Kaňka", "Blot"), strength=3.7, goal=("Sklep Akademie", "The Academy cellar")),
        delivery(("Křída pro děkanku", "Chalk for the Dean"),
            ("Děkanka vypsala celou tabuli a poslala mě pro křídu. Já od dveří nemůžu, odneseš jí ji?",
             "The Dean has filled the whole board and sent me for chalk. I cannot leave my door, will you take it to her?"),
            to=person("Děkanka Moderna", "Dean Moderna", "npc_ada"), prompt=("Podat křídu", "Hand over the chalk"),
            found=("Moderna: Výborně. Chyběl mi poslední krok a teď ho mám čím napsat.",
                   "Moderna: Excellent. I was missing the last step and now I have something to write it with.")),
    ])

    s.chain(16, person("Kuchařka Apolena", "Polly the Cook", "npc_baker"),
        ("Recept má kroky. Když jeden přeskočíš, je z toho kaše.", "A recipe has steps. Skip one and you get porridge."), [
        defend(("Skřeti na sýr", "Goblins after the Cheese"),
            ("Skřeti si myslí, že akademické zásoby, co mám složené venku, jsou jejich. Zapal lampu a ani jeden se nedostane k sýru.",
             "The goblins think the Academy stores I have stacked outside are theirs. Light the lamp and let not one get at the cheese."),
            ("Sýr je zachráněný. Spočítala jsem ho. Dvakrát.",
             "The cheese is saved. I have counted it. Twice."),
            object="barrel", prompt=("Zapálit lampu a bránit zásoby", "Light the lamp and guard the stores"),
            waves=[("goblin", 4), ("goblin", 4), ("bandit", 3)], goal=("Složené zásoby", "The stacked stores")),
        repair(("Vůz s moukou", "The Flour Wagon"),
            ("Vůz s moukou se zasekl na cestě ke kuchyni. Pomocnice na něj zkouší kouzlo, ale vůz se točí a mouka lítá po celém dvoře.",
             "The flour wagon is jammed on the way to the kitchen. My help tries a spell, but the wagon spins and flour flies all over the yard."),
            by=person("Apolenina pomocnice Dáša", "Polly's help Daisy", "npc_villager"), obstacle="cart", prompt=("Opravit Dášino kouzlo", "Fix Daisy's spell")),
    ])
