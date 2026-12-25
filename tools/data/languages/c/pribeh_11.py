"""Bratrstvo Hlubiny, oblast 11: v Městě Hlaviček chodí žádosti bez těla a za dvojitými vraty se skrývá sklad (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
ZORA = person("Notářka Zora", "Nora the Notary", "npc_teacher")


def fill(c):
    c.main("r11_main", ("Hlavička bez těla", "A Header without a Body"),
        ("Šachta číslo 11 leží pod Městem Hlaviček, kde je každá čtvrť jeden soubor a ulice mezi nimi vedou přes hlavičky. "
         "Do města chodí žádosti o kameny, které mají jen nadpis a žádné tělo. Starostka Ota potřebuje čtvrti spojit a Bratrstvo potřebuje zjistit, kdo je posílá.",
         "Shaft number 11 lies under the Header City, where every district is a file and the streets between them run through headers. Requests for stones "
         "arrive with a heading and no body at all. Mayor Ota needs her districts joined up, and the Brotherhood needs to learn who is sending them."))

    c.chain(11, TONIK, ("Lidi mi dávají lístky s nadpisy a nic pod nimi. Jako ty domácí úkoly, co jsem odkládal.", "People hand me slips with headings and nothing beneath. Like the homework I used to put off."), [
        scout(("Vývěska s žádostmi", "The Board of Requests"),
            ("Na vývěsce u cesty visí spousta papírů, všechny s nadpisem „Žádost o kámen“. Ludmila říká, ať se "
             "podíváš, jestli je aspoň na jednom taky nějaký text.",
             "The board by the road is covered in papers headed ‘Stone Request’. Ludmila wants you to see if any of "
             "them have anything written below the heading."),
            ("Ani jedna! Jen nadpisy a v rohu vždycky stejná dvojitá vrata. Takže to není náhoda, to je adresa.",
             "Not one! Just headings and always the same double gate in the corner. So it is no accident, it is an address."),
            object="notice_board", prompt=("Prohlédnout vývěsku", "Read the board"),
            found=("Žádosti mají nadpis a podpis, ale prostředek je prázdný. V rohu je vždy nakreslená dvojitá vrata.",
                   "Each request has a heading and a signature, but the middle is blank. A double gate is drawn in every corner."),
            goal=("Vývěska u cesty", "Roadside noticeboard")),
        repair(("Vůz na stopě ke skladu", "A Cart on the Trail to the Storehouse"),
            ("Na cestě podle značky s vraty stojí vůz bez koní a nikdo s ním nechce hnout. Zkusil jsem kouzlo a vůz "
             "se jen otřásl. Oprav mi ho.",
             "There's a horseless cart blocking the route marked with the double doors, and nobody wants to move it. "
             "I tried a spell and the cart only shook. Can you fix it?"),
            by=TONIK, obstacle="cart", prompt=("Opravit Toníkovo kouzlo", "Fix Tony's spell")),
        cache(("Mapa ve střežené truhle", "A Map under Guard"),
            ("U cesty je truhla a kolem ní sedí lapkové. Na zámku je stejná značka s dvojitými vraty. Vyžeň je a "
             "spočítej žádosti, které mají nadpis, ale žádný text.",
             "There's a chest by the road with bandits sitting round it. Its lock bears the same double-door mark. "
             "Drive them off and count the requests that have a heading with nothing written below it."),
            ("Mapa skladů! Zakroužkované jsou Sklady a u nich stojí: „Vilma ví.“ Já tu Vilmu neznám, ale Ludmila z toho jména asi zbledne.",
             "A map of stores! The Warehouses are circled and beside them: \"Wilma knows.\" I do not know this Wilma, but I suspect Ludmila will turn pale at the name."),
            enemy="bandit", guards=2, prompt=("Spočítat prázdné žádosti", "Count the empty requests"),
            own=task(("Žádost i má hlavicky[i] řádků v nadpisu a tela[i] řádků textu. Vrať, kolik z prvních n žádostí má nadpis, ale žádné tělo.",
                      "Request i has hlavicky[i] lines of heading and tela[i] lines of text. Return how many of the first n requests have a heading but no body."),
                entry="prazdne",
                starter="int prazdne(const int hlavicky[], const int tela[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        if (hlavicky[i] > 0 || tela[i] == 0) pocet++;\n    }\n    return pocet;\n}\n",
                solution="int prazdne(const int hlavicky[], const int tela[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        if (hlavicky[i] > 0 && tela[i] == 0) pocet++;\n    }\n    return pocet;\n}\n",
                tests=[{"args": [[1, 2, 0], [0, 3, 0], 3], "expect": 1, "visible": True}, {"args": [[1, 1], [0, 0], 2], "expect": 2, "visible": True},
                       {"args": [[0], [0], 1], "expect": 0, "visible": False}, {"args": [[3], [2], 1], "expect": 0, "visible": False}]),
            goal=("Truhla se značkou vrat", "Chest with the double-door mark")),
    ], guild=True)

    c.chain(11, ZORA, ("Co není napsané, to se nestalo. Proto píšu i o tom, co se nestalo.", "What is not written did not happen. So I write down what did not happen too."), [
        delivery(("Sčítání škod pro starostku", "A Damage Tally for the Mayor"),
            ("Po každém otřesu se někomu poškodí dům a já to všechno zapisuju. Dones soupis škod starostce, než ho "
             "odnese vítr.",
             "Every tremor damages somebody's house and I write it all down. Take the damage tally to the mayor "
             "before the wind carries it off."),
            to=person("Starostka Ota", "Mayor Ota", "npc_elder"), prompt=("Předat sepis", "Hand over the list"),
            found=("Ota: Osmadvacet oken a jedna věž. To je na jeden týden dost. Řekni Zoře, že ji mám za hrdinku.",
                   "Ota: Twenty-eight windows and one tower. That is enough for a week. Tell Nora I count her a hero.")),
        cache(("Pečetní skříňka", "The Seal Box"),
            ("Městská pečeť je v okované skříňce a k té se přidali dva goblini, kteří si jdou pro razítko. Zažeň je a otevři ji, ať nic neorazítkují.",
             "The city seal sits in an iron box, and two goblins have joined it, after a stamp of their own. Chase them off and open it before they stamp anything."),
            ("Pečeť je v bezpečí a mé ruce zase čisté. Goblin, co chce razítko, to je nejhorší druh.",
             "The seal is safe and my hands are clean again. A goblin who wants a stamp is the worst kind."),
            enemy="goblin", guards=2, goal=("Skříňka s pečetí", "The seal box")),
    ])

    c.chain(11, person("Strážný Ferda", "Freddie the Watchman", "npc_guard"),
        ("Bránu otevírám jen jednou. Kdo klepe podruhé, ten už je uvnitř.", "I open the gate only once. Whoever knocks twice is inside already."), [
        riddle(("Kolikátý jsi", "Which Visitor"),
            ("Každému, kdo projde, dávám číslo. Nové počítadlo začíná desítkou, ale nejsem si jistý, jaká čísla "
             "dostanou první tři lidé. Podíváš se?",
             "I give everyone who passes a number. The new counter starts at ten, but I'm unsure what numbers the "
             "first three people will get. Will you take a look?"),
            by=person("Strážný Ferda", "Freddie the Watchman", "npc_guard"), question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
static int citac(void) {
    static int n = 10;
    return n++;
}
int main(void) {
    int a = citac(), b = citac();
    printf("%d %d %d", a, b, citac());
}
""",
            answers=["10 11 12", "11 12 13", "10 10 10", "10 10 11"],
            hint=("Dvě věci se rozhodují: jestli si n pamatuje hodnotu a jestli se vrací před zvýšením, nebo po něm.",
                  "Two things decide it: whether n remembers its value and whether the value returns before or after it goes up."),
            why=("Proměnná static si hodnotu pamatuje. n++ vrátí starou hodnotu a teprve potom přičte jedničku.",
                 "A static variable remembers its value. n++ returns the old value and only then adds one."),
            thanks=("Deset, jedenáct, dvanáct. Takže jsem nespal, to já jen počítal.", "Ten, eleven, twelve. So I was not asleep, merely counting.")),
        defend(("Louč na obchůzce", "A Torch on the Night Round"),
            ("Lapkové se zase motají lesem. Rozsviť hlídkovou louč a drž je od stezky, dokud se nevrátím z obchůzky. "
             "V noci tu lidé chodí naslepo.",
             "Bandits are back in the woods. Light the watch torch and keep them away from the path till I return "
             "from my rounds. People can barely see where they're going at night."),
            ("Stezka je volná. Odnesli si škrábance a nechali tu žebřík. Odjakživa mě zajímalo, kam s ním chodí.",
             "The path's clear. They took a few scratches and left a ladder. I've always wondered where they go with "
             "it."),
            object="torch", prompt=("Rozsvítit louč a hlídat stezku", "Light the torch and guard the path"),
            waves=[("bandit", 3), ("bandit", 4)], goal=("Hlídka na lesní stezce",
                                                        "The watch on the woodland path")),
    ])

    c.chain(11, person("Mostař Bedřich", "Frederick the Bridge Keeper", "npc_villager"),
        ("Na každý most mám jedno přísloví a na každé přísloví jeden most.", "I have a proverb for every bridge and a bridge for every proverb."), [
        repair(("Kláda na cestě mezi čtvrtěmi", "A Log between Districts"),
            ("Na cestu mezi čtvrtěmi spadla kláda a lidé ji musí obcházet. Metoděj na ni vyzkoušel kouzlo, ale kláda "
             "zůstala ležet. Oprav ho.",
             "A log fell across the route between districts and people have to walk round it. Matthew tried a spell "
             "on it, but it stayed put. Can you fix it?"),
            by=person("Kovář Metoděj", "Matthew the Smith", "npc_smith"), obstacle="log", prompt=("Opravit Metodějovo kouzlo", "Fix Matthew's spell")),
        hunt(("Vlci mezi domy a vodou", "Wolves between the Houses and the Water"),
            ("Od vody se k domům zatoulali vlci. Číhají na každého, kdo obchází překážku zkratkou. Vyžeň je, ať mají "
             "lidé kudy projít.",
             "Wolves have strayed up from the water towards the houses. They're lying in wait for anyone taking a "
             "shortcut around the blockage. Drive them off so people can get through."),
            ("U vody je klid. Až si ji budu chtít zkrátit já, už mě nikdo nevyžene.",
             "It's quiet by the water again. Next time I take the shortcut I'll get through without being chased."),
            enemy="wolf", count=3, champion=("Brodník", "The Wader"), strength=3.0, goal=("Vlci cestou k vodě",
                                                                                           "Wolves on the way to the water")),
    ])

    c.chain(11, person("Zeměměřička Tamara", "Tamara the Surveyor", "npc_ada"),
        ("Sever nosím v kapse, protože se mi jinak ztrácí.", "I keep north in my pocket, or it goes missing."), [
        gather(("Kolíky po čtvrtích", "Pegs about the Districts"),
            ("Otřes mi vytrhal měřicí kolíky a bez nich město netuší, kde která čtvrť končí. Posbírej je.",
             "The tremor tore my survey pegs out, and without them the city has no idea where one district ends. Gather them."),
            ("Pět kolíků, pět hranic. Radnice ti poděkuje. Sousedé možná míň, zjistí totiž, že si posunuli ploty.",
             "Five stakes, five boundaries. Town hall will thank you. The neighbours might be less pleased when they "
             "find out where their fences belong."),
            object="mooring_post", prompt=("Vytáhnout kolík", "Pull up the peg"), count=5, goal=("Měřicí kolíky", "The survey pegs")),
        scout(("Kámen, který popošel", "The Stone that Moved"),
            ("Mezní kámen v lese se přes noc posunul o dvě stopy. Jdi se podívat, jestli mu někdo pomohl, nebo to "
             "udělala zem.",
             "The boundary stone in the woods moved two feet overnight. See if someone shifted it or if the ground "
             "itself moved."),
            ("Pohnula se zem! Jestli se hýbe i pod radnicí, budu potřebovat nový plán města.",
             "The ground moved! If it's moving under the town hall as well, I'll need a new town plan."),
            object="mountain_cairn", prompt=("Prohlédnout mezník", "Inspect the boundary stone"),
            found=("Kámen stojí v čerstvé prasklině, žádné stopy lidí kolem nejsou.", "The stone stands in a fresh crack and there are no footprints around it."),
            goal=("Mezní kámen", "The boundary stone")),
    ])

    c.chain(11, person("Cechmistr Václav", "Guildmaster Wenceslas", "npc_merchant"),
        ("Každá čtvrť má svou pečeť a já jsem pečlivě pomíchal všechny.", "Every district has its own seal, and I have carefully mixed them all up."), [
        repair(("Kvádr v cestě k trhu", "A Stone Block on the Market Road"),
            ("Na cestě k trhu zůstal po otřesu kvádr a kupci se přes něj s vozy nedostanou. Julius na něj zkusil "
             "kouzlo s velkým gestem a malým výsledkem. Oprav to.",
             "A tremor left a stone block on the market road and the traders can't get their carts past. Julius tried "
             "a spell with a grand gesture and little effect. See if you can fix it."),
            by=person("Cechovní kouzelník Julius", "Julius the Guild Caster", "npc_monk"), obstacle="rock_big", prompt=("Opravit Juliovo kouzlo", "Fix Julius's spell")),
    ])
