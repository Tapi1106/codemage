"""Kancelář ztracených záznamů, oblast 5: Blažejova a Norbertova výpověď si o půlnoci odporují. A Rozálie prostírá pro dva."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
NORBERT = person("Kupec Norbert Váha", "Norbert Scales the Merchant", "npc_merchant")
ROZALIE = person("Stará Rozálie", "Old Rosalie", "npc_villager")


def fill(s):
    s.main("r5_main", ("Hydra nad zatopenými poli", "The Hydra over the Drowned Fields"),
        ("Čarodějnice Runa žije uprostřed Bažiny Polí, tam, kde bývala úrodná pole, než je před čtyřiceti lety vzala Velká voda. "
         "Kancelář tu hledá kupce, co vede dvoje účetní knihy. Nauč se pracovat s celými řadami hodnot, pomoz lidem z bažiny a potom se postav Hydře v tůni.",
         "Witch Runa lives in the middle of the Swamp of Arrays, where fertile fields lay before the Great Flood took them forty years ago. "
         "The Office is here looking for a merchant who keeps two account books. Learn to work with whole rows of values, help the swamp folk, then face the Hydra in the pool."))
    s.main("r5_boss", ("Hlava za hlavou", "Head after Head"),
        ("Hydra útočí po řadách: hlava za hlavou, jed z textu a údery z pořadníku. Stiskni F a rozbij ji. Změň, kolik hlav se projde, "
         "vyprázdni jí jed, nebo nech kouzlo sáhnout za konec řady.",
         "The Hydra attacks in rows: head after head, venom from a text and blows from a queue. Press F and break it. Change how many heads are walked through, "
         "empty its venom, or make the spell reach past the end of the row."))

    s.chain(5, OTYLIE, ("V bažině se nedá věřit ničemu, co se potápí. Ani dokladům.", "In a swamp you cannot trust anything that sinks. Not even documents."), [
        delivery(("Předvolání pro kupce", "A Summons for the Merchant"),
            ("Norbert Váha má v bažině sklad a dva sešity. Předvolání mu dones do ruky, ať netvrdí, že se utopilo. A poslouchej, co řekne o noci na neděli.",
             "Norbert Scales has a warehouse in the swamp and two notebooks. Put the summons in his hand, so he cannot claim it drowned. And listen to what he says about Saturday night."),
            to=NORBERT, prompt=("Doručit předvolání", "Serve the summons"),
            found=("Norbert: O půlnoci na neděli byl u mě Kolek a kupoval čistý pergamen. Nebo taky nebyl. Záleží, ve které knize budete listovat.",
                   "Norbert: At midnight on Saturday Peg was at my shop buying blank parchment. Or he was not. It depends which book you leaf through.")),
        gather(("Tři verze jedné noci", "Three Versions of One Night"),
            ("Blažej tvrdí, že byl do půlnoci sám v archivu. Norbert tvrdí opak a výběrčí má ještě třetí verzi. Matěj je nesl na rukávu a lístky mu rozfoukal vítr po molech. "
             "Posbírej je a čti pozorně časy.",
             "Blaise says he was alone in the archive until midnight. Norbert says the opposite and the tax man has a third version. Matthew was carrying the slips up his sleeve and the wind blew them across the jetties. "
             "Collect them and read the times carefully."),
            ("Tak o půlnoci byl buď v archivu, nebo u Norberta. Obojí najednou nejde. Někdo lže a lže o hodině.",
             "So at midnight he was either in the archive or at Norbert's. Not both. Somebody is lying, and lying about the hour."),
            object="mooring_post", prompt=("Sebrat mokrý lístek", "Pick up the wet slip"), notes=[
                ("Blažejova výpověď: Do půlnoci jsem byl v archivu sám, pak jsem zhasl a šel domů.", "Blaise's statement: I was alone in the archive till midnight, then I blew out the light and went home."),
                ("Kniha pro výběrčího: Sobota, krám zavřen se západem slunce.", "The tax man's book: Saturday, shop closed at sunset."),
                ("Vzkaz Norbertova učedníka: O půlnoci klepal pán s razítkem v kapse. Otevřel jsem.", "A note from Norbert's boy: At midnight a gentleman with a stamp in his pocket knocked. I let him in.")],
            goal=("Lístky na molech", "Slips on the jetties")),
        cache(("Druhá účetní kniha", "The Second Account Book"),
            ("Norbert schoval pravdivou knihu do bedny a najal lapky, ať ji hlídají. Zámek chce vědět, kolik každý zákazník celkem utratil. "
             "Zažeň lapky a otevři ji.",
             "Norbert hid his true book in a chest and hired bandits to watch it. The lock wants to know how much each customer spent in total. "
             "Drive the bandits off and open it."),
            ("Kolek platil pergamenem o půlnoci a neznámý bochníkem. Takže Blažej o půlnoci lže. Zatím nevím proč. A ten bochník je z dolní pece.",
             "Peg paid for parchment at midnight and a stranger paid with a loaf. So Blaise is lying about midnight. I do not know why yet. And that loaf is from the lower oven."),
            enemy="bandit", guards=3, found=("Sobota o půlnoci: Kolek, čistý pergamen, bez daně. O řádek níž: neznámý beze jména, škrabka na pergamen, zaplaceno bochníkem.",
                "Saturday, midnight: Peg, blank parchment, untaxed. A line below: stranger with no name, a parchment scraper, paid with a loaf."),
            own=task(("Tabulka ucty má sloupce zakaznik a castka. Vypiš pro každého zákazníka, kolik utratil dohromady.",
                      "The table ucty has the columns zakaznik (customer) and castka (amount). Print how much each customer spent altogether."),
                starter="SELECT zakaznik, castka\nFROM ucty;\n",
                solution="SELECT zakaznik, SUM(castka)\nFROM ucty\nGROUP BY zakaznik;\n",
                tests=[show_rows({"ucty": table("zakaznik castka", ["Kolek", 3], ["Kruh", 5], ["Kolek", 4])}, [["Kolek", 7], ["Kruh", 5]]),
                       show_rows({"ucty": table("zakaznik castka", ["Váha", 2])}, [["Váha", 2]]),
                       hide_rows({"ucty": table("zakaznik castka")}, [], "prázdná kniha")]),
            goal=("Bedna s druhou knihou", "The chest with the second book")),
    ], guild=True)

    s.chain(5, ROZALIE, ("Prostírám pro dva. Jsem tu přitom sama.", "I lay the table for two. And I live here alone."), [
        gather(("Lodičky v rákosí", "Boats in the Reeds"),
            ("Na vodě mi pluje víc lodiček, než jich skládám. Nevím, proč je skládám, ruce to dělají samy. Vylov je z keřů u vody, ať mi neodplavou.",
             "More boats float on the water than I fold. I do not know why I fold them, my hands do it by themselves. Fish them out of the bushes by the water before they drift away."),
            ("Tahle poslední je skládaná stejně jako moje, ale já ji neskládala. Kdo mi to vrací?",
             "This last one is folded just like mine, but I did not fold it. Who is giving them back to me?"),
            object="bush", prompt=("Vylovit lodičku", "Fish out the boat"), notes=[
                ("Lodička z březové kůry, složená na dva rohy.", "A boat of birch bark, folded to two points."),
                ("Lodička s nápisem tužkou: Vrať se. Písmo je roztřesené.", "A boat with pencilled words: Come back. The hand is shaky."),
                ("Lodička z pergamenu, na boku bílý prach. Skládaná úplně stejně jako ty ostatní.", "A parchment boat dusted white on the side. Folded just like all the others.")],
            goal=("Rákosí u chalupy", "The reeds by the cottage")),
        cache(("Botička v truhle", "The Little Boot in the Chest"),
            ("V zadní komoře mám truhlu, co neotvírám. Zalezly do ní slizy a já si nemůžu vzpomenout, co v ní leží. Vyžeň je a otevři ji.",
             "In the back room is a chest I never open. Slimes have crawled into it and I cannot think what lies inside. Chase them out and open it."),
            ("Dětská bota. Nikdy jsem děti neměla. Tak proč mi ta bota vhání slzy do očí?",
             "A child's boot. I never had a child. So why does this boot bring tears to my eyes?"),
            enemy="slime_blue", guards=2, found=("V truhle leží dětská botička a na jazyku má vyšité velké E.",
                "In the chest lies a child's little boot with a capital E stitched on the tongue."), goal=("Truhla v komoře", "The chest in the back room")),
    ])

    s.chain(5, person("Hrázný Kvido", "Guy the Dike Warden", "npc_guard"),
        ("Hráz vydržela. Zatím. Čtyřicet let zatím.", "The dike held. So far. Forty years so far."), [
        repair(("Kláda na hrázi", "The Log on the Dike"),
            ("Na hrázi mi leží kláda a voda si kolem ní hledá cestu. Syn to zkouší kouzlem, jenže místo aby kládu zvedl, jen ji otáčí.",
             "A log lies on my dike and the water is finding a way round it. My son is trying a spell, but instead of lifting the log it only rolls it over."),
            by=person("Kvidův syn Vilda", "Guy's son Billy", "npc_villager"), obstacle="log", prompt=("Opravit Vildovo kouzlo", "Fix Billy's spell")),
        hunt(("Bahňák zpod hráze", "The Mudder under the Dike"),
            ("Pod hrází se rozlezly modré slizy a ten největší žere kolíky. Když sežere poslední, hráz půjde i s námi. Zbav nás jich.",
             "Blue slimes are swarming under the dike and the biggest is eating the stakes. When he eats the last one the dike goes, and us with it. Get rid of them."),
            ("Kolíky zůstaly tři, to stačí. Čtyřicet let zpátky jich nestačilo sto, to se tehdy utopilo celé Polno.",
             "Three stakes left, that will do. Forty years ago a hundred were not enough, the whole village of Polno went under."),
            enemy="slime_blue", count=4, champion=("Bahňák", "The Mudder"), strength=2.4, goal=("Patka hráze", "The foot of the dike")),
    ])

    s.chain(5, person("Pletařka Jarmila", "Jarmila the Basket Weaver", "npc_ada"),
        ("Pletu koše a u toho si pletu, kdo mi dluží.", "I weave baskets and weave up who owes me money."), [
        riddle(("Kdo má nejvíc košů", "Who Has the Most Baskets"),
            ("Ryby chodí po koších a každý rybář jich má jiný počet. Dcera to sečetla po rybářích na tabulce. Co vypíše, než se pohádají?",
             "The fish go by the basket and each fisher has a different number. My daughter totted it up per fisher on a slate. What does it print before they fall out?"),
            by=person("Jarmilina dcera Eliška", "Jarmila's daughter Elsie", "npc_villager"),
            question=("Co dotaz vypíše?", "What does the query print?"),
            code="SELECT rybar, SUM(kosu) FROM ulovek\nGROUP BY rybar HAVING SUM(kosu) > 3;",
            tables={"ulovek": table("rybar kosu", ["Josef", 2], ["Hynek", 3], ["Josef", 4])},
            answers=["Josef|6", "Josef|4", "Hynek|3", "Josef|6, Hynek|3"],
            hint=("Nejdřív sečti koše každého rybáře, teprve potom vyřaď ty, co jich mají málo.", "First add up each fisher's baskets, only then throw out the ones with too few."),
            why=("Josef má dva a čtyři, dohromady šest. Hynek má tři a to není víc než tři.", "Josef has two and four, six altogether. Hynek has three and that is not more than three."),
            thanks=("Takže Josef má šest košů. Hynek si bude stěžovat a dostane rybu navíc.", "So Josef has six baskets. Hynek will moan and get an extra fish.")),
        repair(("Vůz s proutím", "The Cart of Willow Rods"),
            ("Vůz s proutím se zabořil a přehradil cestu k brodu. Manžel ho tahá kouzlem a kouzlo tahá jeho. Pomoz mu.",
             "The willow cart has sunk and blocks the way to the ford. My husband is hauling it with a spell and the spell is hauling him. Help him."),
            by=person("Jarmilin muž Bořek", "Jarmila's husband Boris", "npc_villager"), obstacle="cart", prompt=("Opravit Bořkovo kouzlo", "Fix Boris's spell")),
    ])

    s.chain(5, person("Kačenářka Verunka", "Vera the Duck Keeper", "npc_baker"),
        ("Kachny se spočítat nedají. Plavou dokolečka.", "Ducks cannot be counted. They swim in circles."), [
        defend(("Kachní ostrůvek", "The Duck Island"),
            ("Vlci přes vyschlé rameno dobrodili na ostrůvek a chtějí si ulovit husu s kachnou k obědu. Postav se před ostrůvek a nepusť je dál.",
             "Wolves have waded across the dried arm to the island and want a goose with a duck for lunch. Stand before the island and let them go no further."),
            ("Všechny živé, jen jedna nemá peří na zadku. To přežije.",
             "All alive, only one has no feathers on its rump. It will live."),
            object="banner_1", prompt=("Zapískat na kachny a bránit ostrůvek", "Whistle for the ducks and guard the island"),
            waves=[("wolf", 2), ("wolf", 2), ("slime_blue", 3)], goal=("Ostrůvek", "The island")),
        scout(("Stará zeď ve vodě", "The Old Wall in the Water"),
            ("Kachny sedí na zdi, co vystupuje z vody. Babička říkala, že tam stála stavení. Podívej se na tu zeď, prý je na ní něco vyryté.",
             "My ducks sit on a wall that pokes out of the water. Gran used to say houses stood there. Take a look, they say something is carved on it."),
            ("Takže tam byl dům a podle rysek v něm rostlo dítě. To je smutná zeď, ale kachnám na ní je dobře.",
             "So there was a house, and by the marks a child grew up in it. It is a sad wall, but the ducks like it."),
            object="rock", prompt=("Osahat rysky ve zdi", "Feel the marks in the wall"),
            found=("Na zdi jsou rysky, jak rostlo dítě. Poslední sahá pod loket a jméno nad nimi někdo vyškrábal.",
                   "Height marks of a child run up the wall. The last reaches below your elbow and the name above them has been scraped away."),
            goal=("Zeď v bažině", "The wall in the swamp")),
    ])

    s.chain(5, person("Lovec pijavic Bonifác", "Boniface the Leech Catcher", "npc_monk"),
        ("Pijavice jsou poctivé. Vezmou si, co potřebují, a pustí.", "Leeches are honest. They take what they need and let go."), [
        delivery(("Sklenice pro notářku", "A Jar for the Notary"),
            ("Notářka mi před měsícem objednala sklenici pijavic na závratě. Teď ji potkávám u Norberta a tváří se, že o ničem neví. Dones jí ji.",
             "The notary ordered a jar of leeches from me a month ago for her dizzy spells. Now I see her at Norbert's and she acts as if she knows nothing. Take it to her."),
            to=person("Notářka Judita Pečetní", "Judith Seal the Notary", "npc_villager"), prompt=("Předat sklenici", "Hand over the jar"),
            found=("Judita: Děkuju, Bonifáci. Ano, závratě. Přicházejí, když někdo mluví o lidech, co nejsou v knihách. Víc neřeknu.",
                   "Judith: Thank you, Boniface. Yes, dizzy spells. They come when somebody speaks of people who are in no book. I will say no more.")),
        repair(("Kámen na brodu", "The Stone in the Ford"),
            ("Brodem chodím lovit a do něj se skutálel kámen. Můj pomocník má kouzlo, ale zatím jím jen máchá.",
             "I wade the ford to fish for leeches and a stone has rolled into it. My helper has a spell, but so far he only waves it about."),
            by=person("Pomocník Vašík", "Little Vince the helper", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vašíkovo kouzlo", "Fix Vince's spell")),
    ])
