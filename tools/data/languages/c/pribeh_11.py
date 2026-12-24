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
            ("Na vývěsce před radnicí visí spousta papírů, všechny s nadpisem „Žádost o kámen“. Ludmila říká, ať se podíváš, jestli aspoň jedna má i tělo.",
             "The board outside the town hall is covered in papers all headed \"Request for a Stone\". Ludmila says to check whether at least one has a body too."),
            ("Ani jedna! Jen nadpisy a v rohu vždycky stejná dvojitá vrata. Takže to není náhoda, to je adresa.",
             "Not one! Just headings and always the same double gate in the corner. So it is no accident, it is an address."),
            object="notice_board", prompt=("Prohlédnout vývěsku", "Read the board"),
            found=("Žádosti mají nadpis a podpis, ale prostředek je prázdný. V rohu je vždy nakreslená dvojitá vrata.",
                   "Each request has a heading and a signature, but the middle is blank. A double gate is drawn in every corner."),
            goal=("Radniční vývěska", "The town hall board")),
        repair(("Vůz před dvojitými vraty", "The Cart at the Double Gate"),
            ("Našel jsem ta vrata, jenže před nimi stojí vůz bez koní a nikdo ho nechce pohnout. Zkusil jsem kouzlo a vůz se jen otřásl. Oprav ho.",
             "I found that gate, but a horseless cart stands in front of it and nobody will shift it. I tried a spell and the cart merely shuddered. Fix it."),
            by=TONIK, obstacle="cart", prompt=("Opravit Toníkovo kouzlo", "Fix Tony's spell")),
        cache(("Truhla za vraty", "The Chest behind the Gate"),
            ("Za vraty je truhla a kolem ní sedí lapkové. Zámek se ptá, kolik žádostí mělo nadpis a žádné tělo. Vyžeň je a spočítej to.",
             "Behind the gate is a chest with bandits sitting round it. The lock asks how many requests had a heading and no body. Chase them off and count them."),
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
            goal=("Truhla za vraty", "The chest behind the gate")),
    ], guild=True)

    c.chain(11, ZORA, ("Co není napsané, to se nestalo. Proto píšu i o tom, co se nestalo.", "What is not written did not happen. So I write down what did not happen too."), [
        delivery(("Listina pro starostku", "A Deed for the Mayor"),
            ("Po každém otřesu se někomu rozbije dům a já to sepisuju. Dones ten sepis starostce, než ho odnese vítr.",
             "Each tremor breaks somebody's house and I write it all down. Take this list to the mayor before the wind does."),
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
            ("Každému, kdo projde, dám číslo. Jenže mi přestalo vycházet a kouřím z hlavy.",
             "I give a number to everyone who passes. The numbers have stopped working out and my head is smoking."),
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
        defend(("Noční hlídka u brány", "The Night Watch at the Gate"),
            ("Ti lapkové se vracejí s žebříkem. Rozsviť hlídkovou louči a nepusť je na hradby, dokud svítá.",
             "Those bandits are back, with a ladder. Light the watch torch and keep them off the walls until daybreak."),
            ("Svítá a brána je zavřená. Žebřík si nechám, ten si vzali ode mě.",
             "Day is breaking and the gate is shut. I shall keep the ladder, they took it from me."),
            object="torch", prompt=("Rozsvítit louči a bránit hradby", "Light the torch and guard the walls"),
            waves=[("bandit", 3), ("bandit", 4)], goal=("Hradby u brány", "The walls by the gate")),
    ])

    c.chain(11, person("Mostař Bedřich", "Frederick the Bridge Keeper", "npc_villager"),
        ("Na každý most mám jedno přísloví a na každé přísloví jeden most.", "I have a proverb for every bridge and a bridge for every proverb."), [
        repair(("Kláda na mostě", "A Log on the Bridge"),
            ("Na most mezi čtvrtěmi spadla kláda a lidé se musí brodit. Kovář na ni vyzkoušel kouzlo, které spadlo do vody dřív než kláda. Oprav ho.",
             "A log has landed on the bridge between two districts and folk must wade. The smith tried a spell on it which fell in the water before the log did. Mend it."),
            by=person("Kovář Metoděj", "Matthew the Smith", "npc_smith"), obstacle="log", prompt=("Opravit Metodějovo kouzlo", "Fix Matthew's spell")),
        hunt(("Vlci pod pilíři", "Wolves under the Piers"),
            ("Pod mostem se usadili vlci a čekají, až se někdo bude brodit. Vyžeň je, ať lidi nemusí plavat s cizí společností.",
             "Wolves have settled under the bridge, waiting for somebody to wade. Drive them out, so folk need not swim in that company."),
            ("Pod mostem je klid. Dobrý most i dobrý pes hlídají potichu. To přísloví jsem si vymyslel právě teď.",
             "All quiet under the bridge. A good bridge and a good dog keep watch quietly. I made that proverb up just now."),
            enemy="wolf", count=3, champion=("Brodník", "The Wader"), strength=3.0, goal=("Vlci pod mostem", "Wolves under the bridge")),
    ])

    c.chain(11, person("Zeměměřička Tamara", "Tamara the Surveyor", "npc_ada"),
        ("Sever nosím v kapse, protože se mi jinak ztrácí.", "I keep north in my pocket, or it goes missing."), [
        gather(("Kolíky po čtvrtích", "Pegs about the Districts"),
            ("Otřes mi vytrhal měřicí kolíky a bez nich město netuší, kde která čtvrť končí. Posbírej je.",
             "The tremor tore my survey pegs out, and without them the city has no idea where one district ends. Gather them."),
            ("Pět kolíků, pět hranic. Radnice ti poděkuje, sousedé méně, protože se jim vrací plot.",
             "Five pegs, five boundaries. The town hall thanks you, the neighbours less so, as their fences are coming back."),
            object="mooring_post", prompt=("Vytáhnout kolík", "Pull up the peg"), count=5, goal=("Měřicí kolíky", "The survey pegs")),
        scout(("Kámen, který popošel", "The Stone that Moved"),
            ("Mezní kámen u rynku se přes noc posunul o dvě stopy. Jdi se podívat, jestli mu někdo pomohl, nebo to udělala zem.",
             "A boundary stone by the market has shifted two feet overnight. Go and see whether someone helped it or the ground did it."),
            ("Zem! Takže se hýbe i pod radnicí. To není dobré pro žádný plán, ani pro ten můj.",
             "The ground! So it moves under the town hall too. That is bad for any plan, mine included."),
            object="mountain_cairn", prompt=("Prohlédnout mezník", "Inspect the boundary stone"),
            found=("Kámen stojí v čerstvé prasklině, žádné stopy lidí kolem nejsou.", "The stone stands in a fresh crack and there are no footprints around it."),
            goal=("Mezní kámen", "The boundary stone")),
    ])

    c.chain(11, person("Cechmistr Václav", "Guildmaster Wenceslas", "npc_merchant"),
        ("Každá čtvrť má svou pečeť a já jsem pečlivě pomíchal všechny.", "Every district has its own seal, and I have carefully mixed them all up."), [
        repair(("Kvádr na náměstí", "A Block in the Square"),
            ("Na náměstí spadl kvádr z věže a tržiště nemůže otevřít. Cechovní kouzelník na něj kouzlil s velkým gestem a malým výsledkem. Oprav to.",
             "A block fell off the tower into the square and the market cannot open. The guild's caster waved at it grandly and achieved little. Mend it."),
            by=person("Cechovní kouzelník Julius", "Julius the Guild Caster", "npc_monk"), obstacle="rock_big", prompt=("Opravit Juliovo kouzlo", "Fix Julius's spell")),
    ])
