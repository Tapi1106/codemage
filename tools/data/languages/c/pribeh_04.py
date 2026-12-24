"""Bratrstvo Hlubiny, oblast 4: šachta pod knihovnou a stará kniha výpůjček (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
MASA = person("Pekařka Máša", "Masha the Baker", "npc_baker")


def fill(c):
    c.main("r4_main", ("Katalog a kniha výpůjček", "The Catalogue and the Loan Book"),
        ("Šachta číslo 4 leží pod Městem Funkcí a kniha Bratrstva o ní zůstala v knihovně. Knihovnice Lexa by ji ráda vydala, jenže Archivář "
         "uzavřel všechna kouzla do nekonečných katalogů. Pomoz cechům města skládat kouzla z menších kouzel a pak se mu postav.",
         "Shaft number 4 lies under the City of Functions, and the Brotherhood's book about it stayed in the library. Librarian Lexa would gladly hand it over, "
         "but the Archivist has locked every spell into endless catalogues. Help the guilds build spells out of smaller spells, then face him."))
    c.main("r4_boss", ("Katalog, který nemá konec", "The Catalogue with No End"),
        ("Archivář střeží knihu o čtvrté šachtě a kouzlí funkcemi. Volá je dokola z polic, dává jim kopie místo originálů a přehlídne, kterou z nich zavolal. "
         "Rozbij mu kouzlo klávesou F. Změň, co funkci pošleš, dej jí adresu originálu místo kopie, nebo zavolej jinou funkci.",
         "The Archivist guards the book about the fourth shaft and casts with functions. He calls them round and round off the shelves, hands them copies "
         "instead of originals and loses track of which one he called. Break the spell with F. Change what you send the function, give it the address "
         "of the original instead of a copy, or call a different function."))

    c.chain(4, TONIK, ("Ludmila mi svěřila dopis. To znamená, že mi věří skoro jako kladivku.", "Ludmila trusted me with a letter. That means she trusts me almost like her hammer."), [
        delivery(("Dopis s pečetí cechu", "A Letter with the Guild Seal"),
            ("Ludmila píše Lexe, že potřebujeme knihu o čtvrté šachtě. Na dopise je cechovní pečeť z medu, protože vosk došel. "
             "Dones ho knihovnici dřív, než tu pečeť olíznu.",
             "Ludmila is writing to Lexa that we need the book about the fourth shaft. It bears a guild seal made of honey, as the wax ran out. "
             "Take it to the librarian before I lick the seal off."),
            to=person("Knihovnice Lexa", "Librarian Lexa", "npc_teacher"), prompt=("Předat dopis", "Hand over the letter"),
            found=("Lexa: Bratrstvo? Tu knihu mám pod třemi vrstvami prachu a jednou kočkou. Kočku odsunu, o zbytek se postarejte sami.",
                   "Lexa: The Brotherhood? That book lies under three layers of dust and one cat. I will shift the cat, the rest is up to you.")),
        cache(("Truhla ve sklepě knihovny", "The Chest in the Library Cellar"),
            ("Lexa ukázala na sklep. Je tam cechovní truhla, na zámku má číselník a kolem ní běhají brouci, co žerou pergamen. "
             "Zámek se otevře, jen když spočítáme, kolik stran kniha má. Každá kapitola je o stránku delší než ta před ní.",
             "Lexa pointed at the cellar. There is a guild chest with a dial on the lock, and parchment-eating bugs scurry around it. "
             "The lock opens only if we work out how many pages the book has. Each chapter is one page longer than the one before."),
            ("Truhla se otevřela! Brouci snědli jen rejstřík. Doufám, že to nebyla důležitá část.",
             "The chest is open! The bugs only ate the index. I hope that was not the important bit."),
            enemy="bug", guards=3, prompt=("Spočítat strany na zámku", "Count the pages on the lock"),
            own=task(("Kapitola číslo n má n stran. Vrať, kolik stran má kniha s kapitolami 1 až n. Kniha bez kapitol má 0 stran.",
                      "Chapter number n has n pages. Return how many pages a book with chapters 1 to n has. A book with no chapters has 0 pages."),
                entry="stran",
                starter="int stran(int n) {\n    if (n <= 0) {\n        return 0;\n    }\n    return 1 + stran(n - 1);\n}\n",
                solution="int stran(int n) {\n    if (n <= 0) {\n        return 0;\n    }\n    return n + stran(n - 1);\n}\n",
                tests=[{"args": [3], "expect": 6, "visible": True}, {"args": [5], "expect": 15, "visible": True},
                       {"args": [0], "expect": 0, "visible": False}, {"args": [1], "expect": 1, "visible": False}]),
            found=("Uvnitř leží Kniha výpůjček Bratrstva. U šachty 4 stojí: „Půjčen jeden kámen. Vrátit do jara.“ Které jaro, to tam nestojí.",
                   "Inside lies the Brotherhood's Loan Book. By shaft 4 it reads: \"One stone lent. Return by spring.\" Which spring, it does not say."),
            goal=("Truhla pod knihovnou", "The chest under the library")),
        scout(("Jméno vyškrtnuté z řádky", "A Name Struck from the Page"),
            ("Ludmila si knihu prohlížela dlouho a pak mlčky položila kladívko. To u ní znamená, že je to vážné. Přečti si stránku se seznamem členů.",
             "Ludmila looked at that book for a long while and then laid her hammer down in silence. With her that means it is serious. "
             "Read the page with the list of members."),
            ("Jedno jméno je přeškrtnuté tak silně, že se papír protrhl. Ludmila se o tom nechce bavit. Ještě ne.",
             "One name is struck through so hard the paper tore. Ludmila does not want to talk about it. Not yet."),
            object="event_lectern", prompt=("Přečíst seznam členů", "Read the list of members"),
            found=("V seznamu je jedna řádka vyškrtnutá a pod škrtem zbylo jen písmeno V.",
                   "One line of the list is struck out, and under the scratch only the letter V survives."),
            goal=("Stojan s knihou", "The book stand")),
    ], guild=True)

    c.chain(4, person("Písař Jeroným", "Jerome the Scribe", "npc_elder"),
        ("Nad každým i dělám dvě tečky. Pro jistotu.", "I dot every i twice. Just to be safe."), [
        gather(("Listy ve křoví", "Pages in the Bushes"),
            ("Vítr z podzemí mi vyfoukl listy rukopisu oknem rovnou do keřů. Posbírej je, prosím, a nic si nepřečti nahlas, ještě se suší inkoust.",
             "A draught from below blew the pages of my manuscript out of the window into the bushes. Gather them, please, and do not read them aloud, the ink is still wet."),
            ("Všechny stránky! Jen na té poslední je otisk něčeho mokrého a kulatého, jako by o ni někdo utřel kámen.",
             "All the pages! Only the last carries a damp round print, as if somebody had wiped a stone on it."),
            object="bush", prompt=("Vytáhnout list z keře", "Pull a page from the bush"), notes=[
                ("List s nadpisem: O pokladech pod městem.", "A page headed: On the treasures under the city."),
                ("List popsaný účtem za svíčky a inkoust.", "A page with a bill for candles and ink."),
                ("List s kresbou kamene, který v noci svítí.", "A page with a sketch of a stone that glows at night."),
                ("List se skvrnou od mokrého, kulatého předmětu.", "A page stained by something damp and round.")],
            goal=("Keře pod oknem", "Bushes below the window")),
        hunt(("Žrouti inkoustu", "Ink Gluttons"),
            ("Do písárny se nastěhovaly slizové a slízaly mi inkoust i s kalamářem. Pak mi psali po stole, a s chybami. Zbav mě jich.",
             "Slimes have moved into the scriptorium and licked up my ink, pot and all. Then they wrote on my desk, with spelling mistakes. Get rid of them for me."),
            ("Konečně ticho a čistý stůl. Jeden kalamář mi nechali. Plný pravopisných chyb, ale plný.",
             "Peace and a clean desk at last. They left me one inkpot. Full of spelling mistakes, but full."),
            enemy="slime_blue", count=4, goal=("Písárna", "The scriptorium")),
    ])

    c.chain(4, MASA, ("Na každý bochník vyryju svoje iniciály, ať je jasné, komu chutnal.", "I carve my initials into every loaf, so it is clear who enjoyed it."), [
        delivery(("Chléb pro hlídače brány", "Bread for the Gate Warden"),
            ("Hlídač brány kvůli třesení nemůže od brány a já nemůžu od pece. Dones mu bochník. Iniciály má nahoře, ať si ho nesplete s cizím.",
             "The gate warden cannot leave the gate with all this shaking, and I cannot leave the oven. Take him a loaf. My initials are on top so he does not mistake it for another."),
            to=person("Hlídač brány Vilém", "Will the Gate Warden", "npc_guard"), prompt=("Předat bochník", "Hand over the loaf"),
            found=("Vilém: M. P.! Konečně chleba s podpisem. Řekni Máše, že brána stojí a s tímhle bochníkem ještě chvíli vydrží.",
                   "Will: M.P.! At last a signed loaf. Tell Masha the gate still stands, and with this loaf it will last a while longer.")),
        riddle(("Počítadlo na peci", "The Counter on the Oven"),
            ("Na pec jsem si napsala počítadlo pečení. Hádáme se s dcerou, co ukáže po třech bochnících.",
             "I wrote a baking counter on the oven. My daughter and I are arguing about what it shows after three loaves."),
            by=MASA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
void pec(void) {
    static int bochniku = 0;
    bochniku++;
    printf("%d", bochniku);
}
int main(void) { pec(); pec(); pec(); }
""",
            answers=["123", "111", "333", "3"],
            hint=("Zjisti, jestli proměnná dostane nulu při každém volání, nebo jen jednou.", "Work out whether the variable gets zero at every call, or only once."),
            why=("Proměnná se slovem static vznikne jen jednou a mezi voláními si pamatuje hodnotu, takže postupně ukáže 1, 2 a 3.",
                 "A static variable is made only once and keeps its value between calls, so it shows 1, 2 and 3 in turn."),
            thanks=("Takže si to pec pamatuje. Dcera mi dluží koláč, to si zapíšu taky.", "So the oven remembers. My daughter owes me a pie, I shall record that too.")),
    ])

    c.chain(4, person("Sklář Vítek", "Vic the Glassblower", "npc_smith"),
        ("Zakázku počítám na prstech, které ještě nemám spálené.", "I count my orders on whichever fingers are not burnt yet."), [
        repair(("Vůz se sklem", "The Glass Cart"),
            ("Vůz s okny do knihovny se zaklínil uprostřed ulice a jeden otřes mi z něj udělá střepy. Kamarád Bořek zkusil kouzlo na vyprostění, "
             "ale vůz zůstal, kde byl. Pomoz mu.",
             "The cart with the library windows is wedged in the middle of the street, and one more tremor will turn them into shards. "
             "My friend Bore tried a freeing spell, but the cart stayed put. Help him."),
            by=person("Kamarád Bořek", "Bore the Friend", "npc_villager"), obstacle="cart", prompt=("Opravit Bořkovo kouzlo", "Fix Bore's spell")),
        cache(("Písek do tavicí pece", "Sand for the Furnace"),
            ("Jemný písek na sklo mi přivezli v okované bedně a u ní teď okouní lapkové. Myslí si, že je tam zlato. Zažeň je a otevři ji.",
             "My fine glass sand arrived in an iron-bound chest, and bandits are loitering over it. They think it holds gold. Chase them off and open it."),
            ("Písek! Lapkové budou zklamaní na celý týden. Já na celý týden zásobený.",
             "Sand! The bandits will be disappointed for a week. I shall be stocked for one."),
            enemy="bandit", guards=2, goal=("Bedna s pískem", "The sand chest")),
    ])

    c.chain(4, person("Posel Kuba", "Jake the Runner", "npc_messenger"),
        ("I když stojím, běžím. Na místě.", "Even when I stand still, I run. On the spot."), [
        repair(("Kmen na poštovní cestě", "A Trunk on the Post Road"),
            ("Přes poštovní cestu spadl strom a já ho přeskakuju třikrát denně s taškou dopisů. Spolužák Lubor na něj poslal kouzlo, ale to se zakuckalo. "
             "Oprav ho, ať můžu běžet rovně.",
             "A tree has fallen across the post road and I vault it three times a day with a bag of letters. My old schoolmate Lubor cast at it "
             "and the spell choked. Fix it so I can run straight."),
            by=person("Spolužák Lubor", "Lubor the Schoolmate", "npc_villager"), obstacle="log", prompt=("Opravit Luborovo kouzlo", "Fix Lubor's spell")),
        hunt(("Lupiči listů", "Letter Thieves"),
            ("Lapkové číhají u cesty a berou dopisy, nejradši ty s pečetí. Jeden z nich mává cizím razítkem. Zažeň je, než mi seberou tašku.",
             "Bandits lurk by the road and snatch letters, preferably sealed ones. One of them waves a stolen stamp. Drive them off before they take my bag."),
            ("Taška je u mě. V jedné obálce byl lístek „Vrátíme, až budeme moct.“ Bez podpisu.",
             "The bag is safe. One envelope held a slip: \"We will return it when we can.\" Unsigned."),
            enemy="bandit", count=3, champion=("Razítkář", "The Stamper"), strength=2.2, goal=("Lapkové u cesty", "Bandits by the road")),
    ])

    c.chain(4, person("Stavitelka Zdenka", "Zdena the Builder", "npc_ada"),
        ("Plány kreslím klackem do hlíny. Otřesy mi je pořád mažou.", "I draw my plans in the dirt with a stick. The tremors keep wiping them."), [
        defend(("Lešení u knihovny", "Scaffolding by the Library"),
            ("Golemové z knihovních sklepů se probudili a míří k mému lešení. Když spadne, spadne i půlka knihovny. "
             "Rozsviť signální pochodeň a drž je od něj.",
             "Golems from the library cellars have woken and are heading for my scaffolding. If it falls, half the library goes with it. "
             "Light the signal torch and keep them off it."),
            ("Lešení stojí a knihovna taky. Ty golemy probudilo to chvění, předtím prospali sto let.",
             "The scaffolding stands and so does the library. That shaking woke the golems, before it they slept a hundred years."),
            object="torch", prompt=("Rozsvítit signál a bránit lešení", "Light the signal and guard the scaffolding"),
            waves=[("golem", 1), ("golem", 2)], goal=("Lešení", "The scaffolding")),
        repair(("Kvádr místo základu", "A Block where the Footing Goes"),
            ("Kvádr na základy se odkutálel doprostřed staveniště a dělníci na něj kouzlí jeden přes druhého. Jedno z kouzel skoro funguje. Najdi v něm chybu.",
             "A footing block has rolled into the middle of the site, and the workmen are casting at it one over another. One of the spells very nearly works. Find its fault."),
            by=person("Dělník Fanda", "Freddie the Workman", "npc_guard"), obstacle="rock_big", prompt=("Opravit Fandovo kouzlo", "Fix Freddie's spell")),
    ])
