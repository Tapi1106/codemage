"""Bratrstvo Hlubiny, oblast 10: za Branou Překladače putují bedny s kameny a štítky, které někdo pečlivě vyplnil (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

OLOVNICE = person("Zeměměřič Olovnice", "Surveyor Plumbline", "npc_teacher")
ESTER = person("Tlumočnice Ester", "Esther the Translator", "npc_messenger")


def fill(c):
    c.main("r10_main", ("Bedny za Branou", "Crates beyond the Gate"),
        ("Za Branou Překladače vede cesta, po které Dlužníci odnášejí kameny, a šachta číslo 10 stojí hned u ní. Za bránou už kouzla nepočítá herní svět, "
         "ale skutečný kompilátor. Strážkyně Brány nás pustí dál, jakmile zvládneš program, který umí číst a psát.",
         "Beyond the Compiler Gate runs the road the Debtors carry stones along, and shaft number 10 sits right beside it. Past the gate the game no longer "
         "does the sums, a real compiler does. The Gatekeeper will let us through once you can write a program that reads and writes."))

    c.chain(10, OLOVNICE, ("Štítky na bednách čtu dvakrát. Napodruhé se na nich pokaždé objeví nové číslo.", "I read crate labels twice. A new number turns up on the second reading every time."), [
        gather(("Štítky podél cesty", "Labels along the Road"),
            ("Dlužníci vezli bedny a cestou jim z nich upadaly štítky. Posbírej je. Na každém je vždy číslo a váha, a já z toho poznám, kolik kamenů odjelo.",
             "The Debtors carted crates and dropped labels along the way. Gather them up. Each one carries a number and a weight, and from those I can tell how many stones left."),
            ("Dva, pět a devět. Přesně tahle čísla chybějí v sešitě. A adresa! Sklad je za Městem Hlaviček a má dvoje vrata.",
             "Two, five and nine. Exactly the numbers missing from my notebook. And an address! The store is past the Header City and has a double gate."),
            object="find_papers", prompt=("Sebrat štítek", "Pick up the label"), notes=[
                ("Štítek: „KÁMEN 002, váha 3,5.“ Psáno pečlivě s nulami.", "Label: \"STONE 002, weight 3.5.\" Carefully written with leading zeros."),
                ("Štítek: „KÁMEN 005, váha 4,0. Pozor, kluzké.“", "Label: \"STONE 005, weight 4.0. Caution, slippery.\""),
                ("Štítek: „KÁMEN 009, váha 2,75. Nesmí zmoknout.“", "Label: \"STONE 009, weight 2.75. Keep dry.\""),
                ("Štítek s adresou: „Sklad za Městem Hlaviček, dvoje vrata.“", "Address label: \"Store beyond the Header City, the double gate.\"")],
            goal=("Štítky na cestě", "Labels on the road")),
        cache(("Skříňka se seznamem", "The Box with the List"),
            ("Na štítcích je odkaz na seznam zásilek. Ten leží v okované skříňce poblíž cesty. Zámek chce celkovou "
             "váhu zásilek. Zažeň lapky a spočítej ji.",
             "The labels point to a shipment list. It's in an ironbound box near the road. The lock wants the total "
             "weight of the shipments. Drive off the bandits and add it up."),
            ("Sedí mi to s mými dvěma měřeními, dokonce obě vyšla stejně! Z takové váhy to bude plný sklad. Řekni Toníkovi, ať nesvačí moc dlouho.",
             "It agrees with both my measurements, and for once they agree with each other! That weight means a full store. Tell Tony not to linger over his lunch."),
            enemy="bandit", guards=3, prompt=("Sečíst zásilky", "Add up the shipments"),
            own=task(("Vrať součet prvních n vah z pole. Když je n nula nebo méně, vrať 0.",
                      "Return the sum of the first n weights in the array. If n is zero or less, return 0."),
                entry="celkem",
                starter="int celkem(const int vahy[], int n) {\n    int soucet = 0;\n    for (int i = 0; i < n; i++) {\n        soucet = vahy[i];\n    }\n    return soucet;\n}\n",
                solution="int celkem(const int vahy[], int n) {\n    int soucet = 0;\n    for (int i = 0; i < n; i++) {\n        soucet += vahy[i];\n    }\n    return soucet;\n}\n",
                tests=[{"args": [[3, 4, 2], 3], "expect": 9, "visible": True}, {"args": [[5, 5], 2], "expect": 10, "visible": True},
                       {"args": [[7], 1], "expect": 7, "visible": False}, {"args": [[1, 2], 0], "expect": 0, "visible": False}]),
            goal=("Skříňka u cesty", "Box by the road")),
        defend(("Strážní oheň u desítky", "The Watchfire at Number Ten"),
            ("Dlužníci se v noci vracejí pro zapomenutý kámen v šachtě 10. Rozdělej oheň a drž je od šachty, než "
             "zasunu závoru.",
             "The Debtors are coming back tonight for the stone they left in shaft 10. Light a fire and keep them "
             "away from the shaft while I slide the bolt home."),
            ("Závora sedí a kámen 10 zůstal. Poslední z nich řekl: „Vilma se bude zlobit.“ Kdo je to Vilma? To jméno jsem už někde viděl, a jen napůl.",
             "The bar is home and stone 10 stays. The last one said: \"Wilma will be cross.\" Who is Wilma? I have seen that name before, though only half of it."),
            object="torch", prompt=("Rozdělat strážní oheň", "Light the watch fire"),
            waves=[("bandit", 3), ("golem", 2), ("bandit", 3)],
            found=("Kámen 10 je v lůžku a Dlužníci utekli do tmy.", "Stone 10 sits in its bed and the Debtors have fled into the dark."),
            goal=("Šachta číslo 10", "Shaft 10")),
    ], guild=True)

    c.chain(10, ESTER, ("Přeložím cokoli, jen mlčení ne. To si přeloží každý jinak.", "I will translate anything but silence. That everyone translates differently."), [
        riddle(("Zpráva s nulami", "A Message with Noughts"),
            ("Kurýr mi poslal zprávu ve formátu, kterému rozumí jen jeho stroj. Řekni mi, co z ní vypadne na papír.",
             "A courier sent me a message in a format only his machine understands. Tell me what comes out on paper."),
            by=ESTER, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int cislo = 7;
    double vaha = 2.5;
    printf("%03d|%.1f|%2d", cislo, vaha, cislo);
}
""",
            answers=["007|2.5| 7", "7|2.5|7", "007|2.50|07", "007|3|7"],
            hint=("Porovnej tři formáty. Šířka určuje nejmenší počet míst, číslo za tečkou u f počet desetinných "
                  "míst.",
                  "Compare the three formats. The field width is a minimum, and the number after the dot in the f "
                  "format specifies the decimal places."),
            why=("%03d doplní sedmičku zleva nulami na tři znaky, %.1f vypíše jedno desetinné místo a %2d přidá před "
                 "sedmičku jednu mezeru.",
                 "%03d pads seven on the left with zeroes to make three characters, %.1f prints one decimal place and "
                 "%2d puts a single space before seven."),
            thanks=("Nula nula sedm, váha dvě a půl a sedmička s mezerou. Překlad je hotový, kurýr může spát.",
                    "Double-nought seven, a weight of two and a half and a seven with a space. Translated. The courier may sleep.")),
        delivery(("Dopis s překladem", "The Translated Letter"),
            ("Přeložila jsem vzkaz pro mistra kováře. Čeká na zakázku už od rána. Dones mu ho, než vychladne výheň.",
             "I have translated a note for the master smith. He has waited for this order since morning. Take it to him before the forge goes cold."),
            to=person("Kovářský mistr Hugo", "Hugo the Forge Master", "npc_smith"), prompt=("Předat překlad", "Hand over the translation"),
            found=("Hugo: Osm hřebíků a jedna podkova. Takhle jednoduché to bylo? To jsem mohl uhodnout.",
                   "Hugo: Eight nails and one horseshoe. Was it that simple? I could have guessed.")),
    ])

    c.chain(10, person("Spojovač Kazimír", "Casimir the Linker", "npc_teacher"),
        ("Deklarace hledá definici a definice deklaraci. Já je jen seznamuju.", "A declaration looks for its definition and vice versa. I merely introduce them."), [
        repair(("Spojky na druhé straně kmene", "Fittings beyond the Fallen Tree"),
            ("Vítr shodil kmen přes cestu, kudy nosím spojky k potrubí. Arnošt se ho pokusil odvalit kouzlem. Pomoz "
             "mu, ať stihnu zakázku.",
             "The wind brought a tree down across the track I use to carry the pipe fittings. Ernie tried to roll it "
             "clear with a spell. Give him a hand so I can finish the job."),
            by=person("Pomocník Arnošt", "Ernie the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Arnoštovo kouzlo", "Fix Ernie's spell")),
        cache(("Truhla se spojkami", "The Chest of Couplings"),
            ("Zmizely mi spojky na potrubí. Zahlédl jsem skřeta, jak odstrkal truhlu k lesní cestě. Vyžeň ho a "
             "podívej se dovnitř. Bez spojek vodu k výhni nepřivedu.",
             "My pipe fittings have gone missing. I saw a goblin pushing a chest towards the forest track. Drive him "
             "off and look inside. I need those fittings to get water to the forge."),
            ("Všechny spojky! A navíc dvě, které nejsou moje. Ty vrátím, ať nemám dluhy.",
             "Every coupling! And two that are not mine. I shall return them, so I have no debts."),
            enemy="goblin", guards=2, goal=("Truhla se spojkami", "The coupling chest")),
    ])

    c.chain(10, person("Kurýrka Dita", "Dita the Courier", "npc_messenger"),
        ("Balík nikdy neotevřu. Jen ho potřesu a hádám.", "I never open a parcel. I only shake it and guess."), [
        repair(("Vůz s balíky", "The Parcel Cart"),
            ("Poštovní vozík s balíky se zaklínil u cesty. Poslala jsem na něj kouzlo, ale pořád se ani nehne. Najdeš "
             "chybu?",
             "The post cart got stuck by the road with the parcels on board. I tried a spell and it still won't move. "
             "Can you spot the fault?"),
            by=person("Kurýrka Dita", "Dita the Courier", "npc_messenger"), obstacle="cart", prompt=("Opravit Ditino kouzlo", "Fix Dita's spell")),
        hunt(("Balík, který chrastí", "The Rattling Parcel"),
            ("Lapkové číhají na zásilky u cesty a jeden si vzal můj oblíbený balík, co chrastí. Vyžeň je, než si bude "
             "chtít prohlédnout, co je uvnitř.",
             "Bandits are waylaying parcels on the road and one took my favourite, the rattling one. Drive them off "
             "before he decides to see what's inside."),
            ("Balík chrastí stejně jako ráno. To je dobře. Neotevřu ho, ještě ne.",
             "The parcel rattles just as it did this morning. Good. I shall not open it, not yet."),
            enemy="bandit", count=4, champion=("Chrastič", "The Rattler"), strength=3.0, goal=("Lapkové s balíky",
                                                                                                "The parcel thieves")),
    ])

    c.chain(10, person("Kovářský učeň Blahoš", "Blair the Forge Apprentice", "npc_villager"),
        ("Výheň mi zpívá, když je dost horká. Dneska falešně.", "The forge sings to me when hot enough. Today it is off key."), [
        defend(("Železo před golemy", "Iron for the Forge"),
            ("U cesty mám bednu železa na další várku. Golemové už větří, co v ní je. Ubraň ji, než se vrátím od "
             "výhně.",
             "I've a crate of iron by the road for the next firing. The golems have already sniffed it out. Keep it "
             "safe while I finish at the forge."),
            ("Všechno železo zůstalo v bedně. To se mi u golemů ještě nestalo.",
             "All the iron is still in the crate. That's a first with golems about."),
            object="crate", prompt=("Hlídat železo", "Guard the iron"),
            waves=[("golem", 2), ("golem", 2)], goal=("Bedna železa", "The iron crate")),
        cache(("Skříňka s kleštěmi", "The Tong Box"),
            ("Mistr mi schoval kleště do skříňky a tu teď hlídá brouk velký jako tele. Odežeň ho, ať zjistím, jestli "
             "to mistr schoval líp, než brouk umí hrabat.",
             "My master put my tongs away in a box and now there's a beetle the size of a calf guarding it. Get it "
             "away so I can see whether my master hid the tongs better than the beetle can dig."),
            ("Kleště! A na víku vzkaz: „Vrať je.“ Vrátím. Slibuju.",
             "The tongs! And a note on the lid: \"Return them.\" I will. I promise."),
            enemy="bug", guards=1, goal=("Skříňka s kleštěmi", "The tong box")),
    ])

    c.chain(10, person("Polévkařka Jiřina", "Georgina the Soup Woman", "npc_baker"),
        ("Polévku vařím podle toho, kdo jde kolem. Dneska bude zelná, protože jdeš ty.", "I brew soup to suit whoever passes. Today it is cabbage, since you pass."), [
        scout(("Zbytky po nocležnících", "What the Travellers Left"),
            ("Mezi stromy někdo v noci rozdělal oheň. Byl daleko od cesty a ráno už zhasl. Jdi se podívat, co po těch "
             "lidech zbylo.",
             "Someone lit a fire among the trees last night, well away from the road. It was out by morning. Go and "
             "see what they left."),
            ("Kůrka a kus křídy? Kdo si k večeři vede účty? Ani já ne, a to chleba prodávám.",
             "A crust and a piece of chalk? Who keeps accounts over supper? Even I don't, and I sell bread."),
            object="find_food", prompt=("Prohlédnout zbytky jídla", "Inspect the scraps"),
            found=("Zůstala tu kůrka chleba, studený popel a kus křídy.",
                   "There's a bread crust, cold ash and a piece of chalk."),
            goal=("Pozůstatky po táboření", "The remains of a camp")),
        gather(("Zelí po cestě", "Cabbages on the Road"),
            ("Lapkové mi při útěku převrátili vozík se zelím. Posbírej hlávky, dokud nepřijdou goblini a neudělají z nich míče.",
             "The fleeing bandits tipped over my cabbage cart. Gather the heads before goblins turn up and use them as balls."),
            ("Pět hlávek! Bude polévka i pro Strážkyni. Ta si o ni neřekne, ale sní dvě.",
             "Five heads! There will be soup for the Gatekeeper too. She will not ask for it, but she will eat two bowls."),
            object="crop_veg", prompt=("Sebrat hlávku", "Pick up the cabbage"), count=5, goal=("Rozkutálené zelí", "The scattered cabbages")),
    ])
