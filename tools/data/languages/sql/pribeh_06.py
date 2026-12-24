"""Kancelář ztracených záznamů, oblast 6: výpovědi se porovnají a vyjde, že v archivu byl někdo pátý."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
MATEJ = person("Posel Matěj Spis", "Matthew Docket the Messenger", "npc_messenger")


def fill(s):
    s.main("r6_main", ("Stín nad Propastí", "The Shadow over the Abyss"),
        ("Strážkyně Vesna hlídá římsy nad Propastí. Dole čeká Stín v Propasti a jeho kouzla sahají na místa, kde už nic není. "
         "Kancelář tu porovnává čtyři výpovědi o jedné noci. Pomoz lidem z říms a nauč se hledat i to, co v jedné tabulce chybí.",
         "Warden Vesna guards the ledges above the Abyss. Below waits the Shadow in the Abyss, and its spells reach for places where nothing is any more. "
         "Here the Office compares four accounts of one night. Help the ledge folk and learn to find even what is missing from a table."))
    s.main("r6_boss", ("Stín, který ukazuje vedle", "The Shadow that Points Astray"),
        ("Stín útočí tím, co si dohledá v tabulce: ranou podle jména, celou haldou ran a úderem z jednoho vybraného řádku. Stiskni F a rozbij je. Dej mu volbu, "
        "která se nikde nenajde, vyprázdni haldu, nebo vyber jiný řádek.",
         "The Shadow attacks with what it looks up in a table: a blow by name, a whole heap of wounds and a strike from one chosen row. Press F and break them. Give "
         "it a choice that is found nowhere, empty the heap, or pick another row."))

    s.chain(6, OTYLIE, ("Třetí brýle jsou na lidi. Když lidé lžou, zamlží se mi.", "The third pair is for people. When they lie, it fogs up."), [
        delivery(("Co viděla notářka", "What the Notary Saw"),
            ("Judita Pečetní nikdy nelže, takže s ní začneme. Dones jí otázku na papíře: co viděla v noci na neděli? Nemá jinou možnost než mlčet, nebo říct pravdu.",
             "Judith Seal never lies, so we start with her. Take her the question on paper: what did she see on Saturday night? Her only choices are silence or the truth."),
            to=person("Notářka Judita Pečetní", "Judith Seal the Notary", "npc_villager"), prompt=("Předat otázku", "Hand over the question"),
            found=("Judita: Po půlnoci se v archivu svítilo. Ano, jistě. To, co bylo v okně potom, mlčím.",
                   "Judith: After midnight there was a light in the archive. Yes, I am sure. About what stood in the window next, I say nothing.")),
        scout(("Hvězdářův zápisník", "The Astronomer's Notebook"),
            ("Augustin Kruh si zapisuje hvězdy, co nikdo jiný nevidí, a s nimi hodinu. Nechal zápisník na pultíku. Přečti v něm noc na neděli.",
             "Augustine Circle writes down stars nobody else sees, and the hour with them. He left his notebook on a lectern. Read Saturday night in it."),
            ("Bílá lucerna v půl jedné. Augustin má jasno v hodinách jako nikdo, hvězdy neposouvá. Takže Kolek byl tou dobou pryč a v archivu někdo zůstal.",
             "A white lantern at half past midnight. Nobody keeps hours like Augustine, he does not move stars. So Peg was gone by then and somebody stayed in the archive."),
            object="event_lectern", prompt=("Nalistovat noc na neděli", "Turn to Saturday night"),
            found=("Augustin: Půl hodiny po půlnoci vyšla z archivu bílá lucerna a šla k horám. Nad Orlem byla nová hvězda, taky bílá.",
                   "Augustine: Half an hour past midnight a white lantern left the archive and went towards the hills. A new star stood above the Eagle, white too."),
            goal=("Hvězdářův pultík", "The astronomer's lectern")),
        riddle(("Kolik klíčníků tam bylo", "How Many Keyholders Were There"),
            ("Vypsal jsem si všechny čtyři klíčníky a k tomu, kde kdo byl po půlnoci. Kolik z nich bylo v archivu, když se tam svítilo? Spočítej to, já si to napíšu na rukáv.",
             "I have listed all four keyholders and next to them where each was after midnight. How many of them were in the archive while the light burned? Work it "
             "out, I will write it on my sleeve."),
            by=MATEJ,
            question=("Co dotaz vypíše?", "What does the query print?"),
            code="SELECT COUNT(p.jmeno) FROM klicnici k\nLEFT JOIN pobyt p\n  ON p.jmeno = k.jmeno AND p.kde = 'archiv';",
            tables={"klicnici": table("jmeno", ["Kolek"], ["Váha"], ["Pečetní"], ["Kruh"]),
                    "pobyt": table("jmeno kde", ["Kolek", "doma"], ["Váha", "krám"], ["Pečetní", "okno"], ["Kruh", "věž"])},
            answers=["0", "4", "NULL", "1"],
            hint=("Kdo nemá v druhé tabulce pár, dostane NULL. A COUNT nad sloupcem takové hodnoty nepočítá.",
                  "Whoever finds no partner in the second table gets NULL. And COUNT over a column does not count those."),
            why=("Nikdo z nich v archivu nebyl. Řádky jsou čtyři, ale žádný nepřinesl jméno, které by se dalo spočítat.",
                 "None of them was in the archive. There are four rows, but none brought a name to be counted."),
            thanks=("Nula. A přitom se tam svítilo. Píšu si tučně na rukáv: v archivu byl pátý.", "Nought. And yet the light was burning. I am writing it in bold on "
            "my sleeve: there was a fifth in the archive.")),
    ], guild=True)

    s.chain(6, person("Lanař Servác", "Servace the Rope Maker", "npc_merchant"),
        ("Pletu lana tak pevná, že unesou i špatné svědomí.", "I twist ropes strong enough to hold a guilty conscience."), [
        repair(("Trám před lany", "The Beam before the Ropes"),
            ("Na cestě k mým lanům leží trám a nikdo se k nim nedostane. Učeň má na trám kouzlo a tvrdí, že za chybu může trám.",
             "A beam lies on the way to my ropes and nobody can get to them. My apprentice has a spell for it and claims the fault is in the beam."),
            by=person("Servácův učeň Čenda", "Servace's apprentice Charlie", "npc_villager"), obstacle="log", prompt=("Opravit Čendovo kouzlo", "Fix Charlie's spell")),
        cache(("Lana pro horolezce", "Ropes for the Climbers"),
            ("Bednu s lany mám plnou, jenže na ní sedí kostlivci a horolezci šplhají bez lan. Na zámku je seznam, kdo lano dostal. Otevře se, jen když se ukážou ti, "
            "na které se nedostalo.",
             "My rope chest is full, but skeletons sit on it and climbers go without. The lock holds a list of who got a rope. It only opens when it shows those who got none."),
            ("Kostlivci odešli a lana jsou v kruhu. Teď aspoň vím, komu je nesu. Jedno kolo zůstalo navíc, pro toho pátého.",
             "The skeletons have gone and the ropes are coiled. Now I know whom I am taking them to. One coil is left over, for that fifth one."),
            enemy="skeleton", guards=3, found=("Nad bednou visí lístek s holým jménem a pod ním nic. Takové lano si někdo nevyzvedl.",
                "A slip hangs over the chest with a bare name and nothing under it. Somebody never collected that rope."),
            own=task(("Tabulka lezci má sloupec jmeno, tabulka lana má sloupec komu. Vypiš jména lezců, kteří žádné lano nedostali.",
                      "The table lezci (climbers) has the column jmeno, the table lana (ropes) has the column komu (for whom). Print the climbers who got no rope."),
                starter="SELECT jmeno\nFROM lezci\nJOIN lana ON lana.komu = lezci.jmeno;\n",
                solution="SELECT jmeno\nFROM lezci\nLEFT JOIN lana ON lana.komu = lezci.jmeno\nWHERE lana.komu IS NULL;\n",
                tests=[show_rows({"lezci": table("jmeno", ["Vít"], ["Ema"]), "lana": table("komu", ["Vít"])}, [["Ema"]]),
                       show_rows({"lezci": table("jmeno", ["Filip"], ["Jan"], ["Eva"]), "lana": table("komu", ["Jan"])}, [["Filip"], ["Eva"]]),
                       hide_rows({"lezci": table("jmeno", ["Pavel"]), "lana": table("komu", ["Pavel"])}, [], "všichni mají lano")]),
            goal=("Bedna s lany", "The rope chest")),
    ])

    s.chain(6, person("Sběračka ozvěn Melánie", "Melanie the Echo Gatherer", "npc_ada"),
        ("Ozvěny si neberou nic, co už někdo neřekl.", "Echoes take nothing that somebody has not already said."), [
        scout(("Jméno z propasti", "A Name from the Abyss"),
            ("Když jsem křikla do propasti, vrátilo se mi jméno, které jsem nikdy neříkala. Od té doby se vrací od jednoho balvanu. Stoupni si k němu a poslechni, "
            "ať vím, že mi nehrabe.",
             "When I shouted into the abyss a name came back that I never said. Ever since it has been coming back off one boulder. Stand by it and listen, I want "
             "to know I am not going mad."),
            ("Prokop. A ty říkáš, že je to pekař od vás z vesnice. Tak ta ozvěna má paměť lepší než královské knihy.",
             "Prokop. And you say he is a baker back in the village. So the echo has a better memory than the royal books."),
            object="rock_big", prompt=("Naslouchat u balvanu", "Listen at the boulder"),
            found=("Od balvanu se vrací hlas, zřetelně a třikrát: Prokope, Prokope, Prokope.",
                   "A voice comes back off the boulder, clearly and three times: Prokop, Prokop, Prokop."),
            goal=("Balvan s ozvěnou", "The echoing boulder")),
        gather(("Krystaly s ozvěnou", "Echo Crystals"),
            ("Ozvěny se chytají do krystalů a ten, kdo tu dělal nepořádek, mi je rozházel po okolí. Posbírej je, ať mám do čeho nalovit.",
             "Echoes catch in crystals, and whoever made a mess here has flung mine all about. Gather them so I have something to catch them in."),
            ("Pět krystalů, pět hlasů. Jeden z nich zpívá uspávanku a uprostřed ztichne, jako když dojde dech.",
             "Five crystals, five voices. One of them sings a lullaby and goes quiet in the middle, like somebody out of breath."),
            object="crystal_2", prompt=("Vzít krystal", "Take the crystal"), count=5, goal=("Rozházené krystaly", "Scattered crystals")),
    ])

    s.chain(6, person("Netopýrář Cyril", "Cyril the Bat Keeper", "npc_elder"),
        ("Netopýři chodí domů po hlavě. Já občas taky.", "Bats come home upside down. So do I, now and then."), [
        hunt(("Noční Kmotr", "The Night Godfather"),
            ("Obří brouk se usadil tam, kde moji netopýři přespávají, a oni se bojí vrátit. Chudáci visí na stromě a plačou. Vyžeň ho i se vším jeho rodem.",
             "A giant beetle has settled where my bats roost and they dare not go back. The poor things hang in a tree and weep. Drive him out with all his kin."),
            ("Netopýři doma. Kmotr utekl. Na kameni po něm zbyla jen vyškrábaná řádka, jako by si psal poznámky.",
             "The bats are home. Godfather has fled. All that remains is a line scratched on a stone, as if he had been taking notes."),
            enemy="bug", count=4, champion=("Noční Kmotr", "The Night Godfather"), strength=2.6, goal=("Netopýří nocoviště", "The bat roost")),
        repair(("Balvan po Kmotrovi", "The Godfather's Boulder"),
            ("Kmotr za sebou nechal balvan přesně tam, kudy chodím. Můj synovec ho chce odkouzlit, ale kouzlo počítá něco úplně jiného, než chce.",
             "Godfather left a boulder right where I walk. My nephew wants to spell it away, but his spell does a completely different sum from the one he wants."),
            by=person("Synovec Tadeáš", "Nephew Thaddeus", "npc_villager"), obstacle="rock_big", prompt=("Opravit Tadeášovo kouzlo", "Fix Thaddeus's spell")),
    ])

    s.chain(6, person("Houslista Leopold", "Leopold the Fiddler", "npc_merchant"),
        ("Hraju, co slyším. Poslední dobou slyším divné věci.", "I play what I hear. Lately I hear odd things."), [
        delivery(("Struna pro strážkyni", "A String for the Warden"),
            ("Strážkyně Vesna mi půjčila svou loutnu a já jí ji vracím se strunou navíc. Odnes jí strunu, ať ví, že na ni nehraju potmě.",
             "Warden Vesna lent me her lute and I return it with a spare string. Take her the string so she knows I do not play it in the dark."),
            to=person("Strážkyně Vesna", "Warden Vesna", "npc_guard"), prompt=("Předat strunu", "Hand over the string"),
            found=("Vesna: Ta ukolébavka, kterou Leopold hraje? V noci ji tu jeden bledý pán zpíval sám pro sebe. Řekni mu, ať ji hraje ve dne.",
                   "Vesna: That lullaby Leopold plays? A pale gentleman sang it here to himself at night. Tell him to play it by daylight.")),
        defend(("Koncert na lavičce", "A Concert on the Bench"),
            ("Chci zahrát tu ukolébavku nahlas, třeba si ji někdo pozná. Jenže vlkům se hudba nelíbí a skřetům ještě méně. Ubraň mě, dokud dohraju.",
             "I mean to play that lullaby out loud, somebody might know it. But wolves dislike music and goblins like it even less. Guard me till I finish."),
            ("Dohrál jsem a odněkud z dálky mi někdo zahvízdal konec. Jen tu mezeru uprostřed nevyplnil.",
             "I finished, and somebody far off whistled the ending back. Only he left the gap in the middle."),
            object="bench", prompt=("Naladit a bránit houslistu", "Tune up and guard the fiddler"),
            waves=[("goblin", 3), ("wolf", 3), ("goblin", 2)], goal=("Houslistova lavička", "The fiddler's bench")),
    ])

    s.chain(6, person("Ševkyně Bohunka", "Bonnie the Shoemaker", "npc_baker"),
        ("Šiju boty na míru. Jedny tu čekají na nohy, které neznám.", "I make shoes to measure. One pair waits for feet I do not know."), [
        repair(("Vůz s kůžemi", "The Cart of Hides"),
            ("Vůz s kůžemi mi uvázl a vůl se urazil. Sestra má na vůz kouzlo, jenže jí kolo zmizí v dýmu a jinak nic.",
             "My cart of hides is stuck and the ox is offended. My sister has a spell for it, but the wheel only vanishes in smoke and nothing else happens."),
            by=person("Bohunčina sestra Šárka", "Bonnie's sister Sharon", "npc_ada"), obstacle="cart", prompt=("Opravit Šárčino kouzlo", "Fix Sharon's spell")),
        cache(("Kopyta v truhle", "The Lasts in the Chest"),
            ("Kopyta na míru mám v truhle a od té doby, co z propasti fouká, v ní bydlí skřeti. Vyžeň je a otevři zámek, ať můžu šít.",
             "My lasts are in a chest, and since the draught from the abyss began goblins live in it. Chase them out and open the lock so I can sew."),
            ("Kopyta suchá a navíc jedno malé, dětské. Je na něm křídou E. Kdo ho tu nechal, to nevím, ale ušiju k němu druhé.",
             "The lasts are dry and there is one extra, a small child's one. An E is chalked on it. I do not know who left it, but I will make its partner."),
            enemy="goblin", guards=2, goal=("Truhla s kopyty", "The chest of lasts")),
    ])
