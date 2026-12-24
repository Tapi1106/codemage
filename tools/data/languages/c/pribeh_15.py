"""Bratrstvo Hlubiny, oblast 15: Vilma se vrací a Bratrstvo se učí půjčovat tak, aby se vždycky vracelo (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

VILMA = person("Vilma Dlužná", "Wilma Owing", "npc_messenger")
LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
JITKA = person("Kontrolorka Jitka", "Judith the Inspector", "npc_teacher")


def fill(c):
    c.main("r15_main", ("Kniha půjček a vracení", "The Book of Borrowing and Giving Back"),
        ("Šachta číslo 15 je pod Dílnou Nástrojů, kde mistryně Ida nehádá, ale zkouší. Vilma a Bratrstvo si tu chtějí postavit nástroj, "
         "který hlídá každou půjčku od začátku do konce. Pomoz lidem z dílny a najdeme chyby dřív, než nějaká sebere kámen.",
         "Shaft number 15 lies beneath the Tool Workshop, where Master Ida does not guess, she tests. Wilma and the Brotherhood want to build a tool here "
         "that watches every loan from start to finish. Help the workshop folk and we will catch the mistakes before one of them takes a stone."))

    c.chain(15, VILMA, ("Ludmila mi dala kladívko. Neklepu s ním, jen ho držím, ať si zvyknu.", "Ludmila gave me a hammer. I do not tap with it, I just hold it, to get used to it."), [
        gather(("Díly pro půjčovací nástroj", "Parts for the Loan Tool"),
            ("Nástroj na hlídání půjček potřebuje krystaly, které si pamatují, kdo co má. Vysypaly se mi po dlažbě "
             "poblíž domu. Jeden z nich nosil Vojta na krku. Posbírej je, prosím.",
             "The tool to track loans needs crystals that remember who has what. I spilt them on the paving near the "
             "house. Voyta used to wear one round his neck. Please gather them."),
            ("Všechny jsou tady, i ten Vojtův. Myslela jsem, že ho do nástroje dát nedokážu. Dokážu.",
             "All here, Voyta's too. I thought I could never put that one into the tool. I can."),
            object="crystal_2", prompt=("Sebrat krystal", "Pick up the crystal"), count=5, goal=("Krystaly na dlažbě",
                                                                                                 "Crystals on the paving")),
        cache(("Zkušební skříňka", "The Test Box"),
            ("Ida nám dala skříňku na zkoušku. Zámek pustí, jen když nástroj pozná, že někdo vrátil víc, než si půjčil, hned jak se to stane. Kolem jsou brouci. Zažeň je a otevři ji.",
             "Ida gave us a box for the test. The lock opens only if the tool spots someone returning more than they borrowed, the moment it happens. Bugs are about. Drive them off and open it."),
            ("Prošlo to! A u mé starší půjčky ukazuje dluh nula. Vypadá to skoro jako odpuštění.",
             "It passed! And for my older loan it shows a debt of nought. It looks almost like forgiveness."),
            enemy="bug", guards=3, prompt=("Zkusit nástroj na zámku", "Test the tool on the lock"),
            own=task(("Záznam 1 znamená půjčku kamene, -1 vrácení. Vrať, kolik kamenů je právě půjčených. Když někdy vrácení předběhne půjčky, vrať -1 hned.",
                      "A record of 1 means a stone is borrowed, -1 means returned. Return how many stones are out. If a return ever outnumbers the loans, return -1 straight away."),
                entry="dluh",
                starter="int dluh(const int zaznamy[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        pocet += zaznamy[i];\n    }\n    if (pocet < 0) return -1;\n    return pocet;\n}\n",
                solution="int dluh(const int zaznamy[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        pocet += zaznamy[i];\n        if (pocet < 0) return -1;\n    }\n    return pocet;\n}\n",
                tests=[{"args": [[1, 1, -1], 3], "expect": 1, "visible": True}, {"args": [[1, -1, -1, 1], 4], "expect": -1, "visible": True},
                       {"args": [[-1, 1], 2], "expect": -1, "visible": False}, {"args": [[1], 0], "expect": 0, "visible": False}]),
            goal=("Zkušební skříňka", "The test box")),
        delivery(("První záznam pro Ludmilu", "The First Entry for Ludmila"),
            ("Do nové knihy chci jako první zapsat kámen, který jsem vrátila. Dones ten list Ludmile. Já nevím, co by mi řekla, a chci to slyšet od tebe.",
             "The first entry in the new book should be a stone I have returned. Take the page to Ludmila. I do not know what she would say to me and want to hear it from you."),
            to=LUDMILA, prompt=("Předat první záznam", "Deliver the first entry"),
            found=("Ludmila dlouho čte. „Písmo má pořád stejně křivé,“ řekne a utře si oči. „Řekni jí, že kovadlina v dílně je volná.“",
                   "Ludmila reads for a long while. \"Her writing is as crooked as ever,\" she says, wiping her eyes. \"Tell her the anvil in the shop is free.\"")),
    ], guild=True)

    c.chain(15, person("Mechanik Alois", "Alois the Mechanic", "npc_smith"),
        ("Když něco skřípe, poslouchám. Když to přestane, utíkám.", "When something squeaks I listen. When it stops, I run."), [
        repair(("Vůz se součástkami", "The Parts Cart"),
            ("Vozík se šroubky uvízl cestou do dílny a tovaryš ho nedostal z místa ani kouzlem. Oprav mu ho, než se "
             "nám v dílně zastaví práce.",
             "The cartload of screws got stuck on the way to the workshop and my apprentice couldn't shift it with a "
             "spell. Fix it for him before work grinds to a halt."),
            by=person("Tovaryš Rosťa", "Ross the Journeyman", "npc_villager"), obstacle="cart", prompt=("Opravit Rosťovo kouzlo", "Fix Ross's spell")),
        defend(("Ozubená kolečka v ohrožení", "Cogs under Siege"),
            ("Golemové si myslí, že naše ozubená kolečka jsou bonbony. Vysypala se u lesa. Hlídej je, než se vrátím s "
             "bednou.",
             "The golems think our cogs are sweets. They've spilled by the woods. Guard them while I go back for a "
             "crate."),
            ("Kolečka jsou v bezpečí. Jednomu golemovi jsem musel dát vyhořelý šroubek na uklidněnou.",
             "The cogs are safe. I had to give one golem a burnt screw to settle him down."),
            object="find_gear", prompt=("Hlídat ozubená kolečka", "Guard the cogs"),
            waves=[("golem", 2), ("golem", 3), ("bug", 3)], goal=("Kolečka u lesa", "The cogs by the woods")),
        delivery(("Olej pro dmychadlo", "Oil for the Bellows"),
            ("Dmychadlo u Zdislavy píská tak, že ho slyším až sem a nemůžu poslouchat nic jiného. Zanes jí konvičku s olejem.",
             "Zdislava's bellows whistle so loud that I hear them from here and can hear nothing else. Take her this can of oil."),
            to=person("Kovářka Zdislava", "Zdislava the Smith", "npc_smith"), prompt=("Předat konvičku", "Hand over the oil can"),
            found=("Zdislava nakape a dmychadlo ztichne. „Alois poslouchá moc dobře. Řekni mu, že teď mu skřípe levá bota.“",
                   "Zdislava oils the bellows and they fall silent. \"Alois listens too well. Tell him his left boot is squeaking now.\"")),
    ])

    c.chain(15, JITKA, ("Kontroluju všechno dvakrát. Ty druhé kontroly kontroluju třikrát.", "I check everything twice. The second checks I check three times."), [
        riddle(("Zapomenutý zub", "The Forgotten Tooth"),
            ("Mechanik mi ukázal program, který sčítá zuby na kolečkách, a tvrdí, že je správně. Řekni mi, co z něj vyjde doopravdy.",
             "The mechanic showed me a program adding up the teeth on his cogs and swears it is right. Tell me what really comes out."),
            by=JITKA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int zuby[4] = {2, 4, 6, 8}, soucet = 0;
    for (int i = 1; i < 4; i++) {
        soucet += zuby[i];
    }
    printf("%d", soucet);
}
""",
            answers=["18", "20", "14", "10"],
            hint=("Podívej se, na kterém indexu pole začíná a kde cyklus začne počítat.", "Look at which index an array starts and where the loop starts counting."),
            why=("Pole začíná na indexu 0, ale cyklus začne na 1. Vynechá první hodnotu, tedy 2, a sečte 4, 6 a 8.",
                 "The array starts at index 0, but the loop starts at 1. It skips the first value, 2, and adds 4, 6 "
                 "and 8."),
            thanks=("Takže chybí dvojka. Zapíšu to do protokolu a mechanikovi pod nos.", "So a two is missing. Into the report it goes, and under the mechanic's nose.")),
        cache(("Skříňka s protokoly", "The Report Box"),
            ("Kontrolní protokoly jsou zamčené ve skříňce a kolem ní krouží kostlivci, kteří je nejspíš chtějí opravit. Vyžeň je a otevři ji.",
             "The inspection reports are locked in a box with skeletons circling it, presumably wishing to correct them. Chase them off and open it."),
            ("Protokoly jsou kompletní. Kostlivci mi v nich dopsali dva překlepy. Ty nechám jako důkaz.",
             "The reports are complete. The skeletons added two typos. I shall keep them as evidence."),
            enemy="skeleton", guards=2, goal=("Skříňka s protokoly", "The report box")),
    ])

    c.chain(15, person("Zkoušečka strojů Monika", "Monica the Machine Tester", "npc_ada"),
        ("Zkouším všechno tak dlouho, dokud se to nerozbije. Pak to opravím.", "I test everything until it breaks. Then I mend it."), [
        scout(("Stroj, který prošel", "The Machine that Passed"),
            ("Mezi stromy stojí stroj, který mistr prohlásil za hotový, a já mu nevěřím. Podívej se, jestli opravdu "
             "dělá, co má.",
             "There's a machine among the trees which the master says is ready. I'm doubtful. See if it does what "
             "it's meant to do."),
            ("Točí se dozadu? Takže mistr zkoušel jen jeden směr. To mu řeknu moc laskavě.",
             "It turns backwards? So the master only tried one direction. I shall tell him very kindly."),
            object="event_forge_blocks", prompt=("Vyzkoušet stroj", "Try the machine"),
            found=("Stroj poslušně běží, dokud do něj nestrčíš z druhé strany. Pak se začne točit opačně.",
                   "The machine runs obediently until you push it from the other side. Then it turns the other way."),
            goal=("Zkoušený stroj", "The machine on trial")),
        repair(("Kláda na zkušební dráze", "A Log on the Test Track"),
            ("Přes dlažbu, kudy vedu zkoušky, leží kláda. Zkusila jsem ji odvalit kouzlem a můj stroj se bez volné "
             "cesty ani nerozjede. Najdi v kouzle chybu.",
             "A log's lying across the paving where I run my trials. I tried to move it with a spell and I can't even "
             "set my machine going until the way's clear. Find the fault in the spell."),
            by=person("Zkoušečka strojů Monika", "Monica the Machine Tester", "npc_ada"), obstacle="log", prompt=("Opravit Monikino kouzlo", "Fix Monica's spell")),
    ])

    c.chain(15, person("Nástrojář Hubert", "Hubert the Toolmaker", "npc_monk"),
        ("Každé kladivo u mě bydlí na háčku se jménem. Spí se jim tam dobře.", "Every hammer lives on a hook with its name. They sleep well there."), [
        hunt(("Zloději kladiv", "Hammer Thieves"),
            ("Skřeti si chodí pro nářadí a vůbec nepodepisují půjčky. Vůdce nosí za pasem moje nejlepší kladivo. Vyžeň je.",
             "Goblins drop by for tools and never sign the loan book. Their chief wears my best hammer in his belt. Drive them out."),
            ("Kladivo je zpátky na háčku. Jmenuje se Růžena a je dojatá.",
             "The hammer is back on its hook. Her name is Rose and she is quite overcome."),
            enemy="goblin", count=4, champion=("Kladivář", "Hammerhand"), strength=3.6, goal=("Skřeti s nářadím", "Goblins with tools")),
        gather(("Bedny bez jmenovky", "Crates without Name Tags"),
            ("Poblíž cesty leží bedny s nářadím, které někdo vrátil a neřekl to. V knize je mám pořád jako půjčené. "
             "Posbírej je, ať nikomu nekřivdím.",
             "There are crates of tools near the path that someone returned without telling me. They're still out on "
             "loan in my book. Gather them so I can put it right."),
            ("Pět beden a pět škrtnutých dluhů. Jednomu tovaryši se půjdu omluvit ještě dnes.",
             "Five crates and five debts struck off. There is a journeyman I shall apologise to today."),
            object="crate", prompt=("Zvednout bednu", "Pick up the crate"), count=5, goal=("Vrácené bedny u cesty",
                                                                                           "Returned crates by the path")),
    ])
