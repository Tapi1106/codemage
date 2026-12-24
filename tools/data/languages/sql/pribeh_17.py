"""Kancelář ztracených záznamů, oblast 17: Rada zapíše Emila a Rozálie dozpívá ukolébavku."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
PISAR = person("Bílý písař", "The White Scribe", "npc_monk")

BEZ_DOMU = "SELECT jmeno, dum FROM obyvatele"


def fill(s):
    s.main("r17_main", ("Kniha, která nezapomíná", "The Book that Does Not Forget"),
        ("Rada zasedá v Síni Mistrů a chce knihu, ze které se už nikdo potichu neztratí. Potřebuje tabulky, které si samy hlídají pravidla, deník, kam se zapíše "
        "každá změna, a přehledy, ve kterých je chyba hned vidět. "
         "A potřebuje jedno jméno, které do ní zapíše jako první.",
         "The Council sits in the Hall of Masters and wants a book nobody can quietly vanish from. It needs tables that keep their own rules, a log that takes down "
         "every change and overviews where a fault shows at once. "
         "And it needs one name to write into it first."))

    s.chain(17, OTYLIE, ("Dnes mám slavnostní brýle. Vypadají stejně jako ty ostatní.", "I am wearing my best glasses today. They look just like the others."), [
        delivery(("Pozvání pro Rozálii", "An Invitation for Rosalie"),
            ("Rada chce Rozálii slyšet, jenže nechce nechat prázdný stůl. Odnes jí pozvání a řekni, že druhý talíř smí vzít s sebou.",
             "The Council wants to hear Rosalie, but she will not leave her table empty. Take her the invitation and say the second plate may come too."),
            to=person("Stará Rozálie", "Old Rosalie", "npc_villager"), prompt=("Předat pozvání", "Hand over the invitation"),
            found=("Rozálie: Dobře. Ale talíř nesu já. A lodičky taky, ať mi na stole nezůstanou samy.",
                   "Rosalie: Very well. But I carry the plate. The boats too, I will not leave them alone on the table.")),
        scout(("Řádek bez jména", "The Line with No Name"),
            ("Kniha Rady leží otevřená na pultu. Zapisovatel do ní přenesl všechno, co jsme našli. Nahlédni, co v tom řádku chybí.",
             "The Council's book lies open on the stand. The clerk has copied in everything we found. Look what that line still lacks."),
            ("Čtyřicet osm let. Tolik mu dnes je a čtyřicet z nich nebyl v žádné knize.",
             "Forty eight. That is his age today, and for forty of those years he has been in no book."),
            object="event_lectern", prompt=("Nahlédnout do knihy", "Look into the book"),
            found=("Dům u brodu v Polnu. Matka Rozálie. Věk 48 let. Jméno:", "The house by the ford in Polno. Mother Rosalie. Age 48. Name:"),
            goal=("Pult s knihou Rady", "The Council's book stand")),
        gather(("Čtyři stopy", "Four Traces"),
            ("Jméno nikdo nezapsal, ale věci si pamatují. Sesbírej, co po tom chlapci zůstalo, a přečti si, co na tom je.",
             "Nobody wrote the name down, but things remember. Gather what the boy left behind and read what is on it."),
            ("Čtyři stopy, čtyři písmena. Pořadí ale věci neřeknou. To ví jen on.",
             "Four traces, four letters. The things will not say in what order, though. Only he knows that."),
            object="chest_wood", prompt=("Prohlédnout stopu", "Examine the trace"), notes=[
                ("List ze sešitu, který schoval Mikuláš: celá stránka jednoho písmene. i, i, i, na konci už pěkné.",
                 "The exercise book page Nicholas kept: a whole page of one letter. i, i, i, quite neat by the end."),
                ("Dětská bota od Rozálie: na patě vyšité E. Stejné E má lžička, kterou našel Hynek.",
                 "A child's boot from Rosalie: an E stitched on the heel. The spoon Harry found has the same E."),
                ("Nejstarší lodička, kterou písař nikdy nerozložil. Uvnitř mámina slova: l, ať vždycky doplaveš domů.",
                 "The oldest boat, which the Scribe never unfolded. Inside, his mother's words: l, may you always sail home."),
                ("Druhý hrnek z Rozáliina stolu. Zespodu vyškrábané m.", "The second cup from Rosalie's table. An m scratched underneath.")],
            goal=("Stopy po chlapci", "What the boy left behind")),
        riddle(("Jméno po písmenech", "A Name, Letter by Letter"),
            ("Písař si najednou vzpomněl, jak ta písmena stála na školní tabulce, a zapsal je i s čísly. Přečíst je nahlas se ale bojí. Přečti mu je ty.",
             "The Scribe suddenly remembers how the letters stood on his school slate and writes them down with numbers. But he is afraid to read them aloud. Read them to him."),
            by=PISAR,
            question=("Co se vypíše?", "What does it print?"),
            code="SELECT group_concat(pismeno, '')\nFROM (SELECT pismeno FROM stopy ORDER BY poradi);",
            tables={"stopy": table("poradi pismeno", [3, "i"], [1, "E"], [4, "l"], [2, "m"])},
            answers=["Emil", "iElm", "limE", "E,m,i,l"],
            hint=("Nejdřív se písmena seřadí podle poradi, teprve potom se slepí.", "First the letters are ordered by poradi and only then glued together."),
            why=("Vnitřní dotaz je seřadí na E, m, i, l a group_concat je s prázdným oddělovačem slepí v jedno slovo.",
                 "The inner query orders them as E, m, i, l and group_concat glues them with an empty separator into one word."),
            thanks=("Emil. Tak mi říkali doma. Rada píše a tamhle ta paní zpívá: Spi, Emílku, spi. Celé, bez mezery.",
                    "Emil. That is what they called me at home. The Council is writing and that lady over there sings: sleep, little Emil, sleep. All of it, with no gap.")),
    ], guild=True)

    s.chain(17, person("Pekař Prokop", "Baker Prokop", "npc_baker"),
        ("Od té doby, co mě zase vidí, chtějí všichni rohlíky.", "Ever since people can see me again, they all want rolls."), [
        gather(("Roznesená mouka", "The Carried-off Flour"),
            ("Mladí radní mi pytlíky s moukou roznosili po okolí, aby si na ně sedli. Posbírej je, nebo bude slavnost bez chleba.",
             "The young councillors have carried my bags of flour all over the place to sit on. Gather them or the feast will have no bread."),
            ("Mouka zpátky. A na každém pytli moje jméno. Kdo ho chce vyškrábnout, ten se upráší.",
             "The flour is back. My name on every sack. Whoever wants to scrape it off will get floury."),
            object="find_pouch", prompt=("Zvednout pytel", "Lift the sack"), count=4, goal=("Pytlíky s moukou", "The bags of flour")),
        delivery(("Bochník pro předsedkyni", "A Loaf for the Chair"),
            ("Rada zasedá od rána a hladová rada píše hlouposti. Odnes předsedkyni bochník, ať nepíše nic, co nechce.",
             "The Council has sat since morning and a hungry council writes nonsense. Take the chair a loaf so she writes nothing she does not mean."),
            to=person("Předsedkyně Rady Dagmar", "Dagmar, Chair of the Council", "npc_elder"), prompt=("Podat bochník", "Hand over the loaf"),
            found=("Dagmar: Děkuju. Zapíšu si, že pekař Prokop existuje. Pro jistotu dvakrát, ať je to v deníku.",
                   "Dagmar: Thank you. I will note that Prokop the baker exists. Twice, to be sure it is in the log.")),
    ])

    s.chain(17, person("Hajný Šimon", "Simon the Gamekeeper", "npc_guard"),
        ("Broček mě hlídá. Od té doby, co jsme se oba ztratili, mě nepustí z očí.", "Brock keeps watch over me. Since we both got lost, he will not let me out of his sight."), [
        hunt(("Smečka u Síně", "The Pack at the Hall"),
            ("K Síni táhne smečka z lesa a Broček na ni štěká tak, že se nedá zapisovat. Vede ji starý šedivý vlk.",
             "A pack from the forest is closing on the Hall and Brock barks at it so loud nobody can write. An old grey wolf leads it."),
            ("Smečka pryč. Broček je na sebe tak pyšný, že mě pustil na záchod samotného.",
             "The pack is gone. Brock is so proud of himself that he let me go to the privy alone."),
            enemy="wolf", count=4, champion=("Šedivák", "Greyback"), strength=4, goal=("Cesta k Síni", "The road to the Hall")),
        defend(("Poslední kupci", "The Last Traders"),
            ("Pár lapků ještě věří, že se dá jméno prodat, a chtějí si knihu Rady odnést s sebou. Zapal lampu u dveří a nepusť je dovnitř.",
             "A few bandits still believe a name can be sold and mean to carry off the Council's book. Light the lamp by the door and keep them out."),
            ("Kniha je celá. Jeden lapka utíkal a křičel své vlastní jméno, aby na něj nikdo nezapomněl.",
             "The book is whole. One bandit ran off shouting his own name so that nobody would forget it."),
            object="lantern_post", prompt=("Zapálit lampu a bránit dveře", "Light the lamp and guard the door"),
            waves=[("bandit", 4), ("bandit", 5), ("golem", 2)], goal=("Dveře Síně", "The Hall door")),
    ])

    s.chain(17, person("Bača Ondřej", "Andrew the Head Shepherd", "npc_elder"),
        ("Zuzana říká, že od té doby pořád počítám ovce. Počítám.", "Susanna says I have been counting sheep ever since. I have."), [
        repair(("Vůz s dárky", "The Cart of Gifts"),
            ("Vůz se sýry pro radu uvízl přede dveřmi. Zuzana na něj zkouší kouzlo, ale sýry skáčou a vůz stojí.",
             "A cart of cheeses for the Council is stuck before the door. Susanna tries a spell on it, but the cheeses jump and the cart stays."),
            by=person("Bačova žena Zuzana", "Susanna, the shepherd's wife", "npc_villager"), obstacle="cart", prompt=("Opravit Zuzanino kouzlo", "Fix Susanna's spell")),
        cache(("Truhla se zvonci", "The Chest of Bells"),
            ("Zvonce, co nám tehdy zůstaly, leží v truhle u dveří a golemové z dílny si z ní udělali stoličku. Vyžeň je a otevři ji.",
             "The bells left to us from that night lie in a chest by the door, and golems from the workshop have made a stool of it. Drive them off and open it."),
            ("Zvonce zvoní. Bělka a Strakatá přiběhly a jedna mi snědla rukáv. Matěj by to pochopil.",
             "The bells ring. Snowy and Speckle came running and one ate my sleeve. Matthew would understand."),
            enemy="golem", guards=2, goal=("Truhla se zvonci", "The bell chest")),
    ])

    s.chain(17, person("Truhlářka Zdislava", "Zdislava the Joiner", "npc_villager"),
        ("Dobrá kniha se pozná podle toho, co do ní nejde zapsat špatně.", "A good book is known by what cannot be written into it wrongly."), [
        cache(("Nová kniha obyvatel", "The New Book of Residents"),
            ("Truhla s čistou knihou chce, aby v ní každý měl dům, i když ho zatím nikdo neví. Skřeti kolem ní dělají rámus.",
             "The chest with the clean book wants everyone in it to have a house, even when nobody knows it yet. Goblins are kicking up a din round it."),
            ("Od dneška má v knize každý dům, i kdyby to byl dům zatím. Tohle mělo platit před čtyřiceti lety.",
             "From today everybody in the book has a house, even if only for the time being. That should have been the rule forty years ago."),
            enemy="goblin", guards=4, found=("V truhle leží kniha s prázdnými linkami.", "In the chest lies a book with blank ruled lines."),
            own=task(("Vytvoř tabulku obyvatele se sloupci jmeno (TEXT NOT NULL) a dum (TEXT NOT NULL, výchozí hodnota 'zatím bez domu'). Pak do ní vlož jména z tabulky prichozi.",
                      "Create the table obyvatele with the columns jmeno (TEXT NOT NULL) and dum (TEXT NOT NULL, defaulting to 'zatím bez domu'). Then insert the "
                      "names from the table prichozi."),
                starter="CREATE TABLE obyvatele (\n  jmeno TEXT,\n  dum TEXT\n);\nINSERT INTO obyvatele (jmeno)\nSELECT jmeno FROM prichozi;\n",
                solution="CREATE TABLE obyvatele (\n  jmeno TEXT NOT NULL,\n  dum TEXT NOT NULL DEFAULT 'zatím bez domu'\n);\nINSERT INTO obyvatele (jmeno)\nSELECT "
                "jmeno FROM prichozi;\n",
                tests=[show_rows({"prichozi": table("jmeno", ["Vít"], ["Hanka"])},
                                 [["Vít", "zatím bez domu"], ["Hanka", "zatím bez domu"]], check=BEZ_DOMU),
                       show_rows({"prichozi": table("jmeno", ["Prokop"])}, [["Prokop", "zatím bez domu"]], check=BEZ_DOMU),
                       hide_rows({"prichozi": table("jmeno", ["Augustin"], ["Judita"], ["Šimon"])},
                                 [["Augustin", "zatím bez domu"], ["Judita", "zatím bez domu"], ["Šimon", "zatím bez domu"]], "víc příchozích", check=BEZ_DOMU)]),
            goal=("Truhla s čistou knihou", "The chest with the clean book")),
        repair(("Trám před síní", "The Beam before the Hall"),
            ("Trám z nového patra spadl před síň a radní se nedostanou dovnitř. Učeň zkouší kouzlo, ale kláda se jen kutálí za předsedkyní.",
             "A beam from the new floor has fallen before the hall and the councillors cannot get in. My apprentice tries a spell, but the log only rolls after the chair."),
            by=person("Zdislavin učeň Ruda", "Zdislava's apprentice Rudy", "npc_villager"), obstacle="log", prompt=("Opravit Rudovo kouzlo", "Fix Rudy's spell")),
    ])
