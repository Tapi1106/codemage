"""Bratrstvo Hlubiny, oblast 9: v Jádru Čtrnáctka zapomene jméno a stopa kamenů vede za Bránu (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
TEREZA = person("Ladička Tereza", "Tess the Debugger", "npc_teacher")


def fill(c):
    c.main("r9_main", ("Srdce pod chrámem", "The Heart below the Temple"),
        ("Šachta číslo 9 ústí v Jádru, pod prastarým chrámem, kde přestávají platit pravidla. Tady bije srdce Srdcostroje a tady "
         "Čtrnáctka začíná zapomínat. Strážce Jádra tě naučí kouzla, která říkají, když se něco nepovede. Pomoz lidem v Jádru a postav se Undefined Behavior.",
         "Shaft number 9 opens into the Core, beneath an ancient temple where the rules stop holding. Here the heart of the Heart-engine beats, and here "
         "Fourteen starts to forget. The Keeper of the Core will teach you spells that speak up when something goes wrong. Help the folk of the Core, then face Undefined Behavior."))
    c.main("r9_boss", ("Tvor bez pravidel", "The Creature without Rules"),
        ("V srdci stroje čeká Undefined Behavior a jeho kouzla stojí na tom, co nikdo nezaručil. Rozbij je klávesou F. Nech některou proměnnou bez hodnoty, "
         "přiměj útok, aby ohlásil chybu, nebo sáhni za konec pole. Čeho se nedá předvídat, to se rozsype.",
         "Undefined Behavior waits in the heart of the machine, and his spells stand on things nobody guaranteed. Break them with F. Leave a variable without a value, "
         "make the attack report an error, or reach past the end of an array. What cannot be predicted crumbles."))

    c.chain(9, TONIK, ("Čtrnáctka mi dneska říkala „vojíne“. Jmenuju se Toník.", "Fourteen called me \"private\" today. My name is Tony."), [
        repair(("Kláda v chrámové chodbě", "A Log in the Temple Passage"),
            ("Chodbu ke kameni 9 zatarasil trám a Čtrnáctka si na své posouvací kouzlo nevzpomíná. Zbylo z něj jen to, že když chceme víc, než je, "
             "má se to říct nahlas. Oprav ho.",
             "A beam bars the passage to stone 9, and Fourteen cannot remember its own shoving spell. All that is left of it is that if we ask for more than there is, "
             "it must say so aloud. Mend it."),
            by=person("Čtrnáctka", "Fourteen", "npc_knight"), obstacle="log", prompt=("Opravit kouzlo Čtrnáctky", "Fix Fourteen's spell"),
            own=task(("Na skladě je sklad kamenů a ty si chceš půjčit chci. Vrať 0, když to jde, 1, když jich tolik není, a 2, když chceš nula nebo méně.",
                      "There are sklad stones in store and you want to borrow chci. Return 0 if it can be done, 1 if there are not that many, and 2 if you ask for nought or fewer."),
                entry="pujc",
                starter="int pujc(int sklad, int chci) {\n    if (chci <= 0) return 2;\n    if (chci >= sklad) return 1;\n    return 0;\n}\n",
                solution="int pujc(int sklad, int chci) {\n    if (chci <= 0) return 2;\n    if (chci > sklad) return 1;\n    return 0;\n}\n",
                tests=[{"args": [5, 3], "expect": 0, "visible": True}, {"args": [5, 6], "expect": 1, "visible": True},
                       {"args": [5, 5], "expect": 0, "visible": False}, {"args": [5, 0], "expect": 2, "visible": False}])),
        cache(("Rejstřík v Jádru", "The Core's Register"),
            ("Na konci chodby stojí skříň rejstříku a hlídají ji brouci z prasklin. Zámek chce, abychom v řadě půjček našli kámen číslo 9. "
             "Zažeň je, najdi ho a skříň se otevře.",
             "At the end of the passage stands the register cabinet, guarded by bugs from the cracks. The lock wants us to find stone number 9 in the row of loans. "
             "Drive them off, find it and the cabinet opens."),
            ("Je tam! Devítka, zapsaná před deseti lety. A za ní adresa: za Branou Překladače. To je ta cesta, kudy se kameny nosí pryč.",
             "There it is! Number nine, entered ten years ago. And after it an address: beyond the Compiler Gate. That is the road the stones leave by."),
            enemy="bug", guards=3, prompt=("Najít kámen v rejstříku", "Find the stone in the register"),
            own=task(("V poli jsou čísla půjčených kamenů. Vrať pořadí (od nuly) prvního kamene s číslem hledany mezi prvními n, nebo -1, když tam není.",
                      "The array holds the numbers of borrowed stones. Return the position (counting from nought) of the first stone numbered hledany among the first n, or -1 if it is not there."),
                entry="najdi",
                starter="int najdi(const int kameny[], int n, int hledany) {\n    for (int i = 0; i <= n; i++) {\n        if (kameny[i] == hledany) return i;\n    }\n    return -1;\n}\n",
                solution="int najdi(const int kameny[], int n, int hledany) {\n    for (int i = 0; i < n; i++) {\n        if (kameny[i] == hledany) return i;\n    }\n    return -1;\n}\n",
                tests=[{"args": [[4, 9, 2], 3, 9], "expect": 1, "visible": True}, {"args": [[9], 1, 9], "expect": 0, "visible": True},
                       {"args": [[1, 2, 3], 3, 7], "expect": -1, "visible": False}, {"args": [[5], 0, 5], "expect": -1, "visible": False}]),
            found=("V rejstříku je u kamene 9 napsáno: „Půjčen. Uložen za Branou.“ Podpis: Dlužníci.",
                   "By stone 9 the register reads: \"Borrowed. Stored beyond the Gate.\" Signed: The Debtors."),
            goal=("Rejstříková skříň", "The register cabinet")),
        delivery(("Adresa pro Ludmilu", "The Address for Ludmila"),
            ("Tohle musí slyšet Ludmila. Čtrnáctka by vzkaz mohla zapomenout v půli cesty, tak ho dones ty.",
             "Ludmila has to hear this. Fourteen might forget the message halfway, so you take it."),
            to=LUDMILA, prompt=("Předat adresu", "Deliver the address"),
            found=("Ludmila mlčí a ťuká kladívkem o kovadlinu. „Za Branou. To znám,“ řekne konečně. „Tam šla kdysi má kamarádka a nevrátila se.“",
                   "Ludmila says nothing and taps her hammer on the anvil. \"Beyond the Gate. I know it,\" she says at last. \"A friend of mine went there once and never came back.\"")),
    ], guild=True)

    c.chain(9, person("Poutnice Anděla", "Angela the Pilgrim", "npc_monk"),
        ("U každých dveří nechám kamínek, abych věděla, že jsem tam byla.", "I leave a pebble at every door, so I know I have been there."), [
        scout(("Chrámový oltář", "The Temple Altar"),
            ("Kamínek u oltáře mi dneska někdo posunul. Jdi se podívat, jestli tam chybí jen on, nebo i něco většího. Já se tam bojím, zvlášť od té doby, co to tam bzučí.",
             "Somebody moved my pebble by the altar today. Go and see whether only that is gone, or something bigger. I am afraid to, especially since it started humming."),
            ("Jen kamínek se posunul? To bude tím chvěním. Tak mi spadl kámen ze srdce. Jen takový malý.",
             "Only the pebble has moved? That will be the shaking. Then a stone has lifted off my heart. Only a small one."),
            object="sarcophagus", prompt=("Prohlédnout oltář", "Inspect the altar"),
            found=("Kamínek leží o píď vedle a celé víko oltáře jemně bzučí. Nic nechybí.",
                   "The pebble lies a span aside and the whole altar lid hums softly. Nothing is missing."),
            goal=("Oltář v chrámu", "The temple altar")),
        gather(("Kamínky po chodbách", "Pebbles in the Corridors"),
            ("Otřes mi rozházel kamínky po chodbách a bez nich se ve chrámu ztratím. Posbírej je, ať vím, kde jsem už byla.",
             "A tremor scattered my pebbles along the corridors, and without them I get lost in the temple. Gather them so I know where I have been."),
            ("Všech pět. Jeden byl mnohem větší, to nebyl můj. Vypadá jako kus stroje.",
             "All five. One was far bigger and was not mine. It looks like a bit of the machine."),
            object="rock", prompt=("Sebrat kamínek", "Pick up the pebble"), count=5, goal=("Chrámové chodby", "The temple corridors")),
    ])

    c.chain(9, TEREZA, ("Chyby vysvětluju dřevěné kachně. Ta mi aspoň neodpovídá.", "I explain my bugs to a wooden duck. At least it does not answer back."), [
        repair(("Vůz s nářadím", "The Tool Cart"),
            ("Vozík s nářadím stojí napříč chodbou a moje kouzlo na něj dělá, jako by nikdy neslyšel o chybě. Podívej se, proč.",
             "My tool cart is wedged across the corridor and my spell behaves as if it had never heard of an error. Have a look why."),
            by=TEREZA, obstacle="cart", prompt=("Opravit Terezino kouzlo", "Fix Tess's spell")),
        riddle(("Půjčovna bez zásob", "The Empty Lending Shop"),
            ("Kachna mlčí a já nevím, co vypíše moje půjčovna, když je sklad prázdný. Pomoz mi.",
             "The duck keeps silent and I do not know what my lending shop prints when the store is empty. Help me."),
            by=TEREZA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int pujc(int sklad, int *v) {
    if (sklad == 0) return 1;
    *v = sklad; return 0;
}
int main(void) {
    int v = 7, kod = pujc(0, &v);
    printf("%d %d", kod, v);
}
""",
            answers=["1 7", "1 0", "0 0", "0 7"],
            hint=("Sleduj, jestli se při chybě vůbec dojde na řádek, který proměnnou přepíše.", "Watch whether the line that overwrites the variable is ever reached on an error."),
            why=("Funkce vrátí chybový kód a skončí dřív, než se do v zapíše. Proto v zůstane sedm.",
                 "The function returns an error code and ends before writing into v. So v stays seven."),
            thanks=("Chybový kód a sedmička zůstala. Kachna říká, že to celou dobu věděla.", "An error code, and the seven stays. The duck says it knew all along.")),
    ])

    c.chain(9, person("Kronikář Silvestr", "Sylvester the Chronicler", "npc_elder"),
        ("Před každou větu píšu datum. I před tuhle.", "I write the date before every sentence. Even this one."), [
        gather(("Vytržené listy kroniky", "Torn Chronicle Pages"),
            ("Kronika mi vypadla z ruky při zemětřesení a listy se rozlétly po chrámu. Posbírej je a pozor, ať si nevezmeš cizí století.",
             "The chronicle fell from my hands in the quake and its pages flew about the temple. Gather them, and take care not to pick up somebody else's century."),
            ("Všechny listy. Ten nejstarší říká, že stroj kdysi zastavil. Potom pršelo sedm let kameny. Tak to se opakovat nesmí.",
             "All the pages. The oldest says the machine once stopped. After that stones rained for seven years. That must not happen again."),
            object="bush", prompt=("Sebrat list kroniky", "Pick up a chronicle page"), notes=[
                ("Zápis: „Dnes stroj ztichl. Všichni si myslí, že to je dobře.“", "Entry: \"Today the machine fell silent. Everyone thinks this is good.\""),
                ("Zápis: „Druhý den ticha. Začalo to pršet kameny.“", "Entry: \"Second day of silence. It has begun to rain stones.\""),
                ("Zápis: „Zlaté pravidlo strážce: co si půjčíš, to vrať.“", "Entry: \"The keeper's golden rule: what you borrow, you give back.\"")],
            goal=("Listy v chrámu", "Pages in the temple")),
        delivery(("Zápis pro strážce", "A Record for the Keeper"),
            ("Našel jsem v kronice místo, kde stroj kdysi ztratil strážce. Dones ten opis strážnému u brány, ať ví, co hlídá.",
             "I have found the place in the chronicle where the machine once lost its keeper. Take this copy to the guard at the gate, so he knows what he is guarding."),
            to=person("Brankář Vojtěch", "Adalbert the Gatekeeper", "npc_guard"), prompt=("Předat opis", "Hand over the copy"),
            found=("Vojtěch: Strážce odešel a stroj si za něj vzal kus sebe. Tak já neodcházím. Ani na oběd.",
                   "Adalbert: The keeper left and the machine took a piece of itself in his place. So I am not leaving. Not even for lunch.")),
    ])

    c.chain(9, person("Strážná Milada", "Milly the Sentry", "npc_guard"),
        ("Zívám přesně na celou. Kdo mě zná, podle toho řídí hodiny.", "I yawn on the hour exactly. Those who know me set their clocks by it."), [
        defend(("Schody k hloubce", "The Stairs to the Depths"),
            ("Ze schodů do nejhlubší šachty lezou brouci. Když projdou, budou v chrámu dřív než ranní modlitba. Zapal signální oheň a drž je dole.",
             "Bugs are crawling up the stairs from the deepest shaft. If they get through, they will be in the temple before morning prayers. Light the signal fire and keep them down."),
            ("Schody jsou zase naše. Zívla jsem přesně v sedm, takže to trvalo, jak mělo.",
             "The stairs are ours again. I yawned at seven sharp, so it took exactly as long as it should."),
            object="torch", prompt=("Zapálit oheň a bránit schody", "Light the fire and guard the stairs"),
            waves=[("bug", 3), ("bug", 4), ("bug", 3)], goal=("Schodiště", "The stairway")),
        cache(("Bedna se svíčkami", "The Candle Chest"),
            ("Svíčky na noční hlídku mám v bedně pod schody, jenže u ní sedí kostlivci a drží si je za své. Zažeň je a otevři ji, než dohoří ta poslední.",
             "My candles for the night watch are in a chest under the stairs, but skeletons sit by it and hold it as their own. Chase them off and open it before the last one burns out."),
            ("Svíčky jsou celé. Zapálila jsem tu poslední a zívla jsem, zase přesně.",
             "The candles are whole. I lit the last one and yawned, right on time again."),
            enemy="skeleton", guards=2, goal=("Bedna se svíčkami", "The candle chest")),
    ])

    c.chain(9, person("Hlubinný horník Kuneš", "Kane the Deep Miner", "npc_smith"),
        ("Cestu zpátky si značím sazemi. Saze nelžou, jen se rozmazávají.", "I mark my way back with soot. Soot never lies, it only smears."), [
        hunt(("Královna chyb", "The Queen of Bugs"),
            ("V nejhlubší štole se roji brouci a jejich královna je větší než moje lucerna. Vlezli mi do stroje a ten od té doby cvaká. Vyčisti štolu.",
             "Bugs swarm in the deepest adit, and their queen is bigger than my lantern. They got into the machine and it has been clicking ever since. Clear the adit."),
            ("Štola je čistá a stroj cvaká už jen jednou za minutu. To bude těmi chybějícími kameny, ne brouky.",
             "The adit is clean and the machine clicks only once a minute now. That will be the missing stones, not the bugs."),
            enemy="bug", count=5, champion=("Královna chyb", "The Bug Queen"), strength=3.0, goal=("Hluboká štola", "The deep adit")),
        repair(("Balvan s černou šipkou", "A Boulder with a Black Arrow"),
            ("Saze mi ukazují cestu, ale před mou sazovou šipkou teď sedí balvan. Učedník na něj poslal kouzlo, které to vzdalo dřív, než pořádně začalo. Oprav ho.",
             "My soot points the way, but a boulder now sits in front of my sooty arrow. My apprentice sent a spell at it that gave up before it had properly begun. Fix it."),
            by=person("Učedník Luboš", "Lou the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Lubošovo kouzlo", "Fix Lou's spell")),
    ])
