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
        ("Hydra útočí součty: seskupenými hlavami, jedem slepeným z písmen a údery z několika řádků. Stiskni F a rozbij ji. Ať HAVING nevybere žádnou skupinu, uber "
        "jedu písmena, nebo jí ukraď řádek s úderem.",
         "The Hydra attacks with sums: grouped heads, venom glued from letters and blows from several rows. Press F and break it. Make HAVING pick no group, take "
         "letters out of the venom, or steal a row of blows."))

    s.chain(5, OTYLIE, ("V bažině se nedá věřit ničemu, co se potápí. Ani dokladům.", "In a swamp you cannot trust anything that sinks. Not even documents."), [
        delivery(("Předvolání pro kupce", "A Summons for the Merchant"),
            ("Norbert Váha má v bažině sklad a dva sešity. Předvolání mu dones do ruky, ať netvrdí, že se utopilo. A poslouchej, co řekne o noci na neděli.",
             "Norbert Scales has a warehouse in the swamp and two notebooks. Put the summons in his hand, so he cannot claim it drowned. And listen to what he says "
             "about Saturday night."),
            to=NORBERT, prompt=("Doručit předvolání", "Serve the summons"),
            found=("Norbert: O půlnoci na neděli byl u mě Kolek a kupoval čistý pergamen. Nebo taky nebyl. Záleží, ve které knize budete listovat.",
                   "Norbert: At midnight on Saturday Peg was at my shop buying blank parchment. Or he was not. It depends which book you leaf through.")),
        gather(("Tři verze jedné noci", "Three Versions of One Night"),
            ("Blažej tvrdí, že byl do půlnoci sám v archivu. Norbert tvrdí opak a výběrčí má ještě třetí verzi. Matěj je nesl na rukávu a lístky mu rozfoukal vítr po molech. "
             "Posbírej je a čti pozorně časy.",
             "Blaise says he was alone in the archive until midnight. Norbert says the opposite and the tax man has a third version. Matthew was carrying the slips "
             "up his sleeve and the wind blew them across the jetties. "
             "Collect them and read the times carefully."),
            ("Tak o půlnoci byl buď v archivu, nebo u Norberta. Obojí najednou nejde. Někdo lže a lže o hodině.",
             "So at midnight he was either in the archive or at Norbert's. Not both. Somebody is lying, and lying about the hour."),
            object="find_papers", prompt=("Sebrat mokrý lístek", "Pick up the wet slip"), notes=[
                ("Blažejova výpověď: Do půlnoci jsem byl v archivu sám, pak jsem zhasl a šel domů.", "Blaise's statement: I was alone in the archive till midnight, "
                "then I blew out the light and went home."),
                ("Kniha pro výběrčího: Sobota, krám zavřen se západem slunce.", "The tax man's book: Saturday, shop closed at sunset."),
                ("Vzkaz Norbertova učedníka: O půlnoci klepal pán s razítkem v kapse. Otevřel jsem.", "A note from Norbert's boy: At midnight a gentleman with a "
                "stamp in his pocket knocked. I let him in.")],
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
        gather(("Lodičky na vodě", "Boats on the Water"),
            ("Na vodě mi pluje víc lodiček, než jich skládám. Nevím, proč je skládám, ruce to dělají samy. Posbírej je u vody, než mi odplavou.",
             "More boats float on the water than I fold. I do not know why I fold them, my hands do it by themselves. Gather them by the water before they drift away."),
            ("Tahle poslední je skládaná stejně jako moje, ale já ji neskládala. Kdo mi to vrací?",
             "This last one is folded just like mine, but I did not fold it. Who is giving them back to me?"),
            object="find_papers", prompt=("Sebrat lodičku", "Pick up the boat"), notes=[
                ("Lodička z březové kůry, složená na dva rohy.", "A boat of birch bark, folded to two points."),
                ("Lodička s nápisem tužkou: Vrať se. Písmo je roztřesené.", "A boat with pencilled words: Come back. The hand is shaky."),
                ("Lodička z pergamenu, na boku bílý prach. Skládaná úplně stejně jako ty ostatní.", "A parchment boat dusted white on the side. Folded just like all the others.")],
            goal=("Rozplavené lodičky", "The drifting boats")),
        cache(("Botička v truhle", "The Little Boot in the Chest"),
            ("Mám truhlu, co neotvírám. Slizy ji odtáhly z komory k vodě a já si nemůžu vzpomenout, co v ní leží. Vyžeň je a otevři ji.",
             "I have a chest I never open. Slimes have dragged it from the back room down to the water and I cannot think what lies inside. Chase them out and open it."),
            ("Dětská bota. Nikdy jsem děti neměla. Tak proč mi ta bota vhání slzy do očí?",
             "A child's boot. I never had a child. So why does this boot bring tears to my eyes?"),
            enemy="slime_blue", guards=2, found=("V truhle leží dětská botička a na jazyku má vyšité velké E.",
                "In the chest lies a child's little boot with a capital E stitched on the tongue."), goal=("Rozáliina truhla", "Rosalie's chest")),
    ])

    s.chain(5, person("Hrázný Kvido", "Guy the Dike Warden", "npc_guard"),
        ("Hráz vydržela. Zatím. Čtyřicet let zatím.", "The dike held. So far. Forty years so far."), [
        repair(("Kláda u vody", "The Log by the Water"),
            ("U vody, co ji hlídám, leží kláda a přes ni se nedostanu k hrázi. Syn to zkouší kouzlem, jenže místo aby kládu zvedl, jen ji otáčí.",
             "A log lies by the water I watch and I cannot get past it to my dike. My son is trying a spell, but instead of lifting the log it only rolls it over."),
            by=person("Kvidův syn Dominik", "Guy's son Dominic", "npc_villager"), obstacle="log", prompt=("Opravit Dominikovo kouzlo", "Fix Dominic's spell")),
        hunt(("Bahňák od hráze", "The Mudder by the Dike"),
            ("Modré slizy se rozlezly a ten největší žere kolíky z mé hráze. Když sežere poslední, hráz půjde i s námi. Zbav nás jich.",
             "Blue slimes are on the move and the biggest is eating the stakes out of my dike. When he eats the last one the dike goes, and us with it. Get rid of them."),
            ("Kolíky zůstaly tři, to stačí. Čtyřicet let zpátky jich nestačilo sto, to se tehdy utopilo celé Polno.",
             "Three stakes left, that will do. Forty years ago a hundred were not enough, the whole village of Polno went under."),
            enemy="slime_blue", count=4, champion=("Bahňák", "The Mudder"), strength=2.4, goal=("Slizí hnízdo", "The slime nest")),
    ])

    s.chain(5, person("Pletařka Jarmila", "Jarmila the Basket Weaver", "npc_ada"),
        ("Pletu koše a u toho si pletu, kdo mi dluží.", "I weave baskets and weave up who owes me money."), [
        riddle(("Kdo má nejvíc košů", "Who Has the Most Baskets"),
            ("Ryby chodí po koších a každý rybář jich má jiný počet. Dcera to sečetla po rybářích na tabulce. Co vypíše, než se pohádají?",
             "The fish go by the basket and each fisher has a different number. My daughter totted it up per fisher on a slate. What does it print before they fall out?"),
            by=person("Jarmilina dcera Eliška", "Jarmila's daughter Elsie", "npc_villager"),
            question=("Co dotaz vypíše?", "What does the query print?"),
            code="SELECT rybar, SUM(kosu) FROM ulovek\nGROUP BY rybar HAVING SUM(kosu) > 3;",
            tables={"ulovek": table("rybar kosu", ["Josef", 2], ["Matyáš", 3], ["Josef", 4])},
            answers=["Josef|6", "Josef|4", "Matyáš|3", "Josef|6, Matyáš|3"],
            hint=("Nejdřív sečti koše každého rybáře, teprve potom vyřaď ty, co jich mají málo.", "First add up each fisher's baskets, only then throw out the ones with too few."),
            why=("Josef má dva a čtyři, dohromady šest. Matyáš má tři a to není víc než tři.", "Josef has two and four, six altogether. Matthias has three and that "
            "is not more than three."),
            thanks=("Takže Josef má šest košů. Matyáš si bude stěžovat a dostane rybu navíc.", "So Josef has six baskets. Matthias will moan and get an extra fish.")),
        repair(("Vůz s proutím", "The Cart of Willow Rods"),
            ("Vůz s proutím se zabořil a přehradil cestu. Manžel ho tahá kouzlem a kouzlo tahá jeho. Pomoz mu.",
             "The willow cart has sunk and blocks the way. My husband is hauling it with a spell and the spell is hauling him. Help him."),
            by=person("Jarmilin muž Bořek", "Jarmila's husband Borek", "npc_villager"), obstacle="cart", prompt=("Opravit Bořkovo kouzlo", "Fix Borek's spell")),
    ])

    s.chain(5, person("Kačenářka Verunka", "Vera the Duck Keeper", "npc_baker"),
        ("Kachny se spočítat nedají. Plavou dokolečka.", "Ducks cannot be counted. They swim in circles."), [
        defend(("Vlci na kachny", "Wolves after the Ducks"),
            ("Vlci vyčmuchali hnízdo, kam mi kachny a husy chodí nocovat, a chtějí si je dát k obědu. Postav se před ně a nepusť je dál.",
             "Wolves have sniffed out the nest where my ducks and geese spend the night and want them for lunch. Stand in their way and let them go no further."),
            ("Všechny živé, jen jedna nemá peří na zadku. To přežije.",
             "All alive, only one has no feathers on its rump. It will live."),
            object="event_nest", prompt=("Zapískat na kachny a bránit hnízdo", "Whistle for the ducks and guard the nest"),
            waves=[("wolf", 2), ("wolf", 2), ("slime_blue", 3)], goal=("Kachní hnízdo", "The duck nest")),
        scout(("Kámen ze starého domu", "A Stone from an Old House"),
            ("Kachny sedávají na kameni, prý je to kus zdi ze starých stavení, co vzala voda. Podívej se na něj, něco je na něm vyryté.",
             "My ducks like to sit on a stone, said to be a piece of wall from the houses the water took. Take a look, something is carved on it."),
            ("Takže to byl dům a podle rysek v něm rostlo dítě. To je smutný kámen, ale kachnám je na něm dobře.",
             "So there was a house, and by the marks a child grew up in it. It is a sad stone, but the ducks like it."),
            object="rock", prompt=("Osahat rysky na kameni", "Feel the marks on the stone"),
            found=("Na kameni jsou rysky, jak rostlo dítě. Poslední sahá pod loket a jméno nad nimi někdo vyškrábal.",
                   "Height marks of a child run up the stone. The last reaches below your elbow and the name above them has been scraped away."),
            goal=("Zbytek zdi", "The remains of a wall")),
    ])

    s.chain(5, person("Lovec pijavic Bonifác", "Boniface the Leech Catcher", "npc_monk"),
        ("Pijavice jsou poctivé. Vezmou si, co potřebují, a pustí.", "Leeches are honest. They take what they need and let go."), [
        delivery(("Pijavice pro notářku", "Leeches for the Notary"),
            ("Notářka mi před měsícem objednala sklenici pijavic na závratě. Teď ji potkávám u Norberta a tváří se, že o ničem neví. Dones jí ji.",
             "The notary ordered a jar of leeches from me a month ago for her dizzy spells. Now I see her at Norbert's and she acts as if she knows nothing. Take it to her."),
            to=person("Notářka Judita Pečetní", "Judith Seal the Notary", "npc_villager"), prompt=("Předat sklenici", "Hand over the jar"),
            found=("Judita: Děkuju, Bonifáci. Ano, závratě. Přicházejí, když někdo mluví o lidech, co nejsou v knihách. Víc neřeknu.",
                   "Judith: Thank you, Boniface. Yes, dizzy spells. They come when somebody speaks of people who are in no book. I will say no more.")),
        repair(("Kámen k pijavicím", "The Stone on the Leech Path"),
            ("Na cestu, kudy chodím lovit pijavice, se skutálel kámen. Můj pomocník má kouzlo, ale zatím jím jen máchá.",
             "A stone has rolled onto the path I take to fish for leeches. My helper has a spell, but so far he only waves it about."),
            by=person("Pomocník Vašík", "Little Vince the helper", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vašíkovo kouzlo", "Fix Vince's spell")),
    ])
