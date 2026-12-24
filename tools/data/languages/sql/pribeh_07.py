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
        ("Rytíř útočí zděděnými kouzly: úderem přes odkaz na předka, pancířem, který dostal hned při vzniku, a ranou, kterou po předkovi přepsal. "
         "Stiskni F a rozbij je. Přiřízni kouzlo na toho předka, postav pancíř jinak, nebo změň přepsanou ránu.",
         "The knight attacks with inherited spells: a blow through a link to an ancestor, armour given to him the moment he was made and a strike he rewrote after his ancestor. "
         "Press F and break them. Cut the spell down to the ancestor, build the armour another way, or change the rewritten strike."))

    s.chain(7, OTYLIE, ("Ten kluk se na mě dívá, jako bych mu dlužila snídani.", "That lad looks at me as if I owed him breakfast."), [
        scout(("Rukáv na lavici", "A Sleeve on the Bench"),
            ("Ráno mi na lavici před kanceláří ležel utržený rukáv popsaný drobným písmem. Nevím, čí je, a přece tu kaňku v rohu znám. "
             "Mám na nose špatné brýle, přečti mi ho ty.",
             "This morning a torn sleeve lay on the bench outside my office, covered in tiny writing. I do not know whose it is, yet I know that blot in the corner. "
             "I have the wrong spectacles on, you read it to me."),
            ("Takže jsme spolu pracovali. Já si toho kluka nepamatuju, ty ano. Rukáv si nechám na stole, ať ráno vidím, že k němu patří ruka.",
             "So we worked together. I do not remember that lad and you do. I will keep the sleeve on my desk, so that every morning I see there is an arm that goes with it."),
            object="bench", prompt=("Přečíst rukáv", "Read the sleeve"),
            found=("Na rukávu stojí: V archivu byl pátý. Otýlie pije čaj bez cukru. Kdyby se mi něco stalo, jsem Matěj.",
                   "The sleeve says: There was a fifth in the archive. Ottilie takes her tea without sugar. If anything happens to me, I am Matthew."),
            goal=("Lavice před kanceláří", "The bench outside the office")),
        delivery(("Snídaně pro cizince", "Breakfast for a Stranger"),
            ("U stájí sedí kluk bez snídaně, nikdo ho tam nezná a kuchař ho vyhodil. Vezmi mu chléb a mléko. A řekni mu jménem, ty to jméno přece znáš.",
             "A lad sits by the stables without breakfast, nobody knows him and the cook threw him out. Take him bread and milk. And call him by name, you know it."),
            to=MATEJ, prompt=("Dát mu snídani a oslovit ho", "Give him breakfast and greet him"),
            found=("Matěj: Ty mě znáš? Vážně? Kuchař mě vyhnal, stráž mě zapsala jako tuláka a Otýlie se ptala, jestli něco nesu. Nesu. Hlad.",
                   "Matthew: You know me? Truly? The cook threw me out, the guard wrote me down as a vagrant and Ottilie asked whether I was delivering something. I am. Hunger.")),
        cache(("Rukávy v truhle", "Sleeves in the Chest"),
            ("Ten kluk má prý u zbrojnice truhlu s popsanými rukávy z minulých dní. Na zámku chce knihu, kde se nic neztratí a každý má v kolonce, kdo je. "
             "Kostlivci si z truhly udělali gauč. Zažeň je.",
             "That lad says he has a chest of written sleeves from earlier days by the armoury. Its lock wants a book where nothing gets lost and everyone has something in the column for who they are. "
             "Skeletons are using the chest as a sofa. Chase them off."),
            ("Rukávů je tucet. Všechny stejné začátky: jsem Matěj, pracuju pro Otýlii. Teď už to vím i já, dokud to po ránu zase nezapomenu.",
             "A dozen sleeves. Every one starts the same: I am Matthew, I work for Ottilie. Now I know it too, until I forget it again by morning."),
            enemy="skeleton", guards=3, found=("Truhla je plná rukávů s datem. Poslední končí: ten pátý čte, co si píšu.",
                "The chest is full of dated sleeves. The last one ends: the fifth one reads what I write."),
            own=task(("Založ tabulku rukavy se sloupci jmeno (text, klíč) a kdo (text, který je sám „posel“, když ho nikdo nevyplní). Pak do ní z tabulky listky přidej všechna jména.",
                      "Create a table rukavy with the columns jmeno (text, the key) and kdo (text that is by itself „posel“, messenger, when nobody fills it in). Then add every name from the table listky into it."),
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
            by=person("Kuchařčin syn Štěpánek", "The cook's son Stevie", "npc_villager"),
            question=("Co se vypíše?", "What gets printed?"),
            code="CREATE TABLE jidla (\n  kdo TEXT, co TEXT DEFAULT 'polévka');\nINSERT INTO jidla (kdo) VALUES ('posel');\nSELECT kdo, co FROM jidla;",
            answers=["posel|polévka", "posel|NULL", "posel", "polévka|posel"],
            hint=("Sloupec, který v INSERT nezmíníš, dostane to, co mu tabulka předepsala.", "A column you leave out of INSERT gets what the table prescribes for it."),
            why=("Sloupec co měl předepsanou polévku, takže ji nováček dostal i bez říkání.", "The column co had soup prescribed, so the newcomer got it without being told."),
            thanks=("Takže polévka! Neznámý kluk si může přijít i bez objednávky.", "Soup it is! The unknown lad can come without ordering.")),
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
            by=person("Panoš Jindra", "Squire Henry", "npc_knight"), obstacle="rock_big", prompt=("Opravit Jindrovo kouzlo", "Fix Henry's spell")),
    ])

    s.chain(7, person("Zahradník Oldřich", "Oliver the Gardener", "npc_merchant"),
        ("Růže si pamatuju po jménech. Lidi po řezu.", "I remember roses by name. People I remember by their cuts."), [
        gather(("Květy pro Řád", "Flowers for the Order"),
            ("Kastelánka chce věnec a vítr mi rozsypal řízky. Posbírej květy z keřů na nádvoří, ať je z čeho vázat.",
             "The castellan wants a wreath and the wind has scattered my cuttings. Gather the flowers from the yard bushes, so I have something to bind."),
            ("Věnec bude. A na jednom záhonu si někdo dělal poznámky prstem do hlíny: nezapomeň, jsem Matěj.",
             "There will be a wreath. And somebody has written with a finger in one of my beds: do not forget, I am Matthew."),
            object="flowerbed", prompt=("Natrhat květy", "Pick the flowers"), count=5, goal=("Záhony na nádvoří", "The yard beds")),
        delivery(("Růže do šatlavy", "A Rose for the Lock-up"),
            ("Stráž zavřela nějakého kluka, co tvrdí, že je posel. Kvůli čemu? Vezmi mu růži, ať nemá z cely jen mříže.",
             "The guard has locked up some lad who claims to be a messenger. For what? Take him a rose, so the cell is not all bars."),
            to=MATEJ, prompt=("Prostrčit růži mříží", "Slip the rose through the bars"),
            found=("Matěj: Díky. Kvůli tuláctví. Ale mám výhodu, nikdo mě v zápisech nemá, takže mě ráno pustí a zapomenou, že mě zavřeli.",
                   "Matthew: Thank you. For vagrancy. But I have one advantage, nobody has me in the records, so in the morning they will let me out and forget they locked me up.")),
    ])

    s.chain(7, person("Praporečnice Kunhuta", "Cunegunda the Banner Bearer", "npc_knight"),
        ("Prapor padá, když ho nikdo nedrží. Lidé taky.", "A banner falls when nobody holds it. So do people."), [
        defend(("Prapor na cimbuří", "The Banner on the Battlements"),
            ("Kostlivci lezou po hradbě a chtějí nám stáhnout prapor. Bez praporu kastelánka turnaj nezahájí. Postav se k němu a nedej ho.",
             "Skeletons are climbing the wall to pull down our banner. Without it the castellan will not open the tournament. Stand by it and do not give it up."),
            ("Prapor vlaje. A kdo za turnajový program zapisuje, má před sebou práci: jednu řádku si nedovedu vyplnit.",
             "The banner is flying. Whoever writes the tournament programme has work ahead: there is one line I cannot fill."),
            object="banner_2", prompt=("Zdvihnout prapor a bránit hradbu", "Raise the banner and hold the wall"),
            waves=[("skeleton", 3), ("skeleton", 3), ("golem", 1)], goal=("Cimbuří", "The battlements")),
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
            ("Na nástěnce u brány visí můj plakát a někdo na něm přepsal jméno. Jdi se podívat, já se bojím, že jsem to přepsal sám ve spánku.",
             "My poster hangs on the board by the gate and somebody has rewritten the name on it. Go and look, I fear I rewrote it myself in my sleep."),
            ("Bílá skvrna místo mého pomocníka. A já si ho nepamatuju, ale pod plakátem je v trávě kolečko od žonglování ve třech. Měl jsem pomocníka.",
             "A white patch where my assistant was. I do not remember him, but under the poster there is a three-ball juggling circle in the grass. I did have an assistant."),
            object="notice_board", prompt=("Prohlédnout plakát", "Inspect the poster"),
            found=("Na plakátu je jméno Zbyšek a pod ním vyškrábaný druhý řádek. Vedle visí malá papírová lodička.",
                   "The poster names Zbynek and under it a second line scraped away. A small paper boat hangs beside it."),
            goal=("Nástěnka u brány", "The board by the gate")),
        repair(("Kláda u jeviště", "The Log by the Stage"),
            ("Na místo pro jeviště spadla kláda. Sestřenice ji chce odkouzlit a kouzlo jí jen dělá knír. Pomoz.",
             "A log has fallen where the stage goes. My cousin wants to spell it away and the spell only gives her a moustache. Help."),
            by=person("Sestřenice Anežka", "Cousin Agnes", "npc_ada"), obstacle="log", prompt=("Opravit Anežčino kouzlo", "Fix Agnes's spell")),
    ])
