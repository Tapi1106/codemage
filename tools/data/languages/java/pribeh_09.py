"""Kávová kompanie, oblast 9: setkání sester v Jádru a ztroskotaná Kometa."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
PEPIK = person("Plavčík Pepík", "Joey the Deckhand", "npc_villager")


def fill(j):
    j.main("r9_main", ("Hrnek, po kterém není včera", "The Mug that Takes Yesterday"),
        ("Zapomněnky z Věže je dost na každý den, který chce někdo vymazat. Rozálie odešla do Jádra, kde přestávají platit pravidla a nikdo neví, co se stane. "
         "Strážce Jádra tě naučí výjimky a přezkouší všechno, co umíš, než se sestry setkají.",
         "Forgetwort from the Tower is enough for any day someone wants erased. Rosalie has gone to the Core, where the rules stop holding and nobody knows what happens. "
         "The Keeper of the Core teaches exceptions and tests all you know before the sisters meet."))
    j.main("r9_boss", ("Chaos v kotlíku", "Chaos in the Kettle"),
        ("Undefined Behavior kouzlí chybami za běhu a výjimkami a teď si pochutnává na Rozáliině kávě. "
         "Stiskni F a kouzla rozbij: nech metodu vyhodit výjimku, kterou chytí catch, nebo sáhni za konec pole. Rozbité kouzlo se rozpadne.",
         "Undefined Behavior casts with runtime errors and exceptions, and now it is savouring Rosalie's coffee. "
         "Press F and break the spells: make a method throw an exception that the catch takes, or reach past the end of an array. A broken spell falls apart."))

    j.chain(9, JOHANA, ("Kometa. Tak se jmenovala ta loď. Neříkala jsem to ani Kiliánovi.", "Kometa. That was the ship's name. I had not told even Kilian."), [
        delivery(("Vzkaz pro sestru", "A Message for My Sister"),
            ("Kilián mi řekl o zapomněnce. Nechtělo se mi věřit, že ji kupuje sestra, dokud mi nedošlo, co chce zapomenout. Dones jí tenhle vzkaz.",
             "Kilian told me about forgetwort. I could not imagine my sister buying it until I remembered what she wants to forget. Take Rosalie this message."),
            to=person("Madam Levná", "Madame Bargain", "npc_merchant"), prompt=("Předat vzkaz", "Hand over the message"),
            found=("Rozálie: Kometa šla ke dnu, protože jsem držela kormidlo já. Kdo si nevzpomene na včerejšek, nemá se za co stydět. Jdi pryč.",
                   "Rosalie: Kometa sank because I held the helm. Whoever forgets yesterday has nothing to be ashamed of. Go."),
            goal=("Madam Levná", "Madame Bargain")),
        riddle(("Kormidlo v kódu", "The Helm in Code"),
            ("Strážce Jádra říká, že chyby se dají chytit a pojmenovat. Tohle by měly slyšet obě sestry. Nejdřív si ale poslechni jeho příklad.",
             "The Keeper says mistakes can be caught and named. Both sisters ought to hear that. But first hear his example."),
            by=person("Strážce Jádra", "Keeper of the Core", "npc_elder"),
            question=("Loď narazí. Co program vypíše?", "The ship strikes. What does the program print?"),
            code="""
