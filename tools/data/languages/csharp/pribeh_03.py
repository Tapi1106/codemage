"""Velký turnaj Sedmi praporů, oblast 3: Smyčkové hory."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import code, hide, show

SILVIE = person("Trenérka Silvie Jestřábová", "Coach Sylvie Hawke", "npc_ada")


def fill(c):
    c.main("r3_main", ("Prapor Kozorožce", "The Ibex Banner"),
        ("Třetí prapor čeká v horách, kde se disciplína jmenuje výdrž: kdo začne, musí dojít až nahoru a po cestě nezapomenout, kolikátý je to krok. "
         "Trenérka Silvie říká, že kdo neumí opakovat, neumí trénovat. Pomoz horalům a na vrcholu vyzvi Lavinového Golema.",
         "The third banner waits in the mountains, where the discipline is called stamina: whoever starts must climb to the top and not forget which step they are on. "
         "Coach Sylvie says that whoever cannot repeat cannot train. Help the mountain folk and challenge the Avalanche Golem at the summit."))
    c.main("r3_boss", ("Kámen za kamenem", "Stone after Stone"),
        ("Lavinový Golem je horské kolo turnaje a valí na tebe kameny pořád dokola. Když ho chytíš při seslání, stiskni F a rozbij jeho cyklus: "
         "buď ať neproběhne ani jednou, nebo ho zacykli navždy. Nekonečnou smyčku hra zastaví a kouzlo se rozpadne.",
         "The Avalanche Golem is the mountain round of the tourney and keeps rolling stones at you. Catch it casting, press F and break its loop: "
         "either make it not run even once, or make it run for ever. The game stops an endless loop and the spell falls apart."))

    c.chain(3, SILVIE, ("Koleno mi předpovídá počasí a tvoje chyby. Obojí vychází.", "My knee forecasts the weather and your mistakes. Both come true."), [
        trial(("Tři pulzy do kopce", "Three Pulses Uphill"),
            ("Na úbočí stojí tři cvičné runy z časů, kdy jsem ještě vyhrávala. Každá potřebuje o jeden pulz víc než ta předchozí, jinak se výcvik rozsype a ty se naučíš "
             "jen padat. Seřiď je, já si mezitím namažu koleno.",
             "Three practice runes stand on the slope from the days when I still used to win. Each one needs one pulse more than the last, or the training falls apart and all you learn "
             "is how to fall. Tune them while I rub ointment on my knee."),
            prompt=("Seřídit tréninkové runy", "Tune the training runes"),
            own=task(("Sečti čísla od 1 do počtu run včetně. Pro 0 run vrať 0.", "Sum the numbers from 1 through the number of runes. Return 0 for zero runes."),
                entry="Pulzy",
                starter=code("""
                    int Pulzy(int pocet)
                    {
                        return pocet;
                    }
                """),
                solution=code("""
                    int Pulzy(int pocet)
                    {
                        int soucet = 0;
                        for (int i = 1; i <= pocet; i++)
                            soucet += i;
                        return soucet;
                    }
                """),
                tests=[show([1], 1), show([3], 6), hide([0], 0), hide([5], 15)])),
        defend(("Zkouška u mezníku", "The Cairn Trial"),
            ("Teď zkouška výdrže. Stůj u mezníku a nepusť nikoho dál, vlny půjdou jedna za druhou. Když se ti budou třást kolena, neboj, mně se taky třesou a já jen sedím.",
             "Now the test of stamina. Stand by the cairn and let nobody past, the waves will come one after another. If your knees wobble do not worry, mine do too and I am only sitting."),
            ("Stačí. Postoj držíš líp než většina šampionů, kterým jsem brala vítězství. A z jednoho mám v kapse žlutý lístek s tvým jménem.",
             "Enough. You hold a stance better than most champions I ever beat. And I have a yellow slip in my pocket with your name on it."),
            object="mountain_cairn", prompt=("Zahájit zkoušku výdrže", "Begin the stamina test"), waves=[("skeleton", 2), ("wolf", 2), ("skeleton", 3)],
            found=("Na lístku stojí, že z tvého tréninku nebude nic. Kdosi už na to vsadil.", "The slip says your training will come to nothing. Somebody has already staked money on it."),
            goal=("Cvičný mezník", "The training cairn")),
    ], guild=True)

    c.chain(3, person("Pastevec Bartoloměj", "Bartholomew the Shepherd", "npc_elder"),
        ("Ovce počítám po párech, jinak bych usnul.", "I count the sheep in pairs or I would fall asleep."), [
        gather(("Zaběhlé ovce", "Strayed Sheep"),
            ("Praporový pochod vyplašil stádo. Jehňatům jsem uvázal na krk barevné stuhy, abych je rozeznal, a teď jich pár leží v trávě. Najdi je, třeba podle nich poznám, kudy šla.",
             "The banner march startled my flock. I tied coloured ribbons round the lambs' necks to tell them apart, and now some are lying in the grass. Find them and I might be able to tell which way the lambs went."),
            ("Tak k seníku! Všechna tři jsou v seně a jedno spí v Vavřincově přilbici. Ať si ji nechá, mně je jedno jedno.",
             "So, to the hay barn! All three are in the hay and one is asleep in Sir Lawrence's helmet. Let him keep it, one lamb is nothing to me."),
            object="find_cloth", prompt=("Zvednout ovčí stuhu", "Pick up the lamb's ribbon"), notes=[
                ("Na první stuze ulpěl chomáček vlny.", "A tuft of wool is caught on the first ribbon."),
                ("Druhá stuha leží mezi kamínky, které se sesypaly ze svahu.", "The second ribbon lies among pebbles that tumbled down the slope."),
                ("Třetí stuha je okousaná. Jehně se z ní nejspíš vyvléklo samo.",
                 "The third ribbon has been chewed. The lamb probably wriggled out of it.")],
            goal=("Roztroušené stuhy", "Scattered ribbons")),
        hunt(("Vlčí kibicové", "Wolves in the Crowd"),
            ("Vlci se sešli na zápasu jako diváci a fandí proti mým ovcím. Jejich vůdce řve nejhlasitěji. Vyžeň je ze stráně, ať se turnaj neposune na večeři.",
             "Wolves turned up to the bouts as spectators and are cheering against my sheep. Their leader howls the loudest. Chase them off the slope before the tourney turns into their supper."),
            ("Ticho! Ovce ti mečením fandí. To u nich nic neznamená, ale je to milé.", "Quiet at last! The sheep bleat in your favour. It means nothing from them, but it is kind."),
            enemy="wolf", count=3, champion=("Křikloun", "Big Mouth"), strength=2.0, goal=("Vlčí stráň", "The wolf slope")),
        repair(("Balvan na stezce ovcí", "The Boulder on the Sheep Path"),
            ("Balvan zavřel stezku na jarní pastvu. Neteř čaruje, ale kámen jen zavrzá a zůstane, kde byl. Poraď jí.",
             "A boulder has shut the path to the spring pasture. My niece has been casting, but the stone only creaks and stays where it was. Advise her."),
            by=person("Neteř Terezka", "Tess", "npc_villager"), obstacle="rock_big", prompt=("Opravit Terezčino kouzlo", "Fix Tess's spell")),
    ])

    c.chain(3, person("Horník Ignác", "Ignatius the Miner", "npc_smith"),
        ("Kahan si zhasínám a rozžíhám pořád dokola. Říkají, že je to zlozvyk.", "I keep putting my lamp out and lighting it again. They call it a bad habit."), [
        cache(("Důlní skříňka", "The Pit Box"),
            ("Vyzvedli jsme na světlo starou skříňku se sázkami z minulého turnaje. Zarostla hlínou a hlídají ji kostlivci, kteří tehdy prohráli. Otevři ji a zjisti, kdo je tak vytočil.",
             "We dug up an old box of wagers from the last tourney. It is caked in soil and guarded by skeletons who lost back then. Open it and find out who upset them."),
            ("Sázky z doby před třiceti lety a na vrchním listu úsměvavý mužík s brýlemi. Jmenoval se Kurz. Tenhle Kurz je pořád na světě?",
             "Wagers from thirty years ago, and on the top sheet a smiling little man with spectacles. His name was Kurz. Is that Kurz still alive?"),
            enemy="skeleton", guards=2, found=("Na starém sázkovém listu je pod vybledlým otiskem palce podpis P. Kurz.",
                                               "An old betting sheet bears a faded thumbprint and the signature P. Kurz."),
            goal=("Vykopaná skříňka", "The unearthed box")),
        riddle(("Kolik vozíků", "How Many Carts"),
            ("Když mi do štoly přijde rozhodčí, chce počet vozíků. Napsal jsem si na to smyčku, ale řekl bych, že počítá jinak než já. Co vypíše?",
             "When the referee comes into my gallery, he wants the cart count. I wrote a loop for it, but I suspect it counts differently from me. What does it print?"),
            by=person("Horník Ignác", "Ignatius the Miner", "npc_smith"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int soucet = 0;
for (int i = 0; i < 5; i += 2)
{
    soucet += i;
}
Console.WriteLine(soucet);
""",
            answers=["6", "20", "10", "2"],
            hint=("Napiš si hodnoty i v každém kole a zastav se přesně tam, kde podmínka přestane platit.",
                  "Write down i on each pass and stop exactly where the condition fails."),
            why=("Proměnná i je postupně 0, 2 a 4, dohromady šest.", "The variable i takes 0, 2 and 4, which makes six."),
            thanks=("Šest. Takže jsem jeden vozík zapil. Díky, já to rozhodčímu vysvětlím jinak.", "Six. So I drank one cart. Thanks, I shall explain it to the referee differently.")),
        gather(("Kusy rudy pro medaile", "Ore for the Medals"),
            ("Medaile pro třetí kolo se kujou z naší rudy a mně se vysypala cestou ze štoly. Nasbírej ji, než ji pozře lopata.",
             "The medals for the third round are forged from our ore and I spilt it on the way out of the mine. Gather it up before the shovel eats it."),
            ("Krásný kus. Kovář z ní udělá medaile a jednu navíc pro tu, co to dřív vyhrála. Silvie o ni ani nežádá.",
             "Lovely pieces. The smith will make medals from them, and one extra for the one who used to win. Sylvie does not even ask for it."),
            object="crystal_1", prompt=("Sebrat kus rudy", "Pick up the ore"), count=4, goal=("Rozsypaná ruda", "Spilt ore")),
    ])

    c.chain(3, person("Lesnice Zdislava", "Zdislava the Path Warden", "npc_guard"),
        ("Každý ukazatel klepu třikrát. Na čtvrtý klep už by byl zbytečný.", "I tap every signpost three times. A fourth tap would be wasteful."), [
        scout(("Ukazatel, který mate", "A Misleading Marker"),
            ("Soutěžící chodí v kruzích a dva se mi už podruhé vrátili na start. Na runovém kameni je šipka pro běžce. Mrkni na ni, než se ztratí i Vavřinec, který prý zná cestu poslepu.",
             "The competitors are going in circles. Two have already come back to the start twice. There's an arrow on the rune stone for the runners. See where it points before even Sir Lawrence gets lost. He reckons he could find his way blindfolded."),
            ("Takže ukazatel otočili a lístek zapomněli. Ukazatele mi bude hlídat Bartoloměj, pokud nezaspí.",
             "So they turned the sign and forgot a slip. Bartholomew can watch my signposts, if he does not nod off."),
            object="rune_stone_1", prompt=("Prohlédnout ukazatel", "Inspect the signpost"),
            found=("Šipka míří zpátky ke startu a pod ní je čerstvě vyryté kurzovní číslo.", "The arrow points back to the start and a fresh betting odds number is scratched beneath it."),
            goal=("Kámen se šipkou", "The stone with the arrow")),
        cache(("Ztracené horské lano", "The Missing Mountain Rope"),
            ("V truhle mezi stromy zůstalo lano na horskou etapu a usnuli na ní kostlivci. Zámek chce délku všech kusů lana dohromady a ten starý jeden kus vynechá. Vyžeň je a zámek oprav.",
             "The rope for the mountain stage was left in a chest among the trees and skeletons have fallen asleep on it. The lock wants the length of all the pieces of rope together and the old one leaves a piece out. Chase them off and mend the lock."),
            ("Lano je celé, i když má uzel tam, kde neměl být. Na ten uzel si dám pozor, klepnu ho třikrát.",
             "The rope is whole, though there is a knot where none should be. I shall watch that knot and tap it three times."),
            enemy="skeleton", guards=2, prompt=("Sečíst kusy lana", "Add up the rope"), goal=("Truhla s lanem", "The rope chest"),
            own=task(("Vrať délku všech kusů lana dohromady.", "Return the total length of all the pieces of rope."),
                entry="Delka",
                starter=code("""
                    int Delka(int[] kusy)
                    {
                        int celkem = 0;
                        for (int i = 1; i < kusy.Length; i++)
                            celkem += kusy[i];
                        return celkem;
                    }
                """),
                solution=code("""
                    int Delka(int[] kusy)
                    {
                        int celkem = 0;
                        for (int i = 0; i < kusy.Length; i++)
                            celkem += kusy[i];
                        return celkem;
                    }
                """),
                tests=[show([[5, 3, 2]], 10), show([[7, 1]], 8), hide([[]], 0), hide([[4]], 4)])),
    ])

    c.chain(3, person("Stavitelka lávek Agáta", "Agatha the Footbridge Builder", "npc_villager"),
        ("Každé prkno si nejdřív prošlápnu, než mu uvěřím.", "I step on every plank before I believe in it."), [
        repair(("Kmen v trase běhu", "A Fallen Tree on the Course"),
            ("Do trasy horského běhu se sesunul kmen a horský běh nemůže dál. Syn souseda na něj kouzlí od rána, ale kmen se jen pootočí a vrátí zpátky. Pomoz mu.",
             "A tree has slid onto the course and the mountain run cannot go on. The neighbour's son has been casting since morning, but the trunk only turns a little and rolls back. Help him."),
            by=person("Sousedův Mikuláš", "Nicholas next door", "npc_villager"), obstacle="log", prompt=("Opravit Mikulášovo kouzlo", "Fix Nicholas's spell")),
        delivery(("Zpráva pro trenérku", "Word for the Coach"),
            ("Silvie čeká na zprávu, jestli je trasa pro horský běh zase volná. Řekni jí, že je. Já si zatím sednu, už toho chození mám za dnešek dost.",
             "Sylvie is waiting to hear if the mountain course is clear again. Tell her it is. I'll sit down for a bit. I've done enough walking for one day."),
            to=person("Trenérka Silvie", "Coach Sylvie", "npc_ada"), prompt=("Předat vzkaz", "Hand over the note"),
            found=("Silvie: Trasa je volná? Výborně. Já si ji s tímhle kolenem nezkusím, ale ty ji proběhneš dvakrát.",
                   "Sylvie: The course is clear? Splendid. I can't try it with this knee, but you can run it twice.")),
    ])
