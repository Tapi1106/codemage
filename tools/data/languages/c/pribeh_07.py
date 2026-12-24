"""Bratrstvo Hlubiny, oblast 7: v Citadele se poprvé ukážou Dlužníci a Čtrnáctka se poprvé zeptá (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
CTRNACTKA = person("Čtrnáctka", "Fourteen", "npc_knight")
GERTRUDA = person("Zbrojířka Gertruda", "Gertrude the Armourer", "npc_smith")


def fill(c):
    c.main("r7_main", ("Lůžko pod trůnním sálem", "The Bed below the Throne Room"),
        ("Šachta číslo 7 leží pod Citadelou a Čtrnáctka tvrdí, že její kámen je ještě na místě. Kastelánka Ilsa nás pustí dál jen tehdy, "
         "když pomůžeme obyvatelům hradu. V trůnním sále navíc čeká Rytíř Dědičnosti a ten se svého dědictví jen tak nevzdá.",
         "Shaft number 7 lies beneath the Citadel, and Fourteen says its stone is still in place. Castellan Ilsa will let us through only once "
         "we have helped the folk of the castle. And in the throne room waits the Knight of Inheritance, who will not give up an heirloom without a fight."))
    c.main("r7_boss", ("Dědictví, které bolí", "A Painful Inheritance"),
        ("Rytíř Dědičnosti stojí nad šachtou 7. Klávesou F uprav jeho kouzla. Uber sílu při sestavení rytířova znaku, "
         "sniž počet plátů pancíře nebo namiř ukazatel na druhou strukturu útoku, v níž je síla nula.",
         "The Knight of Inheritance stands over shaft 7. Press F to edit his spells. Reduce the power when his crest "
         "is built, cut the number of armour plates or point to the second attack struct, which has zero power."))

    c.chain(7, LUDMILA, ("Kdo si půjčuje kladivo a nevrací ho, ten mi v dílně nezestárne.", "Whoever borrows my hammer and keeps it will not grow old in my workshop."), [
        defend(("Zloději u lůžka", "Thieves at the Bed"),
            ("Kámen číslo 7 je ještě tady a někdo pro něj přijde dnes v noci. Vidím to na stopách. Zapal u lůžka lucernu a nepusť nikoho blíž, dokud nedorazím s kladivem.",
             "Stone number 7 is still here, and somebody is coming for it tonight. The footprints say so. Light the lantern by the bed and let no one near until I arrive with my hammer."),
            ("Kámen je náš. Lapkové utekli a zapomněli tu brašnu. Na ní je vyšito jedno slovo, a to si přečtu až se sklenicí kvasu.",
             "The stone is ours. The bandits fled and left a satchel behind. One word is stitched on it, and I shall read that over a mug of kvass."),
            object="lantern_post", prompt=("Zapálit lucernu a bránit kámen", "Light the lantern and guard the stone"),
            waves=[("bandit", 2), ("bandit", 3), ("bandit", 2)],
            found=("Na brašně je vyšito DLUŽNÍCI. Uvnitř leží lístek, podle kterého se dá najít jejich truhla.",
                   "The bag is marked DEBTORS. A scrap of paper inside gives the location of their chest."),
            goal=("Lůžko s kamenem 7", "The bed with stone 7")),
        cache(("Truhla s úpisem Dlužníků", "The Debtors' Ledger Chest"),
            ("Na brašně je vyšito DLUŽNÍCI. Lístek uvnitř ukazuje na truhlu a dva lapkové už se k ní vracejí. Zažeň "
             "je a spočítej na zámku půjčky bez záznamu o vrácení.",
             "The bag is marked DEBTORS. A scrap inside points to a chest, and two bandits are already heading back "
             "to it. Drive them off and count the loans with no return recorded to open the lock."),
            ("Pět. Přesně tolik, kolik chybí Čtrnáctce. Takže to nejsou krysy ani vichřice. Jsou to lidi, co slibují a nevracejí.",
             "Five. Exactly as many as Fourteen is missing. So it is neither rats nor gales. It is people who promise and do not give back."),
            enemy="bandit", guards=2, prompt=("Spočítat nevrácené kameny", "Count the unreturned stones"),
            own=task(("Každá půjčka je struktura Pujcka s číslem kamene a příznakem vraceno (1 ano, 0 ne). Vrať, kolik z prvních n půjček se nevrátilo.",
                      "Each loan is a struct Pujcka with a stone number and a vraceno flag (1 yes, 0 no). Return how many of the first n loans were not returned."),
                entry="nevraceno",
                starter="typedef struct {\n    int kamen;\n    int vraceno;\n} Pujcka;\n\nint nevraceno(const Pujcka p[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        if (p[i].vraceno == 1) pocet++;\n    }\n    return pocet;\n}\n",
                solution="typedef struct {\n    int kamen;\n    int vraceno;\n} Pujcka;\n\nint nevraceno(const Pujcka p[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        if (p[i].vraceno == 0) pocet++;\n    }\n    return pocet;\n}\n",
                tests=[{"args": [[{"kamen": 2, "vraceno": 0}, {"kamen": 3, "vraceno": 0}, {"kamen": 4, "vraceno": 1}], 3], "expect": 2, "visible": True},
                       {"args": [[{"kamen": 5, "vraceno": 0}], 1], "expect": 1, "visible": True},
                       {"args": [[{"kamen": 1, "vraceno": 1}, {"kamen": 2, "vraceno": 1}], 2], "expect": 0, "visible": False},
                       {"args": [[{"kamen": 9, "vraceno": 0}], 0], "expect": 0, "visible": False}]),
            found=("V truhle je úpis. Pět kamenů na dluh, pět slibů a žádné datum. Dole podpis „Dlužníci“.",
                   "There's a ledger in the chest. Five stones on loan, five promises and no date. It's signed ‘The "
                   "Debtors’."),
            goal=("Truhla Dlužníků", "The Debtors' chest")),
        delivery(("Úpis pro Čtrnáctku", "The IOU for Fourteen"),
            ("Čtrnáctka si pamatuje, jak Srdcostroj pracuje, ale slib zatím nikdy nedostala. Dones jí úpis. Jsem "
             "zvědavá, co řekne, když v něm není ani jeden rozkaz.",
             "Fourteen remembers how the Heart-engine works, but nobody's ever made her a promise. Take her the IOU. "
             "I'd like to hear what she makes of it without an order to follow."),
            to=CTRNACTKA, prompt=("Ukázat úpis", "Show the IOU"),
            found=("Čtrnáctka dlouho čte a potom tiše řekne: „DOTAZ: když kameny nevrátí, co pak začne chybět?“ Je to "
                   "poprvé, co se na něco ptá.",
                   "Fourteen reads for a long time and then says, “QUERY: if the stones aren't returned, what goes "
                   "missing next?” It's the first question she's ever asked.")),
    ], guild=True)

    c.chain(7, person("Panoš Hynek", "Hal the Squire", "npc_villager"),
        ("Tenhle knoflík leštím od rána. Od ostatních se prý liší.", "I have been polishing this button since morning. They say it differs from the others."), [
        repair(("Vůz s výzbrojí", "The Armoury Cart"),
            ("Otřes mi převrátil vůz s brněním. Rytíři se v tom hrabou a každý hledá svou levou rukavici. Vítek "
             "zkusil vůz zvednout kouzlem. Pomoz mu, ať se zase dostaneme na cestu.",
             "The tremor overturned my armour cart. The knights are rooting through it, each looking for his own left "
             "gauntlet. Wick tried a spell to lift the cart. Help him get us back on the road."),
            by=person("Kamarád Vítek", "Wick the Friend", "npc_guard"), obstacle="cart", prompt=("Opravit Vítkovo kouzlo", "Fix Wick's spell")),
        delivery(("Vzkaz zbrojířce", "A Note for the Armourer"),
            ("Jedné přilbě chybí číslo a zbrojířka bez čísel nespí. Dones jí moje omluvy, než si ho vymyslí.",
             "One helmet is missing its number, and the armourer does not sleep without numbers. Take her my apologies before she makes one up."),
            to=GERTRUDA, prompt=("Předat omluvu", "Deliver the apology"),
            found=("Gertruda: Přilba bez čísla? Sedmačtyřicítka. Vždycky to je sedmačtyřicítka, ta se ráda schová.",
                   "Gertrude: A helmet with no number? Number forty-seven. It is always forty-seven, that one likes to hide.")),
    ])

    c.chain(7, GERTRUDA, ("Každá přilba má číslo. Bez čísla je to jen hrnec s hledím.", "Every helmet has a number. Without one it is just a pot with a visor."), [
        gather(("Rozházené korouhve", "Scattered Banners"),
            ("Otřes shodil korouhve a vítr je odnesl kus od cesty. Posbírej je, ať je můžu rozdat správným družinám.",
             "The tremor shook the banners loose and the wind carried them off the road. Gather them so I can give "
             "them back to the right companies."),
            ("Všechny čtyři. Jedna má na sobě otisk boty se záplatovanou podrážkou. Tu přidám do účtu.",
             "All four. One bears the print of a boot with a patched sole. That goes on somebody's bill."),
            object="banner_0", prompt=("Zvednout korouhev", "Pick up the banner"), count=4, goal=("Rozfoukané korouhve",
                                                                                                  "Windblown banners")),
        riddle(("Dva štíty, jedna rána", "Two Shields, One Blow"),
            ("Panoši mi tvrdí, že když jednou oslabím kopii štítu, oslabí se i ten původní. Napsala jsem to, ať se hádka vyřeší.",
             "The squires insist that weakening a copy of a shield weakens the original too. I wrote it down, so the quarrel can be settled."),
            by=GERTRUDA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
struct Stit { int pevnost; };
void oslab(struct Stit *s) { s->pevnost -= 3; }
int main(void) {
    struct Stit a = {10};
    struct Stit b = a;
    oslab(&b);
    printf("%d %d", a.pevnost, b.pevnost);
}
""",
            answers=["10 7", "7 7", "10 10", "7 10"],
            hint=("Najdi místo, kde vzniká druhá struktura, a sleduj, na kterou z nich pak míří adresa.", "Find where the second struct is made and watch which one the address points at."),
            why=("Přiřazením b = a vznikne samostatná kopie. Funkce dostane adresu kopie, takže originál zůstane celý.",
                 "Assigning b = a makes a separate copy. The function gets the address of the copy, so the original stays whole."),
            thanks=("Takže originál drží. Panoši si budou muset leštit knoflíky místo hádek.", "So the original holds. The squires can polish buttons instead of bickering.")),
    ])

    c.chain(7, person("Kuchař Bonifác", "Boniface the Cook", "npc_baker"),
        ("Všechno ochutnávám stejnou vařečkou. Chutná po všem.", "I taste everything with the same wooden spoon. It tastes of everything."), [
        defend(("Kostlivci a sýr", "Skeletons after the Cheese"),
            ("Vynesl jsem zásoby na vzduch a už se k nim šinou kostlivci. Nejedí, ale všechno ohryzají. Hlídej jídlo, "
             "než se vrátím s košem.",
             "I put our supplies out to air and skeletons are already shambling over. They can't eat, but they'll "
             "gnaw anything. Guard the food while I fetch a basket."),
            ("Sýr přežil. Vařečka, kterou jsem po nich hodil, už míň. Ta stejně pamatovala sedmnáct jídel.",
             "The cheese survived. The spoon I threw at them didn't fare so well. It had seen seventeen meals anyway."),
            object="find_food", prompt=("Bránit zásoby", "Guard the supplies"),
            waves=[("skeleton", 2), ("skeleton", 3)], goal=("Jídlo na vzduchu", "Supplies left to air")),
        cache(("Truhla s kořením", "The Spice Chest"),
            ("Koření mi někdo odtáhl k cestě do truhly. Sedí u ní lapka, který si myslí, že tam je poklad. Je tam "
             "skořice. Zažeň ho a otevři.",
             "Someone dragged my spices off in a chest by the road. There's a bandit sitting by it who thinks it's "
             "treasure. It's cinnamon. Chase him away and open it."),
            ("Skořice, pepř i šafrán! Jen chybí bobkový list. Ten si asi někdo půjčil a nevrátil.",
             "Cinnamon, pepper and saffron! Only the bay leaf is missing. Someone borrowed that and never gave it back, I suppose."),
            enemy="bandit", guards=1, goal=("Truhla u cesty", "Chest by the road")),
    ])

    c.chain(7, person("Hlasatelka Klárka", "Clara the Herald", "npc_messenger"),
        ("Všechno vyhlašuju nahlas. I když kýchnu.", "I announce everything aloud. Even a sneeze."), [
        scout(("Vyhláška na nástěnce", "The Notice on the Board"),
            ("Někdo mi přes moji vyhlášku o turnaji přibil cizí papír. Jdi se podívat, co na něm stojí. Já to vyhlašovat nebudu, dokud nevím, čí to je.",
             "Somebody has nailed a stranger's paper over my tournament notice. Go and see what it says. I shall announce nothing until I know whose it is."),
            ("„Půjčujeme si jen to, co nikdo nepočítá“? Tak to mě urazili. Já to vyhlásím, a hodně nahlas, že jsme to spočítali.",
             "\"We borrow only what nobody counts\"? That is an insult. I shall announce it, very loudly, that we have counted."),
            object="notice_board", prompt=("Přečíst cizí papír", "Read the stranger's paper"),
            found=("Na papíře je napsáno: „Půjčujeme si jen to, co nikdo nepočítá. Podepsáni: Dlužníci.“",
                   "The paper reads: \"We borrow only what nobody counts. Signed: The Debtors.\""),
            goal=("Vývěska u mokřiny", "Noticeboard by the marsh")),
        repair(("Trám pod hradbou", "A Beam beneath the Wall"),
            ("Otřes uvolnil trám ze střechy a ten teď překáží pod hradbou. Jindra na něj kouzlil, ale trám se ani "
             "nepohnul. Najdi v jeho kouzle chybu.",
             "The tremor shook a beam loose and it's blocking the way below the wall. Jindra tried a spell, but the "
             "beam didn't budge. Find the fault in his spell."),
            by=person("Panoš Jindra", "Harry the Squire", "npc_villager"), obstacle="log", prompt=("Opravit Jindrovo kouzlo", "Fix Harry's spell")),
    ])

    c.chain(7, person("Stará rytířka Dobromila", "Old Dame Dorothea", "npc_knight"),
        ("Každé soše salutuju. Některé mi už pokývly.", "I salute every statue. Some of them have started nodding back."), [
        hunt(("Rezavá hlídka", "The Rusty Watch"),
            ("Na ochozu pochoduje kostlivá hlídka, která už sto let nedostala rozkaz skončit. Jejich velitel rezaví a o to hůř štěká. Rozežeň je.",
             "A skeleton watch still paces the parapet, a hundred years without an order to stand down. Their captain rusts, and barks all the louder. Break them up."),
            ("Ochoz je volný. Rezavý kapitán mi v posledním okamžiku zasalutoval, takže mu to přičítám k dobru.",
             "The parapet is clear. The rusty captain saluted me at the last moment, so I shall give him credit for that."),
            enemy="skeleton", count=4, champion=("Rezavý kapitán", "The Rusty Captain"), strength=2.6, goal=("Hlídka na ochozu", "The watch on the parapet")),
        cache(("Zamčený štít", "The Locked Shield"),
            ("V truhle u mokřiny mám štít po své babičce. Jenže u ní postává kostlivec a ani nesalutuje. Vyřiď to s "
             "ním a truhlu otevři.",
             "My grandmother's shield is in a chest by the marsh. A skeleton's standing beside it and won't even "
             "salute. Deal with him and open the chest."),
            ("Babiččin štít! I s dírou po kopí. Tu si nenechám zalepit.",
             "Grandmother's shield! Hole from the lance and all. I shall not have it patched."),
            enemy="skeleton", guards=1, goal=("Truhla u mokřiny", "Chest by the marsh")),
    ])