void main() {
    try {
        throw new IllegalStateException("skala");
    } catch (IllegalStateException e) {
        IO.println("chyceno " + e.getMessage());
    } finally {
        IO.println("konec");
    }
}
""",
            answers=["chyceno skala\nkonec", "chyceno skala", "konec\nchyceno skala", "skala\nkonec"],
            hint=("Blok finally běží vždy, a to až po catch.", "The finally block always runs, and after the catch."),
            why=("Přesně. Chyba se zachytí, vypíše se a finally dořeší zbytek.", "Exactly. The error is caught, printed, and finally finishes the job."),
            thanks=("Chyba se dá chytit. To Rozálie dlouho neslyšela.", "A mistake can be caught. A sentence Rosalie has not heard in ages.")),
        defend(("Pytle z chrámu", "Sacks from the Temple"),
            ("Sestra odešla bez odpovědi a její pomocníci teď vynášejí pytle zapomněnky. Zavři krystalovou pečeť, ať je nikdo nedostane na trh.",
             "My sister left without a reply and her helpers are now carrying out sacks of forgetwort. Seal the crystal so nobody gets them to market."),
            ("Pytle zůstaly v chrámu. Jenže Rozálie mezitím otevřela stanici v přístavu. Jdeme za ní.",
             "The sacks stayed in the temple. But Rosalie has meanwhile opened a station at the port. We follow."),
            object="event_crystal_socket", prompt=("Zavřít krystalovou pečeť", "Seal the crystal"),
            waves=[("skeleton", 3), ("golem", 1), ("skeleton", 4)], goal=("Krystalová pečeť", "The crystal seal")),
    ], guild=True)

    j.chain(9, person("Poutnice Klára Holínková", "Clara Boot the Pilgrim", "npc_ada"),
        ("Boty si zouvám před každým chrámem. Takže u čtvrtého chodím bosky.", "I take my boots off at every temple. By the fourth I walk barefoot."), [
        scout(("Poutní kámen", "The Pilgrim Stone"),
            ("Na poutním kameni si lidé psali přání a teď tam najednou stojí prázdná místa. Jdi se podívat, co se s nimi stalo.",
             "People wrote wishes on the pilgrim stone and now there are blank spaces. Go see what became of them."),
            ("Jména tam jsou, přání zmizela. Kdo vypil, zapomněl i to, co chtěl. To je smutné.",
             "The names remain, the wishes are gone. Whoever drank forgot even what they wished. That is sad."),
            object="rune_stone_1", prompt=("Prohlédnout kámen", "Inspect the stone"),
            found=("Pod každým jménem je bílá skvrna, jako by přání někdo smyl kávou.", "Under every name is a pale stain, as if coffee washed the wish away.")),
        repair(("Vůz v portálu", "The Cart in the Portal"),
            ("Kupci s obětinami zapadl vůz ve vchodu do chrámu a kněz na něj marně kouzlí. Pomoz mu, ať se poutníci dostanou dovnitř.",
             "A seller of offerings has his cart stuck in the temple doorway and a priest casts at it in vain. Help the priest so the pilgrims can get in."),
            by=person("Kněz Ambrož Malý", "Little Ambrose the Priest", "npc_monk"), obstacle="cart", prompt=("Opravit Ambrožovo kouzlo", "Fix Ambrose's spell")),
    ])

    j.chain(9, person("Ladička Anežka Vrzalová", "Agnes Creak the Debugger", "npc_villager"),
        ("Tikající věci poslouchám přes prst přiložený k uchu.", "I listen to ticking things through a finger held to my ear."), [
        cache(("Bedna s chybou", "The Faulty Box"),
            ("Našla jsem bednu, která hlásí výjimku, kdykoli na ni někdo sáhne. Hlídají ji kostlivci. Prolom zámek, ať víme, co v ní je.",
             "I found a box that throws an exception whenever touched. Skeletons guard it. Break the lock so we learn what is inside."),
            ("Deník Levné ruky a všechny dny v něm vytržené. Někdo si je schovává jinde. To stojí za zapamatování.",
             "The Cheap Hand's diary, with every day torn out. Somebody keeps them elsewhere. Worth remembering."),
            enemy="skeleton", guards=3,
            own=task(("Vrať číslo z textu. Když to číslo není, vrať -1.",
                      "Return the number from the text. If it is not a number, return -1."),
                     entry="precti",
                     starter="int precti(String s) {\n    try {\n        return Integer.parseInt(s);\n    } catch (NumberFormatException e) {\n        return 0;\n    }\n}\n",
                     solution="int precti(String s) {\n    try {\n        return Integer.parseInt(s);\n    } catch (NumberFormatException e) {\n        return -1;\n    }\n}\n",
                     tests=[show(["12"], 12), show(["kava"], -1), hide(["0"], 0)]),
            goal=("Chybující bedna", "The faulty box")),
        gather(("Vytržené listy", "Torn Pages"),
            ("Z deníku lítaly listy po celém nádvoří. Posbírej je. Na nich stojí, co si kdo nechtěl pamatovat.",
             "Pages from the diary flew all over the yard. Gather them. On them is what people did not wish to recall."),
            ("Skoro na všech je totéž datum: den, kdy šla ke dnu nějaká loď. Řekni to Johaně opatrně.",
             "Nearly all bear the same date: the day some ship went down. Tell Joanna gently."),
            object="find_papers", prompt=("Zvednout list", "Pick up a page"), notes=[
                ("Den, na který raději nemyslím.", "A day I would rather not think of."),
                ("Vlny byly vyšší než stěžeň.", "The waves were higher than the mast."),
                ("Držela jsem kormidlo. Johana mi křičela, ať ho pustím.", "I held the helm. Joanna screamed at me to let go.")],
            goal=("Listy z deníku", "Diary pages")),
    ])

    j.chain(9, person("Kronikář Šimon Brko", "Simon Quill the Chronicler", "npc_teacher"),
        ("Kroniku si píšu na ruku. Když dojde místo, přejdu na druhou.", "I write the chronicle on my hand. When space runs out I move to the other."), [
        cache(("Kronika v bedně", "The Chronicle in the Box"),
            ("Kroniku jsem schoval do bedny a brouci v ní začali ukusovat kapitoly. Vyžeň je a otevři ji.",
             "I hid the chronicle in a box and beetles began gnawing chapters. Drive them out and open it."),
            ("Kapitola o dvou sestrách a jedné lodi je celá. Jen konec chybí. Ten ještě nikdo nenapsal.",
             "The chapter on two sisters and one ship is whole. Only the ending is missing. No one has written it yet."),
            enemy="bug", guards=3, goal=("Bedna s kronikou", "The chronicle box")),
        delivery(("Kopie pro hlídku", "A Copy for the Sentinel"),
            ("Opsal jsem kapitolu o Kometě. Odnes ji hlídce Zoře, stála tehdy na břehu. Ať řekne, jestli to tak bylo.",
             "I copied the chapter on Kometa. Take it to Zora the sentinel, she stood on the shore that day. Let her say whether it happened so."),
            to=person("Hlídka Zora", "Zora the Sentinel", "npc_guard"), prompt=("Předat kapitolu", "Hand over the chapter"),
            found=("Zora: Kometa? To byl ten vrak? Po bouři stály na břehu dvě holky, jedna mokrá až po uši.",
                   "Zora: Kometa? That wreck? After the storm two girls stood on the shore, one drenched to her ears.")),
    ])

    j.chain(9, person("Stráž jeskyní Bronislav Klíč", "Bronny Key the Cave Warden", "npc_guard"),
        ("Klíče cinkají, když se bojím. Dneska zvoní jako zvon.", "My keys jingle when I am afraid. Today they toll like a bell."), [
        hunt(("Stíny u chrámu", "Shadows at the Temple"),
            ("Kolem chrámu chodí kostlivci, kteří nikdy neměli včerejšek. Vyžeň je, než se rozlezou po kraji.",
             "Skeletons who never had a yesterday walk about the temple. Drive them off before they spread across the land."),
            ("Je tu ticho. Jeden kostlivec mi na odchodu zamával. Asi si mě zapamatoval.",
             "All quiet now. One skeleton waved goodbye. Perhaps he remembered me."),
            enemy="skeleton", count=4, champion=("Starý Nevzpomeň", "Old Forgetful"), strength=2.5, goal=("Chrámové nádvoří", "The temple yard")),
        repair(("Balvan cestou k prameni", "The Stone on the Spring Path"),
            ("Balvan zavalil cestu k prameni, ze kterého chce Johana brát vodu pro stanici. Pomocník na něj čaruje, ale kámen se ani nehne. Oprav mu kouzlo.",
             "A stone blocks the path to the spring from which Joanna wants water for the station. A helper casts at it and the stone will not budge. Fix his spell."),
            by=person("Pomocník Dalimil", "Dal the Helper", "npc_villager"), obstacle="rock_big", prompt=("Opravit Dalimilovo kouzlo", "Fix Dal's spell")),
    ])

    j.chain(9, person("Svíčkařka Rút Knotová", "Ruth Wickham the Candle Maker", "npc_baker"),
        ("Knoty stříhám na míru. Chrám je vysoký, tak do něj stříhám ty nejdelší.", "I trim wicks to measure. The temple is tall, so it gets the longest ones."), [
        gather(("Svíčky v tmě", "Candles in the Dark"),
            ("Strážce mě prosil, abych osvětlila cestu k chrámu, a cestou se mi vysypala bedna svíček. Seber je, než si někdo potmě vyvrtne kotník.",
             "The Keeper asked me to light the way to the temple and my box of candles spilled on the way. Gather them before someone twists an ankle in the dark."),
            ("Cestu osvětlíme. Vedle sebe se na ni vejdou sotva dva lidé.",
             "The way will be lit. It barely takes two people side by side."),
            object="torch", prompt=("Zvednout svíčku", "Pick up a candle"), count=3, goal=("Rozsypané svíčky", "Spilled candles")),
        scout(("Zvon bez hlasu", "The Voiceless Bell"),
            ("Chrámový zvon zmlkl, když jsme otevřeli dveře. Jdi se podívat, jestli ho něco neucpalo.",
             "The temple bell fell silent when we opened the doors. Go see whether something has muffled it."),
            ("Zvon plný zapomněnky? To někdo udělal schválně. Vyčistím ho sama.",
             "A bell full of forgetwort? Somebody did this on purpose. I shall clean it myself."),
            object="event_bell", prompt=("Prohlédnout zvon", "Inspect the bell"),
            found=("Uvnitř zvonu visí místo srdce svazky sušené zapomněnky.", "Inside the bell, where the clapper was, hang bundles of dried forgetwort.")),
    ])
