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
        ("V srdci stroje čeká Undefined Behavior. Klávesou F uprav jeho kouzla. Záporný vstup odmítne první ránu a "
         "kontrola mezí zastaví druhou dřív, než přečte pole. Funkce utok ohlásí chybu, když dostane číslo mimo "
         "rozsah 0 až 10.",
         "Undefined Behavior waits in the heart of the machine. Press F to edit its spells. A negative input rejects "
         "the first blow, and a bounds check stops the second before it reads the array. The utok function reports an "
         "error for any input outside 0 to 10."))

    c.chain(9, TONIK, ("Čtrnáctka mi dneska říkala „vojíne“. Jmenuju se Toník.", "Fourteen called me \"private\" today. My name is Tony."), [
        repair(("Trám u chrámu", "A Beam by the Temple"),
            ("Trám zatarasil přístup ke kameni 9 a Čtrnáctka si na své posouvací kouzlo nevzpomíná. Ví jen, že má "
             "ohlásit chybu, když se někdo pokouší půjčit víc, než máme. Oprav jí ho.",
             "A beam's blocking the way to stone 9 and Fourteen can't remember her spell. All she knows is that it's "
             "meant to report an error if someone tries to borrow more than we've got. Can you fix it for her?"),
            by=person("Čtrnáctka", "Fourteen", "npc_knight"), obstacle="log", prompt=("Opravit kouzlo Čtrnáctky", "Fix Fourteen's spell"),
            own=task(("Na skladě je sklad kamenů a ty si chceš půjčit chci. Vrať 0, když to jde, 1, když jich tolik není, a 2, když chceš nula nebo méně.",
                      "There are sklad stones in store and you want to borrow chci. Return 0 if it can be done, 1 if there are not that many, and 2 if you ask for nought or fewer."),
                entry="pujc",
                starter="int pujc(int sklad, int chci) {\n    if (chci <= 0) return 2;\n    if (chci >= sklad) return 1;\n    return 0;\n}\n",
                solution="int pujc(int sklad, int chci) {\n    if (chci <= 0) return 2;\n    if (chci > sklad) return 1;\n    return 0;\n}\n",
                tests=[{"args": [5, 3], "expect": 0, "visible": True}, {"args": [5, 6], "expect": 1, "visible": True},
                       {"args": [5, 5], "expect": 0, "visible": False}, {"args": [5, 0], "expect": 2, "visible": False}])),
        cache(("Rejstřík v Jádru", "The Core's Register"),
            ("Na nádvoří stojí skříň s rejstříkem a hlídají ji brouci z prasklin. Zámek chce, abychom v řadě půjček "
             "našli kámen číslo 9. Zažeň je, najdi ho a skříň se otevře.",
             "There's a cabinet with the index in the courtyard, guarded by beetles from the cracks. The lock wants "
             "us to find stone 9 among the loans. Drive off the beetles, find the stone and the cabinet will open."),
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
        scout(("Posunutý obětní kámen", "The Shifted Offering Stone"),
            ("Kamínek u obětního kamene v lese mi dneska někdo posunul. Jdi se podívat, jestli tam chybí i něco "
             "většího. Od té doby, co to bzučí, se tam bojím.",
             "Someone moved the pebble by the offering stone in the woods. Go and see if anything larger is missing "
             "as well. I've been afraid to go since it started buzzing."),
            ("Jen kamínek se posunul? To bude tím chvěním. Tak mi spadl kámen ze srdce. Jen takový malý.",
             "Only the pebble has moved? That will be the shaking. Then a stone has lifted off my heart. Only a small one."),
            object="sarcophagus", prompt=("Prohlédnout obětní kámen", "Inspect the offering stone"),
            found=("Kamínek leží o píď vedle. Deska jemně bzučí, ale na ní všechno zůstalo.",
                   "The pebble is a handspan away. The slab hums gently, but everything on it is still there."),
            goal=("Obětní místo v lese", "Offering spot in the woods")),
        gather(("Kamínky od vody", "Pebbles by the Water"),
            ("Otřes mi rozsypal po zemi kamínky, kterými si značím cestu. Posbírej je, ať se při další obchůzce "
             "neztratím.",
             "The tremor scattered the pebbles I use to mark my route. Gather them so I won't get lost on my next "
             "round."),
            ("Všech pět. Počkej, ten největší není můj. Vypadá jako kus stroje.",
             "All five. Hang on, the biggest one isn't mine. It looks like a machine part."),
            object="rock", prompt=("Sebrat kamínek", "Pick up the pebble"), count=5, goal=("Rozsypané kamínky",
                                                                                            "Scattered pebbles")),
    ])

    c.chain(9, TEREZA, ("Chyby vysvětluju dřevěné kachně. Ta mi aspoň neodpovídá.", "I explain my bugs to a wooden duck. At least it does not answer back."), [
        repair(("Terezina pojízdná dílna", "Tereza's Workshop on Wheels"),
            ("Vozík s nářadím stojí napříč nádvořím. Zkusila jsem ho odtáhnout kouzlem, ale takhle se nikam "
             "nedostanu. Podívej se, proč.",
             "My tool cart is blocking the courtyard. I tried to pull it away with a spell, and this is as far as I "
             "got. See if you can work out why."),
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
            ("Kronika mi při zemětřesení vypadla z ruky a vítr odnesl listy ze zápisu. Posbírej je, prosím, ať "
             "nepotratím celé století.",
             "I dropped the chronicle in the quake and the wind carried off some of its pages. Gather them, please. I "
             "don't want to lose a whole century."),
            ("Všechny listy. Ten nejstarší říká, že stroj kdysi zastavil. Potom pršelo sedm let kameny. Tak to se opakovat nesmí.",
             "All the pages. The oldest says the machine once stopped. After that stones rained for seven years. That must not happen again."),
            object="find_papers", prompt=("Sebrat list kroniky", "Pick up a chronicle page"), notes=[
                ("Zápis: „Dnes stroj ztichl. Všichni si myslí, že to je dobře.“", "Entry: \"Today the machine fell silent. Everyone thinks this is good.\""),
                ("Zápis: „Druhý den ticha. Začalo to pršet kameny.“", "Entry: \"Second day of silence. It has begun to rain stones.\""),
                ("Zápis: „Zlaté pravidlo strážce: co si půjčíš, to vrať.“", "Entry: \"The keeper's golden rule: what you borrow, you give back.\"")],
            goal=("Rozlétlé listy kroniky", "The windblown chronicle pages")),
        delivery(("Zápis pro strážce", "A Record for the Keeper"),
            ("Našel jsem v kronice místo, kde stroj kdysi ztratil strážce. Dones ten opis strážnému u brány, ať ví, co hlídá.",
             "I have found the place in the chronicle where the machine once lost its keeper. Take this copy to the guard at the gate, so he knows what he is guarding."),
            to=person("Brankář Vojtěch", "Adalbert the Gatekeeper", "npc_guard"), prompt=("Předat opis", "Hand over the copy"),
            found=("Vojtěch: Strážce odešel a stroj si za něj vzal kus sebe. Tak já neodcházím. Ani na oběd.",
                   "Adalbert: The keeper left and the machine took a piece of itself in his place. So I am not leaving. Not even for lunch.")),
    ])

    c.chain(9, person("Strážná Milada", "Milly the Sentry", "npc_guard"),
        ("Zívám přesně na celou. Kdo mě zná, podle toho řídí hodiny.", "I yawn on the hour exactly. Those who know me set their clocks by it."), [
        defend(("Pochodeň u chrámu", "The Temple Watch Torch"),
            ("Brouci lezou z nejhlubší šachty a míří přes nádvoří k chrámu. Zapal signální pochodeň a drž je u ní, ať "
             "se nedostanou mezi lidi.",
             "Beetles are crawling out of the deepest shaft and crossing the courtyard towards the temple. Light the "
             "watch torch and hold them there to keep them away from people."),
            ("Přes nádvoří se nedostali. Ještě jsem stihla zívnout přesně v sedm. Jako vždycky na konci hlídky.",
             "They didn't cross the courtyard. I still managed to yawn at seven sharp, as I always do at the end of "
             "my watch."),
            object="torch", prompt=("Zapálit pochodeň a bránit přístup",
                                    "Light the torch and guard the approach"),
            waves=[("bug", 3), ("bug", 4), ("bug", 3)], goal=("Signální pochodeň na nádvoří",
                                                              "Watch torch in the courtyard")),
        cache(("Bedna se svíčkami", "The Candle Chest"),
            ("Svíčky na noční hlídku mám v bedně na nádvoří. Jenže u ní sedí kostlivci a nechtějí mě k ní pustit. "
             "Zažeň je a otevři bednu, než mi dohoří ta poslední.",
             "My candles for the night watch are in a chest in the courtyard. Skeletons are sitting by it and won't "
             "let me near. Chase them off and open the chest before my last candle burns out."),
            ("Svíčky jsou celé. Zapálila jsem tu poslední a zívla jsem, zase přesně.",
             "The candles are whole. I lit the last one and yawned, right on time again."),
            enemy="skeleton", guards=2, goal=("Bedna se svíčkami", "The candle chest")),
    ])

    c.chain(9, person("Hlubinný horník Kuneš", "Kane the Deep Miner", "npc_smith"),
        ("Cestu zpátky si značím sazemi. Saze nelžou, jen se rozmazávají.", "I mark my way back with soot. Soot never lies, it only smears."), [
        hunt(("Královna chyb", "The Queen of Bugs"),
            ("V lese se rojí brouci a jejich královna je větší než moje lucerna. Vlezli mi do stroje a od té doby "
             "cvaká. Zažeň je, než se mi do něj nastěhují nadobro.",
             "Beetles are swarming in the woods and their queen is bigger than my lantern. They got into my machine "
             "and it's been clicking ever since. Drive them out before they settle in for good."),
            ("Brouci jsou pryč a cvakání skoro utichlo. Při dalším otřesu ho radši zakryju.",
             "The beetles are gone and the clicking has nearly stopped. I'll cover the machine before the next "
             "tremor."),
            enemy="bug", count=5, champion=("Královna chyb", "The Bug Queen"), strength=3.0, goal=("Brouci mezi stromy",
                                                                                                    "Beetles in the woods")),
        repair(("Balvan s černou šipkou", "A Boulder with a Black Arrow"),
            ("Saze mi ukazují cestu, ale před mou sazovou šipkou teď sedí balvan. Učedník na něj poslal kouzlo, které to vzdalo dřív, než pořádně začalo. Oprav ho.",
             "My soot points the way, but a boulder now sits in front of my sooty arrow. My apprentice sent a spell at it that gave up before it had properly begun. Fix it."),
            by=person("Učedník Luboš", "Lou the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Lubošovo kouzlo", "Fix Lou's spell")),
    ])
