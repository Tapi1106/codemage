"""Kávová kompanie, oblast 9: setkání sester v Jádru a ztroskotaná Kometa."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
PEPIK = person("Plavčík Pepík", "Joey the Deckhand", "npc_villager")


def fill(j):
    j.main("r9_main", ("Hrnek, po kterém není včera", "The Mug that Takes Yesterday"),
        ("Zapomněnka z Věže stačí na každý den, který chce někdo smazat. Rozálie odešla do Jádra, kde přestávají platit pravidla a nikdo neví, co se stane. "
         "Strážce Jádra tě naučí výjimky a přezkouší všechno, co umíš, než se sestry setkají.",
         "Forgetwort from the Tower is enough for any day someone wants erased. Rosalie has gone to the Core, where the rules stop holding and nobody knows what happens. "
         "The Keeper of the Core teaches exceptions and tests all you know before the sisters meet."))
    j.main("r9_boss", ("Chaos v kotlíku", "Chaos in the Kettle"),
        ("Undefined Behavior stojí na tom, co jazyk nezaručuje, a na výjimkách, a teď si pochutnává na Rozáliině kávě. Stiskni F a kouzla rozbij: nech metodu vyhodit výjimku, kterou chytí catch, "
         "nebo sáhni za konec pole. Rozbité kouzlo se rozpadne.",
         "Undefined Behavior rests on what the language does not promise and on exceptions, and now it is savouring Rosalie's coffee. Press F and break the spells: make a method throw an exception that the catch takes, "
         "or reach past the end of an array. A broken spell falls apart."))

    j.chain(9, JOHANA, ("Kometa. Tak se jmenovala ta loď. Neříkala jsem to ani Kiliánovi.", "Kometa. That was the ship's name. I had not told even Kilian."), [
        delivery(("Vzkaz do chrámu", "A Message into the Temple"),
            ("Kilián mi řekl o zapomněnce. Neumím si představit, že by ji kupovala sestra, dokud si nevzpomenu, co chce zapomenout. Dones Rozálii tenhle vzkaz.",
             "Kilian told me about forgetwort. I could not imagine my sister buying it until I remembered what she wants to forget. Take Rosalie this message."),
            to=person("Madam Levná", "Madame Bargain", "npc_merchant"), prompt=("Předat vzkaz", "Hand over the message"),
            found=("Rozálie: Kometa šla ke dnu, protože jsem držela kormidlo já. Kdo si nevzpomene na včerejšek, nemá se za co stydět. Jdi pryč.",
                   "Rosalie: Kometa sank because I held the helm. Whoever forgets yesterday has nothing to be ashamed of. Go."),
            goal=("Madam Levná", "Madame Bargain")),
        riddle(("Kormidlo v kódu", "The Helm in Code"),
            ("Strážce Jádra říká, že chyby se dají chytit a pojmenovat. Zkus mu to říct sestrám. Nejdřív ale poslechni jeho příklad.",
             "The Keeper says mistakes can be caught and named. Try to tell the sisters that. But first hear his example."),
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
            thanks=("Chyba se dá chytit. To je věta, kterou Rozálie dlouho neslyšela.", "A mistake can be caught. A sentence Rosalie has not heard in ages.")),
        defend(("Chrám se hroutí", "The Temple Gives Way"),
            ("Sestra odešla bez odpovědi a její pomocníci teď vynášejí pytle zapomněnky. Stoj u brány, ať je nikdo nepronese na trh.",
             "My sister left without reply and her helpers are now carrying out sacks of forgetwort. Stand at the gate so no one gets them to market."),
            ("Pytle zůstaly v chrámu. Jenže Rozálie mezitím otevřela stanici v přístavu. Jdeme za ní.",
             "The sacks stayed in the temple. But Rosalie has meanwhile opened a station at the port. We follow."),
            object="event_crystal_socket", prompt=("Zavřít krystalovou pečeť", "Seal the crystal"),
            waves=[("skeleton", 3), ("golem", 1), ("skeleton", 4)], goal=("Brána chrámu", "The temple gate")),
    ], guild=True)

    j.chain(9, person("Poutnice Klára Holínková", "Clara Boot the Pilgrim", "npc_ada"),
        ("Boty si zouvám před každým chrámem. Takže u čtvrtého chodím bosky.", "I take my boots off at every temple. By the fourth I walk barefoot."), [
        scout(("Poutní kámen", "The Pilgrim Stone"),
            ("Na poutním kameni si lidé psali přání a teď tam najednou stojí prázdná místa. Jdi se podívat, co se s nimi stalo.",
             "People wrote wishes on the pilgrim stone and now there are blank spaces. Go see what became of them."),
            ("Jména tam jsou, přání zmizela. Kdo vypil, zapomněl i to, co chtěl. To je smutné.",
             "The names remain, the wishes are gone. Whoever drank forgot even what they wished. That is sad."),
            object="sarcophagus", prompt=("Prohlédnout kámen", "Inspect the stone"),
            found=("Pod každým jménem je bílá skvrna, jako by přání někdo smyl kávou.", "Under every name is a pale stain, as if coffee washed the wish away.")),
        repair(("Vůz v portálu", "The Cart in the Portal"),
            ("Prodavač svíček mi zapadl s vozem v portálu chrámu a kněz na něj marně kouzlí. Pomoz knězi, ať se chrám nezavře.",
             "A candle seller's cart stuck in the temple doorway and a priest casts at it in vain. Help the priest so the temple does not close."),
            by=person("Kněz Ambrož Malý", "Little Ambrose the Priest", "npc_monk"), obstacle="cart", prompt=("Opravit Ambrožovo kouzlo", "Fix Ambrose's spell")),
    ])

    j.chain(9, person("Ladička Anežka Vrzalová", "Agnes Creak the Debugger", "npc_villager"),
        ("Tikající věci poslouchám s uchem na prstě.", "I listen to ticking things with an ear on a finger."), [
        cache(("Bedna s chybou", "The Faulty Box"),
            ("Našla jsem bednu, která hlásí výjimku, kdykoli na ni někdo sáhne. Hlídají ji kostlivci. Prolom zámek, ať víme, co v ní je.",
             "I found a box that throws an exception whenever touched. Skeletons guard it. Break the lock so we learn what is inside."),
            ("Deník Levné ruky, všechny dny vytržené. Sestra si je ukládá jinam. To stojí za vědomí.",
             "The Cheap Hand's diary with every day torn out. She keeps them elsewhere. Worth knowing."),
            enemy="skeleton", guards=3,
            own=task(("Vrať číslo z textu. Když to číslo není, vrať -1.",
                      "Return the number from the text. If it is not a number, return -1."),
                     entry="precti",
                     starter="int precti(String s) {\n    try {\n        return Integer.parseInt(s);\n    } catch (NumberFormatException e) {\n        return 0;\n    }\n}\n",
                     solution="int precti(String s) {\n    try {\n        return Integer.parseInt(s);\n    } catch (NumberFormatException e) {\n        return -1;\n    }\n}\n",
                     tests=[show(["12"], 12), show(["kava"], -1), hide(["0"], 0)]),
            goal=("Chybující bedna", "The faulty box")),
        gather(("Vytržené listy", "Torn Pages"),
            ("Z deníku lítaly listy po celé nádvoří. Posbírej je. Na nich stojí, co si kdo nechtěl pamatovat.",
             "Pages from the diary flew all over the yard. Gather them. On them is what people did not wish to recall."),
            ("Skoro na všech je totéž datum. To bylo, když šla Kometa ke dnu. Řekni to Johaně opatrně.",
             "Nearly all bear the same date. The day Kometa went down. Tell Joanna gently."),
            object="bush", prompt=("Zvednout list", "Pick up a page"), notes=[
                ("Den, na který raději nemyslím.", "A day I would rather not think of."),
                ("Vlny byly vyšší než stěžeň.", "The waves were higher than the mast."),
                ("Držela jsem kormidlo. Johana mi křičela, ať ho pustím.", "I held the helm. Joanna screamed at me to let go.")],
            goal=("Listy z deníku", "Diary pages")),
    ])

    j.chain(9, person("Kronikář Šimon Brko", "Simon Quill the Chronicler", "npc_teacher"),
        ("Kroniku píšu na ruku. Když dojde místo, pokračuju na druhé.", "I write the chronicle on my hand. When space runs out I move to the other."), [
        cache(("Kronika v sedadle", "The Chronicle in the Bench"),
            ("Kroniku jsem schoval do bedny a brouci v ní začali ohlodávat kapitoly. Vyžeň je a otevři ji.",
             "I hid the chronicle in a box and beetles began gnawing chapters. Drive them out and open it."),
            ("Kapitola o dvou sestrách a jedné lodi je celá. Jen konec chybí. Ten ještě nikdo nenapsal.",
             "The chapter on two sisters and one ship is whole. Only the ending is missing. No one has written it yet."),
            enemy="bug", guards=3, goal=("Bedna s kronikou", "The chronicle box")),
        delivery(("Kopie pro pobřeží", "A Copy for the Coast"),
            ("Opsal jsem kapitolu o Kometě. Odnes ji strážné, ať ví, co se mohlo stát jinak.",
             "I copied the chapter on Kometa. Take it to the sentinel so she knows what might have gone otherwise."),
            to=person("Hlídka Zora", "Zora the Sentinel", "npc_guard"), prompt=("Předat kapitolu", "Hand over the chapter"),
            found=("Zora: Kometa? To byl tenkrát ten vrak? Po bouři tam na břehu stály dvě holky, jedna mokrá až po uši.",
                   "Zora: Kometa? That wreck? After the storm two girls stood on the shore, one drenched to her ears.")),
    ])

    j.chain(9, person("Stráž jeskyní Bronislav Klíč", "Bronny Key the Cave Warden", "npc_guard"),
        ("Klíče cinkají, když se bojím. Dneska zvoní jako zvon.", "My keys jingle when I am afraid. Today they toll like a bell."), [
        hunt(("Stíny na schodech", "Shadows on the Stairs"),
            ("Na schodech do chrámu chodí kostlivci, kteří nikdy neměli včerejšek. Vyžeň je, než vylezou na povrch.",
             "Skeletons who never had a yesterday walk the temple stairs. Drive them back before they reach daylight."),
            ("Schody jsou tiché. Jeden kostlivec mi na odchodu zamával. Asi si mě zapamatoval.",
             "The stairs are quiet. One skeleton waved goodbye. Perhaps he remembered me."),
            enemy="skeleton", count=4, champion=("Starý Zapomněl", "Old Forgot"), strength=2.5, goal=("Chrámové schody", "The temple stairs")),
        repair(("Balvan u pramene", "The Stone at the Spring"),
            ("Balvan ucpal pramen, ze kterého Johana chce brát vodu pro stanici. Pomocník na něj čaruje, ale voda jen kape. Oprav kouzlo.",
             "A stone plugs the spring from which Joanna wants water. A helper casts at it and water only drips. Fix the spell."),
            by=person("Pomocník Dalimil", "Dal the Helper", "npc_villager"), obstacle="rock_big", prompt=("Opravit Dalimilovo kouzlo", "Fix Dal's spell")),
    ])

    j.chain(9, person("Svíčkařka Rút Knotová", "Ruth Wickham the Candle Maker", "npc_baker"),
        ("Knoty stříhám na míru. Chrám má strop, tak měřím nahoru.", "I trim wicks to measure. The temple has a ceiling, so I measure upward."), [
        gather(("Svíčky v tmě", "Candles in the Dark"),
            ("Strážce mě prosil, abych osvětlila uličku k oltáři, a krabice svíček se mi vysypaly. Seber je, než si v tmě někdo vyvrtne kotník.",
             "The Keeper asked me to light the way to the altar and my boxes of candles spilled. Gather them before someone twists an ankle in the dark."),
            ("Uličku máme. Sestry po ní budou muset jít vedle sebe, je úzká.",
             "The way is lit. The sisters will have to walk it side by side, it is narrow."),
            object="torch", prompt=("Zvednout svíčku", "Pick up a candle"), count=3, goal=("Rozsypané svíčky", "Spilled candles")),
        scout(("Zvon bez hlasu", "The Voiceless Bell"),
            ("Chrámový zvon zmlkl, když jsme otevřeli dveře. Jdi se podívat, jestli ho něco neucpalo.",
             "The temple bell fell silent when we opened the doors. Go see whether something has muffled it."),
            ("Vystlaný zapomněnkou? Tohle někdo udělal schválně. Vyčistím ho sama.",
             "Stuffed with forgetwort? Somebody did this on purpose. I shall clean it myself."),
            object="event_bell", prompt=("Prohlédnout zvon", "Inspect the bell"),
            found=("Uvnitř zvonu jsou svazky sušené zapomněnky místo srdce.", "Inside the bell, where the clapper was, hang bundles of dried forgetwort.")),
    ])
