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
            object="crate", prompt=("Sebrat štítek", "Pick up the label"), notes=[
                ("Štítek: „KÁMEN 002, váha 3,5.“ Psáno pečlivě s nulami.", "Label: \"STONE 002, weight 3.5.\" Carefully written with leading zeros."),
                ("Štítek: „KÁMEN 005, váha 4,0. Pozor, kluzké.“", "Label: \"STONE 005, weight 4.0. Caution, slippery.\""),
                ("Štítek: „KÁMEN 009, váha 2,75. Nesmí zmoknout.“", "Label: \"STONE 009, weight 2.75. Keep dry.\""),
                ("Štítek s adresou: „Sklad za Městem Hlaviček, dvoje vrata.“", "Address label: \"Store beyond the Header City, the double gate.\"")],
            goal=("Štítky na cestě", "Labels on the road")),
        cache(("Skříňka se seznamem", "The Box with the List"),
            ("Štítky mluví o seznamu zásilek a ten leží v okované skříňce pod mýtným. Zámek chce celkovou váhu zásilek. Zažeň lapky a spočítej ji.",
             "The labels mention a shipment list, and it lies in an iron box under the toll post. The lock wants the total weight of the shipments. Drive off the bandits and work it out."),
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
            goal=("Skříňka pod mýtem", "The box under the toll post")),
        defend(("Strážní oheň u brány", "The Watch Fire at the Gate"),
            ("Šachta 10 je hned u brány a Dlužníci se v noci vracejí pro zapomenutý kámen. Rozdělej oheň a drž je od šachty, než zasunu závoru.",
             "Shaft 10 is right beside the gate, and the Debtors come back by night for a stone they forgot. Light the fire and keep them off the shaft until I slide the bar home."),
            ("Závora sedí a kámen 10 zůstal. Poslední z nich řekl: „Vilma se bude zlobit.“ Kdo je to Vilma? To jméno jsem už někde viděl, a jen napůl.",
             "The bar is home and stone 10 stays. The last one said: \"Wilma will be cross.\" Who is Wilma? I have seen that name before, though only half of it."),
            object="torch", prompt=("Rozdělat strážní oheň", "Light the watch fire"),
            waves=[("bandit", 3), ("golem", 2), ("bandit", 3)],
            found=("Kámen 10 je v lůžku a Dlužníci utekli do tmy.", "Stone 10 sits in its bed and the Debtors have fled into the dark."),
            goal=("Šachta u brány", "The shaft by the gate")),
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
            hint=("Číslo uvnitř procenta říká, na kolik míst se hodnota doplní a jak.", "The number inside the percent says how many places the value is padded to and with what."),
            why=("%03d doplní nulami na tři místa, %.1f nechá jedno desetinné místo a %2d doplní mezerou na dvě místa.",
                 "%03d pads with noughts to three places, %.1f keeps one decimal and %2d pads with a space to two places."),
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
        repair(("Kmen přes vodovod", "A Log across the Conduit"),
            ("Vítr shodil kmen na potrubí, které spojuje kovárnu s výhní. Můj pomocník na něj kouzlil a kouzlo nedošlo ani k němu. Oprav mu ho.",
             "The wind has dropped a trunk on the pipe that joins the forge to the hearth. My helper cast at it and the spell did not even reach it. Fix it for him."),
            by=person("Pomocník Arnošt", "Ernie the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Arnoštovo kouzlo", "Fix Ernie's spell")),
        cache(("Truhla se spojkami", "The Chest of Couplings"),
            ("Spojky na potrubí mi odnesl kdosi do truhly a nechal u ní hlídat goblina. Zažeň ho a otevři. Bez spojek se nic nespojí, ani já.",
             "Someone has carted my pipe couplings off into a chest and left a goblin to watch. Chase it off and open up. Without couplings nothing joins, not even me."),
            ("Všechny spojky! A navíc dvě, které nejsou moje. Ty vrátím, ať nemám dluhy.",
             "Every coupling! And two that are not mine. I shall return them, so I have no debts."),
            enemy="goblin", guards=2, goal=("Truhla se spojkami", "The coupling chest")),
    ])

    c.chain(10, person("Kurýrka Dita", "Dita the Courier", "npc_messenger"),
        ("Balík nikdy neotevřu. Jen ho potřesu a hádám.", "I never open a parcel. I only shake it and guess."), [
        repair(("Vůz s balíky", "The Parcel Cart"),
            ("Na poštovní vozík s balíky jsem poslala kouzlo, které ho mělo vytáhnout z bahna, a ono se místo toho zaseklo taky. Najdeš chybu?",
             "I sent a spell at my parcel cart to drag it out of the mud, and the spell got stuck as well. Can you find the fault?"),
            by=person("Kurýrka Dita", "Dita the Courier", "npc_messenger"), obstacle="cart", prompt=("Opravit Ditino kouzlo", "Fix Dita's spell")),
        hunt(("Lupiči zásilek", "Parcel Thieves"),
            ("Lapkové u mýtného berou balíky a jeden si vzal můj oblíbený, co chrastí. Vyžeň je. Chci ho zpátky, než z něj někdo setřese tajemství.",
             "Bandits by the toll post are snatching parcels, and one took my favourite rattling one. Drive them out. I want it back before someone shakes its secret out."),
            ("Balík chrastí stejně jako ráno. To je dobře. Neotevřu ho, ještě ne.",
             "The parcel rattles just as it did this morning. Good. I shall not open it, not yet."),
            enemy="bandit", count=4, champion=("Chrastič", "The Rattler"), strength=3.0, goal=("Lapkové u mýtného", "Bandits by the toll post")),
    ])

    c.chain(10, person("Kovářský učeň Blahoš", "Blair the Forge Apprentice", "npc_villager"),
        ("Výheň mi zpívá, když je dost horká. Dneska falešně.", "The forge sings to me when hot enough. Today it is off key."), [
        defend(("Výheň před golemy", "The Forge against Golems"),
            ("Od cesty se ženou golemové a jdou po zásobě železa. Zazvoň na zvonec a drž je od výhně, dokud nevyndám poslední kus.",
             "Golems are stomping in from the road after my stock of iron. Ring the bell and keep them off the hearth until I have drawn out the last piece."),
            ("Kus je venku a rovný. Výheň zpívá čistě. Nebo mi zvoní v uších, to nevím.",
             "The piece is out and straight. The forge sings true. Or my ears are ringing, I cannot tell."),
            object="event_bell", prompt=("Zazvonit a bránit výheň", "Ring the bell and guard the forge"),
            waves=[("golem", 2), ("golem", 2)], goal=("Výheň", "The hearth")),
        cache(("Skříňka s kleštěmi", "The Tong Box"),
            ("Kleště mi mistr schoval do skříňky, aby mi nezapadly, a teď ji hlídá brouk velký jako tele. Zažeň ho a otevři.",
             "My master locked the tongs in a box so I would not lose them, and now a bug as big as a calf guards it. Drive it off and open it."),
            ("Kleště! A na víku vzkaz: „Vrať je.“ Vrátím. Slibuju.",
             "The tongs! And a note on the lid: \"Return them.\" I will. I promise."),
            enemy="bug", guards=1, goal=("Skříňka s kleštěmi", "The tong box")),
    ])

    c.chain(10, person("Polévkařka Jiřina", "Georgina the Soup Woman", "npc_baker"),
        ("Polévku vařím podle toho, kdo jde kolem. Dneska bude zelná, protože jdeš ty.", "I brew soup to suit whoever passes. Today it is cabbage, since you pass."), [
        scout(("Kotel v mlze", "The Cauldron in the Mist"),
            ("U cesty stojí cizí kotel, který v noci kouřil. Ani jedna polévka ode mě to nebyla. Jdi se podívat, co v něm někdo vařil.",
             "A stranger's cauldron smoked by the road last night. None of the soups were mine. Go and see what someone was cooking in it."),
            ("Zbytky chleba a kus křídy? To byli ti samí. Jí se jim u cesty a píšou si účty.",
             "Bread crusts and a stick of chalk? Same lot. They eat by the road and keep their accounts."),
            object="event_cargo", prompt=("Nahlédnout do kotle", "Peek into the cauldron"),
            found=("Kotel je prázdný, jen na dně leží kůrka a kus křídy.", "The cauldron is empty but for a crust and a stick of chalk."),
            goal=("Cizí kotel", "The stranger's cauldron")),
        gather(("Zelí po cestě", "Cabbages on the Road"),
            ("Lapkové mi při útěku převrátili vozík se zelím. Posbírej hlávky, dokud nepřijdou goblini a neudělají z nich míče.",
             "The fleeing bandits tipped over my cabbage cart. Gather the heads before goblins turn up and use them as balls."),
            ("Pět hlávek! Bude polévka i pro Strážkyni. Ta si o ni neřekne, ale sní dvě.",
             "Five heads! There will be soup for the Gatekeeper too. She will not ask for it, but she will eat two bowls."),
            object="crop_veg", prompt=("Sebrat hlávku", "Pick up the cabbage"), count=5, goal=("Rozkutálené zelí", "The scattered cabbages")),
    ])
