"""Kancelář ztracených záznamů, oblast 11: stopa lodiček vede čtvrtěmi ke skladům."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
MATEJ = person("Posel Matěj Spis", "Matthew Docket the Messenger", "npc_messenger")


def fill(s):
    s.main("r11_main", ("Čtvrti a jejich kartotéky", "The Districts and their Files"),
        ("Za Branou leží Město Hlaviček, kde má každá čtvrť svou kartotéku a ulice mezi nimi vedou odkazy z jedné do druhé. Starostka Ota potřebuje, aby si čtvrti rozuměly. "
         "Kancelář tudy jde po lodičkách a zjišťuje, z kolika knih písař bral. Nauč se rozdělit data do tabulek, které na sebe drží.",
         "Beyond the Gate lies the City of Headers, where every district keeps its own files and the streets between them are links from one to another. Mayor Ota "
         "needs the districts to understand each other. "
         "The Office is following the boats through here to learn how many books the Scribe took from. Learn to split data into tables that hold on to one another."))

    s.chain(11, OTYLIE, ("Tři páry brýlí a stejně jsem se ráno ptala, kdo je ten kluk s rukávy.", "Three pairs of spectacles and still I asked this morning who the "
    "lad with the sleeves is."), [
        gather(("Lodičky v ulicích", "Boats in the Streets"),
            ("Od Brány sem ležely lodičky jedna za druhou. Rozfoukal je vítr po čtvrtích. Posbírej je. Jsou složené z listů, které někdo vytrhl jako vzpomínku, a na "
            "každé zbyl kousek knihy.",
             "Boats lay one after another from the Gate to here, and the wind has scattered them through the districts. Gather them. They are folded from leaves "
             "somebody kept as keepsakes, and each holds a bit of a book."),
            ("Čtyři knihy, ne jedna. Má je všechny pohromadě. A skládá je pořád stejně, i když jsou z různých listů.",
             "Four books, not one. He has them all together. And he folds them the same way every time, whatever the leaf."),
            object="find_papers", prompt=("Sebrat lodičku", "Pick up the boat"), notes=[
                ("Na okraji lodičky zbylo: kniha pekařů, dolní pec.", "Left on the edge of the boat: the bakers' book, lower oven."),
                ("Tahle je z knihy hajných a je na ní kresba psa.", "This one is from the gamekeepers' book, with a sketch of a dog."),
                ("Na třetí stojí: soupis salaší, list pátý.", "The third reads: register of sheep folds, fifth leaf."),
                ("Čtvrtá je z poslovské knihy a má na sobě kaňku jako náš rukáv.", "The fourth is from the messengers' book, with a blot like the one on our sleeve.")],
            goal=("Rozfoukané lodičky", "The wind-blown boats")),
        scout(("Stopy vozíku", "Cart Tracks"),
            ("Kolem posledních lodiček je v dlažbě bílý prach a v něm dvě rýhy od vozíku. Tak velký náklad se neveze v kapse. Podívej se, kam rýhy míří.",
             "Around the last boats white dust fills the cobbles, with two ruts from a handcart in it. You do not carry a load like that in your pocket. See where the ruts lead."),
            ("Ke Skladům. Vozík, plný sklenic a papíru. Ten člověk neschovává jednu knihu, schovává celý sklad.",
             "To the Warehouses. A cart full of jars and paper. This man is not hiding one book, he is hiding a whole store."),
            object="cart", prompt=("Sledovat rýhy", "Follow the ruts"),
            found=("Rýhy vedou bílým prachem k jihu, ke Skladům. Vozík po cestě táhl sklenice, pár jich tu vypadlo prázdných.",
                   "The ruts run through white dust south to the Warehouses. The cart was hauling jars, and a few empty ones fell off."),
            goal=("Rýhy v dlažbě", "The ruts in the cobbles")),
        delivery(("Jména na rukáv", "Names for a Sleeve"),
            ("Jména z lodiček jsem opsala na lístek. Dej je tomu klukovi s rukávy, o kterém mi stále vyprávíš. Ať si je zapíše, ať je aspoň někde.",
             "I have copied the names from the boats onto a slip. Give them to the lad with the sleeves that you keep telling me about. Let him write them down, so "
             "they are somewhere."),
            to=MATEJ, prompt=("Předat lístek se jmény", "Hand over the slip of names"),
            found=("Matěj: Prokop, Šimon, Ondřej, Zuzana. A já. Vidíš? I já jsem na lodičce. Takže mě někdo skládal a nezahodil.",
                   "Matthew: Prokop, Simon, Andrew, Susanna. And me. See? I am on a boat too. So somebody folded me and did not throw me away.")),
    ], guild=True)

    s.chain(11, person("Pošťačka Tonička", "Toni the Postwoman", "npc_messenger"),
        ("Dopisy bez adresáta nosím domů. Mám jich plný klobouk.", "I take letters with no addressee home. My hat is full of them."), [
        gather(("Rozsypaná pošta", "The Spilled Post"),
            ("Vítr mi roznesl celou brašnu po čtvrti. Některé dopisy nemají komu, ale stejně je musím posbírat, pošta se nezahazuje.",
             "The wind has emptied my whole bag over the district. Some letters have nobody to go to, but I must gather them all, you do not throw post away."),
            ("Všechny zpátky. Na jednom je jen čtvrť a pod ní prázdno. Ten dopis schovám, třeba se adresát najde.",
             "All back. One has only the district and below it nothing. I will keep it, perhaps the addressee will turn up."),
            object="find_letter", prompt=("Sebrat dopisy", "Pick up the letters"), count=5, goal=("Rozfoukaná pošta", "The blown post")),
        repair(("Kláda před poštou", "The Log before the Post Office"),
            ("Před poštovnou leží kláda a vozíky se vracejí. Bratr ji chce odkouzlit a kláda se mu jen protahuje.",
             "A log lies before the post office and the carts turn back. My brother wants to spell it away and the log only stretches itself."),
            by=person("Toniččin bratr Zikmund", "Toni's brother Sigmund", "npc_villager"), obstacle="log", prompt=("Opravit Zikmundovo kouzlo", "Fix Sigmund's spell")),
    ])

    s.chain(11, person("Natěrač Ferdinand", "Ferdinand the Painter", "npc_merchant"),
        ("Píšu jména čtvrtí na domy. Jeden dům dnes ráno jméno neměl.", "I paint the district names on houses. One house had no name this morning."), [
        repair(("Vůz s barvami", "The Paint Wagon"),
            ("Vůz s barvami se vysypal napříč cestou a fronta se tvoří. Pomocník má kouzlo, jenže plete si směr a vůz tlačí do škarpy.",
             "My paint wagon has spilled across the road and a queue is forming. My helper has a spell, but he mixes up the direction and shoves it into the ditch."),
            by=person("Pomocník Vendel", "Helper Wendell", "npc_villager"), obstacle="cart", prompt=("Opravit Vendelovo kouzlo", "Fix Wendell's spell")),
        scout(("Zabělené číslo", "The Whitened Number"),
            ("Na nástěnce s čísly domů je čerstvá bílá skvrna místo jednoho z nich. Netroufám si na ni sám. Jdi se na ni podívat.",
             "The board that lists the house numbers has a fresh white patch in place of one. I dare not touch it myself. Go and look."),
            ("Pod nátěrem je číslo čtrnáct. Namaluju ho znova. Kdo tam bydlí, ať ví, kam se vrací.",
             "Under the paint is a fourteen. I shall paint it back. Whoever lives there should know where he is coming home to."),
            object="notice_board", prompt=("Prohlédnout nástěnku", "Inspect the board"),
            found=("Pod bílou skvrnou prosvítá číslo čtrnáct a pod nástěnkou stojí pletený koš s chlebem.",
                   "A fourteen shows through the white patch, and a basket of bread stands under the board."),
            goal=("Nástěnka s čísly", "The house number board")),
    ])

    s.chain(11, person("Domovnice Amálie", "Amelia the Concierge", "npc_villager"),
        ("Mám klíč ode všech dveří a žádný od sklepa číslo sedm.", "I have a key to every door and none to cellar number seven."), [
        cache(("Kartotéka v komoře", "The File in the Box Room"),
            ("Kartotéku nájemníků mi zamkli do bedny slizy. Zámek chce přehled, ne celou kartotéku: kdo bydlí v které ulici. Zažeň je a otevři ji.",
             "Slimes have locked my tenants' file in a chest. The lock wants an overview, not the whole file: who lives in which street. Chase them off and open it."),
            ("Kartotéka suchá. A v ní jeden záznam bez nájemníka, jen klíč s vyrytým E. Kdo si vzal byt a neuvedl jméno?",
             "The file is dry. In it one entry with no tenant, only a key scratched with an E. Who takes a flat and gives no name?"),
            enemy="slime_blue", guards=2, found=("V bedně leží klíč s písmenem E a u něj zápis bez nájemníka.", "In the chest lies a key with the letter E beside an "
            "entry with no tenant."),
            own=task(("Vytvoř pohled bydliste, který z tabulek lide (jmeno, ulice_id) a ulice (id, nazev) ukáže jméno a název ulice.",
                      "Create a view bydliste that shows the name (jmeno) and street name (nazev) from the tables lide (jmeno, ulice_id) and ulice (id, nazev)."),
                starter="CREATE VIEW bydliste AS\nSELECT jmeno, ulice_id AS nazev\nFROM lide;\n",
                solution="CREATE VIEW bydliste AS\nSELECT lide.jmeno, ulice.nazev\nFROM lide\nJOIN ulice ON ulice.id = lide.ulice_id;\n",
                tests=[show_rows({"lide": table("jmeno ulice_id", ["Eva", 2]), "ulice": table("id nazev", [1, "Kovářská"], [2, "Tkalcovská"])}, [["Eva", "Tkalcovská"]], check="SELECT jmeno, nazev FROM bydliste"),
                       show_rows({"lide": table("jmeno ulice_id", ["Jan", 1], ["Lev", 1]), "ulice": table("id nazev", [1, "Kovářská"])}, [["Jan", "Kovářská"], ["Lev", "Kovářská"]], check="SELECT jmeno, nazev FROM bydliste"),
                       hide_rows({"lide": table("jmeno ulice_id", ["Ivo", 9]), "ulice": table("id nazev", [1, "Kovářská"])}, [], "ulice neexistuje", check="SELECT "
                       "jmeno, nazev FROM bydliste")]),
            goal=("Bedna s kartotékou", "The chest with the file")),
        delivery(("Klíč pro starostku", "A Key for the Mayor"),
            ("Starostka Ota si u mě zapomněla klíč od radnice a teď stojí před dveřmi. Odnes jí ho, než ji někdo zapíše jako tuláka.",
             "Mayor Ota left the town hall key at my place and now stands outside her own door. Take it to her before somebody writes her down as a vagrant."),
            to=person("Starostka Ota", "Mayor Ota", "npc_knight"), prompt=("Předat klíč", "Hand over the key"),
            found=("Starostka: Klíč! Díky. A mimochodem, ráno mi kdosi strčil pod dveře lodičku. Na ní stálo: Kde bydlím?",
                   "Mayor: The key! Thank you. By the way, somebody slipped a boat under my door this morning. It said: Where do I live?")),
    ])

    s.chain(11, person("Dlaždič Kornel", "Cornelius the Paver", "npc_smith"),
        ("Kladu kámen ke kameni a počítám je. Když mi jeden chybí, poznám to nohou.", "I lay stone by stone and count them. When one is missing, my feet know."), [
        hunt(("Jménokrad Hvízdal", "Whistler the Name Thief"),
            ("Po čtvrti chodí lapka, co vyvolává jména, aby je prodal. Prý má kupce ze Skladů. Vyžeň ho i s bandou, než mi ukradne i to moje.",
             "A bandit goes round the district calling names to sell them. They say he has a buyer at the Warehouses. Run him out with his gang before he takes mine."),
            ("Hvízdal utekl ke Skladům a pustil bednu s lístky jmen. Takže tam něco kupují. To řekni inspektorce.",
             "Whistler has fled to the Warehouses and dropped a box of name slips. So somebody there is buying. Tell the inspector."),
            enemy="bandit", count=3, champion=("Jménokrad Hvízdal", "Whistler the Name Thief"), strength=3.2, goal=("Hvízdalův kout", "Whistler's corner")),
        repair(("Balvan v dlažbě", "The Boulder in the Paving"),
            ("Jeden balvan se nechce nechat zadláždit a překáží. Učeň ho chce odkouzlit a kouzlo mu jen prší na boty.",
             "One boulder refuses to be paved over and gets in the way. My apprentice wants to spell it off and the spell only rains on his boots."),
            by=person("Kornelův učeň Radek", "Cornelius's apprentice Ray", "npc_villager"), obstacle="rock_big", prompt=("Opravit Radkovo kouzlo", "Fix Ray's spell")),
    ])

    s.chain(11, person("Studnař Prokš", "Proksh the Well Digger", "npc_guard"),
        ("Studna má dno a město taky. Někde to končí.", "A well has a bottom and so has a city. Somewhere it ends."), [
        riddle(("Studny po čtvrtích", "Wells by District"),
            ("Mám tabulku studní a tabulku čtvrtí a chci vědět, kde se kope nejvíc. Synovec mi to sepsal. Poradíš, co vypíše?",
             "I have a table of wells and a table of districts and want to know where the most digging goes on. My nephew wrote this. What does it print?"),
            by=person("Synovec Matouš", "Nephew Matty", "npc_villager"),
            question=("Co se vypíše?", "What gets printed?"),
            code="SELECT c.nazev, COUNT(*) FROM studny s\nJOIN ctvrti c ON s.ctvrt = c.id\nGROUP BY c.nazev ORDER BY COUNT(*) DESC LIMIT 1;",
            tables={"ctvrti": table("id nazev", [1, "Sever"], [2, "Jih"]), "studny": table("jmeno ctvrt", ["Stará", 2], ["Nová", 2], ["Mělká", 1])},
            answers=["Jih|2", "Sever|1", "Jih|3", "2|2"],
            hint=("Spoj studnu se čtvrtí přes číslo a pak počítej po čtvrtích.", "Match each well to its district by number, then count by district."),
            why=("Stará a Nová stojí na Jihu, Mělká na Severu. Nejvíc má Jih, dvě.", "Old and New are in the South, Shallow in the North. The South has the most, two."),
            thanks=("Na Jihu dvě. Takže na Severu kopu další, ať je klid.", "Two in the South. So I dig another one in the North, for peace.")),
        defend(("Vědra pod útokem", "Buckets under Attack"),
            ("Tam, kde chci kopat příští studnu, se usadily kostlivé přízraky a kradou vědra. Ubraň místo, než mi ukradnou i rumpál.",
             "Skeletal wraiths have settled where I mean to dig my next well and are stealing buckets. Defend the spot before they make off with the windlass."),
            ("Místo je volné. A v jednom vědru plave prázdná sklenice s korkem. Žádné jméno, jen bílá stopa po prstu.",
             "The spot is clear. In one of the buckets floats an empty corked jar. No name, only a white fingerprint."),
            object="barrel", prompt=("Postavit se k vědrům a bránit je", "Stand by the buckets and guard them"),
            waves=[("skeleton", 3), ("skeleton", 4), ("golem", 1)], goal=("Místo pro studnu", "The well site")),
    ])
