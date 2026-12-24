"""Kancelář ztracených záznamů, oblast 7: Bílý písař vymaže Matěje. Otýlie ho pozná jen podle rukávu."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
MATEJ = person("Posel Matěj Spis", "Matthew Docket the Messenger", "npc_messenger")


def fill(s):
    s.main("r7_main", ("Turnaj, kde někdo chybí", "A Tournament with Someone Missing"),
        ("Kastelánka Ilsa vede Citadelu, kde si každý rytíř staví svůj vlastní řád záznamů. V trůnním sále čeká Rytíř Dědičnosti. "
         "Inspektorka říká, že jí dnes ráno přebývá rukáv a chybí k němu člověk. Nauč se stavět tabulky s pravidly, ať v nich nic nejde ztratit potichu.",
         "Castellan Ilsa rules the Citadel, where every knight builds his own order of records. In the throne room waits the Knight of Inheritance. "
         "The inspector says she has one sleeve too many this morning and no person to go with it. Learn to build tables with rules, so nothing can be lost from them quietly."))
    s.main("r7_boss", ("Co rytíř zdědil", "What the Knight Inherited"),
        ("Rytíř útočí tím, co mu určuje tabulka: výchozím násobkem po předkovi, pláty hlídanými pravidlem CHECK a zbraní vybranou podle jména. Stiskni F a rozbij "
        "je. Uber násobek, sundej mu pláty třeba až na nulu, nebo mu podej tupou zbraň.",
         "The knight attacks with whatever a table gives him: a default multiplier from his ancestor, plates guarded by a CHECK rule and a weapon picked by name. "
         "Press F and break them. Lower the multiplier, strip his plates down to nothing, or hand him the blunt weapon."))

    s.chain(7, OTYLIE, ("Ten kluk se na mě dívá, jako bych mu dlužila snídani.", "That lad looks at me as if I owed him breakfast."), [
        scout(("Rukáv na lavici", "A Sleeve on the Bench"),
            ("Ráno mi někdo nechal na lavičce u cesty utržený rukáv popsaný drobným písmem. Nevím, čí je, a přece tu kaňku v rohu znám. "
             "Mám na nose špatné brýle, přečti mi ho ty.",
             "This morning somebody left a torn sleeve on a bench by the road, covered in tiny writing. I do not know whose it is, yet I know that blot in the corner. "
             "I have the wrong spectacles on, you read it to me."),
            ("Takže jsme spolu pracovali. Já si toho kluka nepamatuju, ty ano. Rukáv si nechám na stole, ať ráno vidím, že k němu patří ruka.",
             "So we worked together. I do not remember that lad and you do. I will keep the sleeve on my desk, so that every morning I see there is an arm that goes with it."),
            object="bench", prompt=("Přečíst rukáv", "Read the sleeve"),
            found=("Na rukávu stojí: V archivu byl pátý. Otýlie pije čaj bez cukru. Kdyby se mi něco stalo, jsem Matěj.",
                   "The sleeve says: There was a fifth in the archive. Ottilie takes her tea without sugar. If anything happens to me, I am Matthew."),
            goal=("Lavička s rukávem", "The bench with the sleeve")),
        delivery(("Snídaně pro cizince", "Breakfast for a Stranger"),
            ("Nedaleko sedí kluk bez snídaně, nikdo ho nezná a kuchař ho vyhodil. Vezmi mu chléb a mléko. A řekni mu jménem, ty to jméno přece znáš.",
             "A lad sits not far off without breakfast, nobody knows him and the cook threw him out. Take him bread and milk. And call him by name, you know it."),
            to=MATEJ, prompt=("Dát mu snídani a oslovit ho", "Give him breakfast and greet him"),
            found=("Matěj: Ty mě znáš? Vážně? Kuchař mě vyhnal, stráž mě zapsala jako tuláka a Otýlie se ptala, jestli něco nesu. Nesu. Hlad.",
                   "Matthew: You know me? Truly? The cook threw me out, the guard wrote me down as a vagrant and Ottilie asked whether I was delivering something. I am. Hunger.")),
        cache(("Rukávy v truhle", "Sleeves in the Chest"),
            ("Ten kluk má prý někde venku schovanou truhlu s popsanými rukávy z minulých dní. Na zámku chce knihu, kde se nic neztratí a každý má v kolonce, kdo je. "
             "Kostlivci si z truhly udělali gauč. Zažeň je.",
             "That lad says he has a chest of written sleeves from earlier days hidden somewhere outside. Its lock wants a book where nothing gets lost and everyone "
             "has something in the column for who they are. "
             "Skeletons are using the chest as a sofa. Chase them off."),
            ("Rukávů je tucet. Všechny stejné začátky: jsem Matěj, pracuju pro Otýlii. Teď už to vím i já, dokud to po ránu zase nezapomenu.",
             "A dozen sleeves. Every one starts the same: I am Matthew, I work for Ottilie. Now I know it too, until I forget it again by morning."),
            enemy="skeleton", guards=3, found=("Truhla je plná rukávů s datem. Poslední končí: ten pátý čte, co si píšu.",
                "The chest is full of dated sleeves. The last one ends: the fifth one reads what I write."),
            own=task(("Založ tabulku rukavy se sloupci jmeno (text, klíč) a kdo (text, který je sám „posel“, když ho nikdo nevyplní). Pak do ní z tabulky listky přidej všechna jména.",
                      "Create a table rukavy with the columns jmeno (text, the key) and kdo (text that is by itself “posel”, messenger, when nobody fills it in). "
                      "Then add every name from the table listky into it."),
                starter="CREATE TABLE rukavy (\n    jmeno TEXT PRIMARY KEY,\n    kdo TEXT\n);\nINSERT INTO rukavy (jmeno)\nSELECT jmeno FROM listky;\n",
                solution="CREATE TABLE rukavy (\n    jmeno TEXT PRIMARY KEY,\n    kdo TEXT DEFAULT 'posel'\n);\nINSERT INTO rukavy (jmeno)\nSELECT jmeno FROM listky;\n",
                tests=[show_rows({"listky": table("jmeno", ["Matěj"])}, [["Matěj", "posel"]], check="SELECT jmeno, kdo FROM rukavy"),
                       show_rows({"listky": table("jmeno", ["Matěj"], ["Ferda"])}, [["Matěj", "posel"], ["Ferda", "posel"]], check="SELECT jmeno, kdo FROM rukavy"),
                       hide_rows({"listky": table("jmeno")}, [], "žádný lístek", check="SELECT jmeno, kdo FROM rukavy")]),
            goal=("Truhla s rukávy", "The chest of sleeves")),
    ], guild=True)

    s.chain(7, person("Kuchařka Bedřiška", "Frederica the Cook", "npc_baker"),
        ("Navařila jsem o porci víc. Komu vlastně?", "I cooked one portion too many. For whom, actually?"), [
        riddle(("Jídlo pro neznámého", "Food for a Stranger"),
            ("Zapisuju strávníky do tabulky a nováček má mít hned kolonku, kdo je. Syn tvrdí, že mu tam bude prázdno. Kdo má pravdu? Co skript vypíše?",
             "I put diners in a table and a newcomer should get a column saying who they are. My son insists it will be empty. Who is right? What does the script print?"),
            by=person("Kuchařčin syn Románek", "The cook's son Romy", "npc_villager"),
            question=("Co se vypíše?", "What gets printed?"),
            code="CREATE TABLE jidla (\n  kdo TEXT, co TEXT DEFAULT 'polévka');\nINSERT INTO jidla (kdo) VALUES ('host');\nSELECT kdo, co FROM jidla;",
            answers=["host|polévka", "host|NULL", "host", "polévka|host"],
            hint=("Sloupec, který v INSERT nezmíníš, dostane to, co mu tabulka předepsala.", "A column you leave out of INSERT gets what the table prescribes for it."),
            why=("Sloupec co měl předepsanou polévku, takže ji nováček dostal i bez říkání.", "The column co had soup prescribed, so the newcomer got it without being told."),
            thanks=("Takže polévka! I neznámý host ji dostane bez objednávky.", "Soup it is! Even an unknown guest gets it without ordering.")),
        repair(("Vůz s brambory", "The Potato Cart"),
            ("Vůz s brambory se převrhl před kuchyní a já nemůžu ke dveřím. Pomocnice ho chce odkouzlit a brambory teď létají. Zastav to.",
             "The potato cart has tipped outside the kitchen and I cannot get to my door. My helper is trying to spell it away and now potatoes are flying. Stop it."),
            by=person("Pomocnice Rézinka", "Kitchen girl Tessie", "npc_villager"), obstacle="cart", prompt=("Opravit Rézinčino kouzlo", "Fix Tessie's spell")),
    ])

    s.chain(7, person("Zbrojnoš Vilém", "William the Man-at-Arms", "npc_guard"),
        ("Brnění si leštím, i když ho nikdo nevidí.", "I polish my armour even when nobody sees it."), [
        hunt(("Rezavý hofmistr", "The Rusty Steward"),
            ("V podhradí se potuluje kostlivý hofmistr se svou čeládkou a zapisuje si, kdo nezaplatil daň. Nikdo mu nic nedluží. Ulov je.",
             "A skeletal steward haunts the lower ward with his household, noting down who has not paid tax. Nobody owes him a thing. Hunt them down."),
            ("Hofmistr leží. V jeho soupisu daní bylo vyškrábáno jedno jméno a bíle přes to. Vem si to do kanceláře.",
             "The steward is down. In his tax roll one name was scraped out and painted over white. Take it to your office."),
            enemy="skeleton", count=4, champion=("Rezavý Hofmistr", "The Rusty Steward"), strength=2.8, goal=("Podhradí", "The lower ward")),
        repair(("Balvan na nádvoří", "The Boulder in the Yard"),
            ("Na cvičiště někdo shodil kus věže. Panoš na něj zkouší kouzlo z učebnice, ale opsal ho špatně. Narovnej mu to.",
             "A lump of tower has been dropped on the practice yard. My squire is trying a spell from a textbook, but he copied it wrong. Set him right."),
            by=person("Panoš Igor", "Squire Igor", "npc_knight"), obstacle="rock_big", prompt=("Opravit Igorovo kouzlo", "Fix Igor's spell")),
    ])

    s.chain(7, person("Zahradník Oldřich", "Oliver the Gardener", "npc_merchant"),
        ("Růže si pamatuju po jménech. Lidi po řezu.", "I remember roses by name. People I remember by their cuts."), [
        gather(("Květy pro Řád", "Flowers for the Order"),
            ("Kastelánka chce věnec a vítr mi rozházel natrhané květy. Posbírej je, ať je z čeho vázat.",
             "The castellan wants a wreath and the wind has scattered the flowers I cut. Gather them, so I have something to bind."),
            ("Věnec bude. A vedle květů někdo napsal prstem do hlíny: nezapomeň na mě.",
             "There will be a wreath. And beside them somebody has written with a finger in the soil: do not forget me."),
            object="flowerbed", prompt=("Natrhat květy", "Pick the flowers"), count=5, goal=("Rozházené květy", "The scattered flowers")),
        delivery(("Růže pro zadrženého", "A Rose for the Detained"),
            ("Stráž zadržela nějakého trubadúra, o kterém tvrdí, že ho nikdy neslyšela zpívat. Vezmi mu růži, ať nemá z toho dne jen ostudu.",
             "The guard has detained some minstrel they claim never to have heard sing. Take him a rose, so the day is not all disgrace."),
            to=person("Trubadúr Silvestr", "Sylvester the Minstrel", "npc_villager"), prompt=("Podat mu růži", "Hand him the rose"),
            found=("Silvestr: Díky. Zadrželi mě pro tuláctví. Ale do rána zapomenou proč a pustí mě, takovou mají poslední dobou paměť.",
                   "Sylvester: Thank you. They took me in for vagrancy. But by morning they will forget why and let me go, that is how their memory has been lately.")),
    ])

    s.chain(7, person("Praporečnice Kunhuta", "Cunegunda the Banner Bearer", "npc_knight"),
        ("Prapor padá, když ho nikdo nedrží. Lidé taky.", "A banner falls when nobody holds it. So do people."), [
        defend(("Turnajový prapor", "The Tournament Banner"),
            ("Kostlivci se stahují k praporu, který jsme vztyčili venku, a chtějí nám ho strhnout. Bez praporu kastelánka turnaj nezahájí. Postav se k němu a nedej ho.",
             "Skeletons are closing on the banner we planted outside and mean to pull it down. Without it the castellan will not open the tournament. Stand by it "
             "and do not give it up."),
            ("Prapor vlaje. Jen v turnajovém seznamu mi jedna řádka zůstala prázdná a nevím, komu patřila.",
             "The banner is flying. Only one line on the tournament list has stayed empty and I cannot tell whose it was."),
            object="banner_2", prompt=("Zdvihnout prapor a bránit ho", "Raise the banner and hold it"),
            waves=[("skeleton", 3), ("skeleton", 3), ("golem", 1)], goal=("Prapor v poli", "The banner outside")),
        cache(("Turnajové losy", "The Tournament Lots"),
            ("Bednu s losy obsadili kostlivci a zámek povolí jen na to správné kouzlo. Losy bez rytířů jsou k ničemu, tak jí pomoz.",
             "Skeletons are on the chest of lots and its lock yields only to the right spell. Lots without knights are useless, so help her out."),
            ("Losy tu jsou všechny, jen jeden je holý, jako by na něm bylo jméno a někdo ho seškrábl.",
             "All the lots are here, except one is blank, as if a name had been on it and somebody scraped it off."),
            enemy="skeleton", guards=2, goal=("Bedna s losy", "The chest of lots")),
    ])

    s.chain(7, person("Kejklíř Zbyšek", "Zbynek the Juggler", "npc_villager"),
        ("Žongluju se třemi míčky a s jednou pravdou denně.", "I juggle three balls and one truth a day."), [
        scout(("Kejklířův plakát", "The Juggler's Poster"),
            ("Na nástěnce u hradby visí můj plakát a někdo na něm přepsal jméno. Jdi se podívat, já se bojím, že jsem to přepsal sám ve spánku.",
             "My poster hangs on the board by the wall and somebody has rewritten the name on it. Go and look, I fear I rewrote it myself in my sleep."),
            ("Bílá skvrna místo mého pomocníka. A já si ho nepamatuju, ale pod plakátem je v trávě kolečko od žonglování ve třech. Měl jsem pomocníka.",
             "A white patch where my assistant was. I do not remember him, but under the poster there is a three-ball juggling circle in the grass. I did have an assistant."),
            object="notice_board", prompt=("Prohlédnout plakát", "Inspect the poster"),
            found=("Na plakátu je jméno Zbyšek a pod ním vyškrábaný druhý řádek. Vedle visí malá papírová lodička.",
                   "The poster names Zbynek and under it a second line scraped away. A small paper boat hangs beside it."),
            goal=("Nástěnka s plakátem", "The poster board")),
        repair(("Kláda u jeviště", "The Log by the Stage"),
            ("Na místo pro jeviště spadla kláda. Sestřenice ji chce odkouzlit a kouzlo jí jen dělá knír. Pomoz.",
             "A log has fallen where the stage goes. My cousin wants to spell it away and the spell only gives her a moustache. Help."),
            by=person("Sestřenice Anežka", "Cousin Agnes", "npc_ada"), obstacle="log", prompt=("Opravit Anežčino kouzlo", "Fix Agnes's spell")),
    ])
