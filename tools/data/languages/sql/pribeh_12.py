"""Kancelář ztracených záznamů, oblast 12: sklad vyškrabaných jmen. Past sklapne na chleba."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
PISAR = person("Bílý písař", "The White Scribe", "npc_monk")


def fill(s):
    s.main("r12_main", ("Sklady plné jmen", "Warehouses Full of Names"),
        ("Ve Skladech je zboží tolik, že na pomalé hledání nikdo nečeká, a správkyně Mira zná každou polici. Jen o jedné neví, protože ji nikdo nezapsal. "
         "Nauč se v tabulce číslovat, řadit a počítat průběžně, ať najdeš i to, co se schovalo mezi tisíci řádky.",
         "The Warehouses hold so many goods that nobody waits for a slow search, and quartermaster Mira knows every shelf. Only one she does not know, because nobody recorded it. "
         "Learn to number, rank and total rows as you go, so you can find even what hides among thousands of them."))

    s.chain(12, OTYLIE, ("Dnes si beru všechny tři páry. Najednou. Vypadám hrozně, ale vidím.", "Today I wear all three pairs at once. I look dreadful, but I can see."), [
        cache(("Soupis v bedně", "The List in the Chest"),
            ("Za posledními regály stojí bedna bez štítku a u ní lapkové, kteří obchodují se jmény. Zámek chce pořadí: sklenice podle noci, kdy se naplnily. Zažeň je.",
             "Behind the last racks stands a chest with no label, and bandits trading in names beside it. The lock wants an order: jars by the night they were filled. Chase them off."),
            ("Máme to. Plán všech polic a u každé sklenice s papírovými hoblinami a štítkem. Takhle uklizené nemám ani knihy.",
             "We have it. A plan of every shelf, and on each one jars of parchment shavings with labels. I have never kept my own books so tidy."),
            enemy="bandit", guards=4, found=("V bedně leží soupis sklenic s hoblinami a u každé datum.", "In the chest lies a list of jars full of shavings, each with a date."),
            own=task(("Tabulka sklenice má sloupce popisek a noc (číslo). Vypiš popisek a pořadí od nejstarší noci, začni jedničkou.",
                      "The table sklenice has the columns popisek (label) and noc (night, a number). Print the label and its rank from the oldest night, starting at one."),
                starter="SELECT popisek, noc\nFROM sklenice\nORDER BY noc;\n",
                solution="SELECT popisek,\n       ROW_NUMBER() OVER (ORDER BY noc)\nFROM sklenice\nORDER BY noc;\n",
                tests=[show_rows({"sklenice": table("popisek noc", ["Prokop", 3], ["Šimon", 1])}, [["Šimon", 1], ["Prokop", 2]], ordered=True),
                       show_rows({"sklenice": table("popisek noc", ["Matěj", 7], ["Zuzana", 4], ["Ondřej", 5])}, [["Zuzana", 1], ["Ondřej", 2], ["Matěj", 3]], ordered=True),
                       hide_rows({"sklenice": table("popisek noc", ["sám", 2])}, [["sám", 1]], "jediná sklenice", ordered=True)]),
            goal=("Bedna bez štítku", "The unlabelled chest")),
        gather(("Sklenice se jmény", "Jars with Names"),
            ("Než na ty sklenice někdo sáhne, obejdi je a přečti, co na nich stojí. Potřebuji vědět, koho tu máme a jestli něco chybí.",
             "Before anybody touches those jars, walk round them and read what they say. I need to know whom we have here and whether anything is missing."),
            ("Takže všichni jsou tu. Nikoho nezahodil. A ta poslední, prázdná, stojí u jeho slamníku. To je ta nejhorší.",
             "So everyone is here. He threw nobody away. And the last one, the empty one, stands beside his straw mattress. That is the worst of them."),
            object="find_bottle", prompt=("Přečíst štítek", "Read the label"), notes=[
                ("Štítek: Prokop, dolní pec. Pondělí.", "Label: Prokop, lower oven. Monday."),
                ("Štítek: Šimon, hájovna. Pátek. A pod ním: pes se jmenuje Broček.", "Label: Simon, the lodge. Friday. Under it: the dog is called Brock."),
                ("Štítek: salaš U Tří sosen, celá rodina. Sobota.", "Label: the Three Pines fold, the whole family. Saturday."),
                ("Štítek: Matěj Spis, posel. Úterý. Papírky uvnitř jsou z rukávu.", "Label: Matthew Docket, messenger. Tuesday. The scraps inside are from a sleeve."),
                ("Sklenice u slamníku je prázdná, vydrhnutá do čista. Na štítku nic.", "The jar by the mattress is empty, scrubbed clean. The label says nothing.")],
            goal=("Rozestavěné sklenice", "The set-out jars")),
        defend(("Kupci se jmény", "The Name Buyers"),
            ("Lapkové se vrátili s posilou. Chtějí sklenice rozprodat po trzích, jméno bez dluhů se prý dobře prodává. Postav se ke sklenicím a nedej ani jedinou.",
             "The bandits are back with more of them. They want to sell the jars at market, a name without debts sells well, they say. Stand by the jars and give up not one."),
            ("Všechny sklenice stojí. A za regálem někdo potichu brouká ukolébavku a v půlce mlčí.",
             "Every jar stands. And behind the racks somebody hums a lullaby softly and goes quiet in the middle."),
            object="lantern_post", prompt=("Zapálit lampu a bránit sklenice", "Light the lamp and guard the jars"),
            waves=[("bandit", 3), ("bandit", 4), ("bandit", 5)], goal=("Sklenice se jmény", "The jars of names")),
        delivery(("Bochník pro cizince", "A Loaf for the Stranger"),
            ("Nečaruj a nekřič. Jdi za tou ukolébavkou a dej mu teplý chléb. Za celou dobu po nikom nic nechtěl, jen kůrku a jméno.",
             "No spells and no shouting. Follow the lullaby and give him warm bread. In all this time he asked nobody for anything but a crust and a name."),
            to=PISAR, prompt=("Podat mu chléb", "Offer him the bread"),
            found=("Bílý písař: Jak mi říkali doma? Nevím. Tak dlouho se na to ptám všech a sám to nevím. Nechtěl jsem jim jména vzít nadobro, jen jsem nechtěl jíst sám. Půjdu s vámi.",
                   "The White Scribe: What did they call me at home? I do not know. I have asked everybody that for so long and I do not know it myself. I did not "
                   "mean to take their names for good, I only did not want to eat alone. I will come with you.")),
    ], guild=True)

    s.chain(12, person("Nosička Zdena", "Zelda the Porter", "npc_villager"),
        ("Nosím bedny a jména těch, kdo si je poslali. Kromě jednoho.", "I carry crates and the names of those who sent them. All but one."), [
        repair(("Vůz s bednami", "The Crate Wagon"),
            ("Vůz s bednami zavalil cestu ke skladům. Švagr zkouší kouzlo, jenže bedny místo stranou letí nahoru.",
             "A wagon of crates has blocked the way to the warehouses. My brother-in-law tries a spell, but the crates fly upwards instead of aside."),
            by=person("Zdenin švagr Kazimír", "Zelda's brother-in-law Casimir", "npc_villager"), obstacle="cart", prompt=("Opravit Kazimírovo kouzlo", "Fix Casimir's spell")),
        riddle(("Pořadí beden", "The Order of Crates"),
            ("Vozím bedny a potřebuju vědět, kolik jich už mám na voze po každé nakládce. Syn mi to sepsal, ale bojím se, že se pletl. Co vypíše?",
             "I haul crates and need to know how many are on the cart after each loading. My son wrote this, but I fear he got it wrong. What does it print?"),
            by=person("Zdenin syn Bertík", "Zelda's son Bertie", "npc_villager"),
            question=("Co se vypíše?", "What does it print?"),
            code="SELECT den,\n  SUM(beden) OVER (ORDER BY den) AS celkem\nFROM nakladky\nORDER BY den DESC LIMIT 1;",
            tables={"nakladky": table("den beden", [1, 4], [2, 3], [3, 5])},
            answers=["3|12", "3|5", "1|4", "3|7"],
            hint=("Okno sečte všechny dny od prvního po ten aktuální. Teprve potom se vybere poslední.", "The window adds every day up to the current one. Only then "
            "is the last row picked."),
            why=("Po třetím dni je naloženo čtyři, tři a pět. Dohromady dvanáct.", "After the third day four, three and five are loaded. Twelve altogether."),
            thanks=("Dvanáct beden! Vůz to unese. Já ne, ale vůz ano.", "Twelve crates! The cart can take it. I cannot, but the cart can.")),
    ])

    s.chain(12, person("Vážný Tomáš", "Thomas the Weigher", "npc_merchant"),
        ("Váha neklame. Klame ten, kdo na ni položí palec.", "The scales never lie. It is the thumb on them that does."), [
        scout(("Závaží bez majitele", "A Weight with no Owner"),
            ("Na mé váze leží od rána závaží, které nikdo nepřinesl. Stojí na něm cosi drobného. Jdi se podívat, já na to nevidím.",
             "A weight has lain on my scales since morning that nobody brought. Something small is written on it. Go and look, I cannot make it out."),
            ("Váží přesně jako jeden bochník. Tak tohle je jeho míra: za jméno kus chleba.",
             "It weighs exactly one loaf. So that is his measure: a piece of bread for a name."),
            object="event_cargo", prompt=("Prohlédnout závaží", "Examine the weight"),
            found=("Na závaží je vyryto: jeden bochník. A kolem na misce bílý prach.",
                   "Engraved on the weight: one loaf. White dust lies round it on the pan."),
            goal=("Nákladní váha", "The freight scales")),
        repair(("Balvan u váhy", "The Boulder by the Scales"),
            ("Vedle mé váhy spadl kámen, opřel se o misku a váha ukazuje nesmysly. Dcera ho chce odkouzlit a váha ukazuje ještě větší nesmysly.",
             "A stone fell beside my scales, leaned on the pan, and now they show nonsense. My daughter wants to spell it off and the scales show even worse nonsense."),
            by=person("Tomášova dcera Lenka", "Thomas's daughter Lena", "npc_ada"), obstacle="rock_big", prompt=("Opravit Lenčino kouzlo", "Fix Lena's spell")),
    ])

    s.chain(12, person("Kočí Ladislav", "Laddie the Carter", "npc_guard"),
        ("Koně znám po jménech. Lidi po tom, jak platí.", "I know horses by name. People by how they pay."), [
        hunt(("Vlk Tulák", "The Vagrant Wolf"),
            ("Kolem rampy obchází vlk se smečkou a plaší mi koně. Koně nechtějí vozit, co se jim nelíbí. Zbav mě jich.",
             "A wolf and his pack prowl round the loading ramp and spook my horses. Horses will not haul what they dislike. Rid me of them."),
            ("Vlci jsou pryč a koně zase táhnou. Jen starý valach ržál na tmavé okno. Koně si toho bledého pamatují.",
             "The wolves are gone and the horses pull again. Only the old gelding neighed at a dark window. Horses remember that pale man."),
            enemy="wolf", count=4, champion=("Tulák", "Vagrant"), strength=3.4, goal=("Nakládací rampa", "The loading ramp")),
        delivery(("Deka pro kupce", "A Blanket for the Merchant"),
            ("U rampy se třese kupec, kterého nikdo nezná. Tvrdí, že mu patřil krám na náměstí. Nevzpomínám si na něj, ale zima je mu doopravdy. Vezmi mu deku.",
             "A merchant nobody knows is shivering by the ramp. He says he owned a shop on the square. I do not remember him, but he is truly cold. Take him a blanket."),
            to=person("Kupec Norbert Váha", "Norbert Scales the Merchant", "npc_merchant"), prompt=("Podat deku", "Hand over the blanket"),
            found=("Norbert: Deka? Pro mě? Pověz inspektorce, že lapkové prodávají jména po zlaťáku a jedno z nich bylo moje. Na vlastní jméno mi nezbylo.",
                   "Norbert: A blanket? For me? Tell the inspector the bandits sell names at a coin each and one of them was mine. I could not afford my own.")),
    ])

    s.chain(12, person("Lucernář Sixtus", "Sixtus the Lantern Man", "npc_elder"),
        ("Rozsvítím, zhasnu, rozsvítím. Za noc devětadvacetkrát.", "I light, I snuff, I light. Twenty-nine times a night."), [
        gather(("Spadlé lucerny", "The Fallen Lanterns"),
            ("Mezi bednami mi popadaly lucerny a bez světla se ztratím i já. Posbírej je, než mi někdo na jednu šlápne.",
             "My lanterns have tumbled among the crates and without light even I get lost. Gather them before somebody treads on one."),
            ("Lucerny celé. Jedna má na skle drobnou kresbu: chlapec pouští lodičku po vodě. Nakreslené prstem v sazích.",
             "Lanterns whole. One has a little drawing on the glass: a boy setting a boat on the water. Drawn with a finger in the soot."),
            object="event_lantern", prompt=("Sebrat lucernu", "Pick up the lantern"), count=4, goal=("Lucerny mezi bednami", "Lanterns among the crates")),
        cache(("Knoty v truhle", "Wicks in the Chest"),
            ("Truhlu s knoty mi okupují brouci. Žerou vosk a smrdí to jako v kostele po mši. Vyžeň je a otevři ji.",
             "Beetles occupy my chest of wicks. They eat the wax and it smells like a church after mass. Drive them out and open it."),
            ("Knoty jsou zpátky a lampa zase hoří. V noci jsem pod ní viděl někoho bledého. Koukal do světla, jako by mu nikdy nikdo nerozsvítil.",
             "The wicks are back and the lamp burns again. Last night I saw somebody pale beneath it. He gazed into the light as if nobody had ever lit one for him."),
            enemy="bug", guards=3, goal=("Truhla s knoty", "The wick chest")),
    ])
