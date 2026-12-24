"""Putovní divadlo Jiskra, oblast 14: Soud. Soudí se, komu patří hra, kterou napsali dva a hrálo deset."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r14_main", ("Přelíčení o jedné hře", "The Trial of a Play"),
        ("Echo si vzpomněla na jméno Ignác Opona a Ignác se přihlásil k soudu dřív než my: tvrdí, že hra je jeho. Soudkyně Lex rozhoduje, co se stane, když se něco pokazí, "
         "a dobře napsaný program špatný vstup odmítne, aniž by spadl. Pomoz soudu, než přijde řada na náš spis.",
         "Echo remembered the name Ignác Curtain and Ignác brought the case to court before we could: he says the play is his. Judge Lex decides what happens when things go wrong, "
         "and a good program does not fall over on bad input but turns it away. Help the court before our file comes up."))

    js.chain(14, SEPTAL, ("Přísahal jsem, že budu mluvit nahlas. Je to nepříjemné, slyším se.", "I swore to speak up. It is unpleasant, I can hear myself."), [
        gather(("Staré plakáty jako důkaz", "Old Posters as Evidence"),
            ("Soud chce vědět, kdo hru napsal. Na starých plakátech stojí jména herců, ale autora nikde. Posbírej je u polí, kam je odnesl vítr, ať je můžu ukázat soudkyni.",
             "The court wants to know who wrote the play. The old posters name the actors, but there's no author. Gather them by the fields where the wind blew them so I can show the judge."),
            ("Čtyři plakáty, deset herců a žádný autor. Na tom nejstarším je pod jmény ustřižený kraj a na něm půlka slova: a napsal ho Ig…",
             "Four posters, ten players and no author. The oldest has a torn edge below the names with half a word on it: and written by Ig…"),
            object="find_papers", prompt=("Sebrat plakát", "Pick up the poster"), notes=[
                ("Plakát první sezony: Hraje Bára, Kašpar, Vendelín a sedm dalších.", "First season poster: Barbara, Kaspar, Wendel and seven others."),
                ("Plakát ze zimy: stejná jména a připsáno tužkou: moc dlouhý dialog.", "Winter poster: the same names and pencilled below: dialogue too long."),
                ("Plakát z jarmarku: jméno Ignác tu někdo začal psát a přeškrtl.", "Fair poster: somebody started writing Ignác and crossed it out."),
                ("Nejstarší plakát: pod jmény je ustřižený kraj a půlka slova.", "Oldest poster: under the names a torn edge and half a word.")],
            goal=("Plakáty odnesené větrem", "Windblown posters")),
        riddle(("Šeptalovo svědectví", "Whisper's Testimony"),
            ("Šeptal si sepsal, co řekne soudu, jako program, aby se nezakoktal. Advokát ale tvrdí, že mu vyjde něco jiného. Poraď mu, ať se před soudkyní nezakašle.",
             "Whisper has written his testimony as a program so he will not stammer. The advocate claims it prints something else. Tell him, so he does not cough before the judge."),
            by=SEPTAL,
            question=("Zašeptám to soudkyni. Co z programu vyjde?", "I shall whisper it to the judge. What does the program give?"),
            code="""
class SpisChyba extends Error {}
let r = "";
try { throw new SpisChyba("bez autora"); }
catch (e) {
    if (e instanceof SpisChyba) r = `zamítnuto ${e.message}`;
} finally { r += " hotovo"; }
console.log(r);
""",
            answers=["zamítnuto bez autora hotovo", "zamítnuto bez autora", "bez autora hotovo", "hotovo"],
            hint=("Zjisti, co se přiřadí po zachycení vlastní chyby, a nezapomeň na blok, který běží vždycky.", "See what gets assigned once the custom error is caught, and do not forget the block that always runs."),
            why=("Ano. Vlastní chyba se pozná podle třídy, zpráva se dosadí a finally vždycky připíše své hotovo.", "Yes. The custom error is recognised by its class, the message is put in and finally always adds its hotovo."),
            thanks=("Zamítnuto bez autora, hotovo. Tak zněl i můj sen o premiéře, když mi vypadl hlas.", "Rejected without author, done. My dream of the premiere sounded the same when my voice gave out.")),
        defend(("Spis pod ochranou", "Guard the File"),
            ("Skřeti, co prý pracují pro režiséra, chtějí spis s plakáty spálit dřív, než soudkyně domluví. Mám trému a neumím křičet. Ubraň čtecí pult s důkazy.",
             "The goblins are said to work for the director. They want to burn the posters before the judge finishes speaking. I'm too nervous to shout. Guard the evidence on the lectern."),
            ("Soudkyně Lex rozhodla: hra patří tomu, kdo ji dohraje. Ignác odešel beze slova a Bára za ním běžela, no, ne dost rychle. Musíme napsat konec dřív než on.",
             "Judge Lex has ruled: the play belongs to whoever plays it to the end. Ignác left without a word and Barbara ran after him, well, not fast enough. We must write the ending before he does."),
            object="event_lectern", prompt=("Zavřít spis a bránit pult", "Close the file and defend the lectern"),
            waves=[("goblin", 3), ("bandit", 2), ("goblin", 4)], goal=("Pult se soudním spisem", "Lectern with the court papers")),
    ], guild=True)

    js.chain(14, person("Vrátný soudu Leopold Závada", "Leopold Snag the Porter", "npc_guard"),
        ("Na jméno se ptám dvakrát. Poprvé obvykle lžou.", "I ask a name twice. The first time people usually lie."), [
        repair(("Trám na cestě k přelíčení", "A Beam on the Way to Court"),
            ("Přes dlažbu leží spadlý trám a lidé se nedostanou k přelíčení. Kolega zkouší kouzlo, ale zadrhne se mu v půli věty. Opravíš mu ho?",
             "A fallen beam lies across the paving and people can't get to the hearing. My colleague is trying a spell, but it gets stuck halfway through the line. Can you fix it?"),
            by=person("Kolega Vilík", "Willie the Colleague", "npc_villager"), obstacle="log", prompt=("Opravit Vilíkovo kouzlo", "Fix Willie's spell")),
        delivery(("Jméno do seznamu", "A Name for the List"),
            ("Sestřenice stojí s ranečkem a nemůže dál, dokud nedostanu její jméno. Mluvit o něm nechce. Na plakátu už jí je jednou někdo přepsal. Dones jí cedulku, ať ho napíše sama.",
             "My cousin is waiting with her bundle and can't go on until I have her name. She won't say it. Somebody already changed it on a poster once. Take her a slip so she can write it herself."),
            to=person("Sestřenice Róza", "Rose the Cousin", "npc_villager"), prompt=("Předat cedulku", "Hand over the slip"),
            found=("Róza: Cedulka! Napíšu tam své jméno velkými písmeny, ať ho nikdo neukradne podruhé.", "Rose: A slip! I shall write my name in big letters so nobody steals it twice.")),
    ])

    js.chain(14, person("Kreslířka Antonie Uhlíková", "Antonia Charcoal the Court Artist", "npc_ada"),
        ("Kreslím všechny, i židle. Židle drží nejlépe.", "I draw everyone, chairs included. Chairs sit still best."), [
        gather(("Kreslířčina zatoulaná krabička", "The Court Artist's Mislaid Kit"),
            ("Když jsem šla kreslit k soudu, někdo mi kopl do krabičky. Uhlíky i náčiní se rozletěly mezi stromy. Posbírej je, ať můžu nakreslit člověka, který se při výslechu ani nehne.",
             "On my way to sketch at court, someone kicked my box. The charcoal and drawing tools scattered among the trees. Gather them so I can draw the one person who doesn't move a muscle under questioning."),
            ("Mám je. Teď ho nakreslím: smutný obličej a opona v ruce. Vypadá jako někdo, koho nikdo nepochválil.",
             "I have them. Now I shall draw him: a sad face and a curtain in his hand. He looks like someone nobody ever praised."),
            object="find_tools", prompt=("Sebrat kreslířské náčiní", "Pick up drawing supplies"), count=4, goal=("Kreslířské náčiní mezi stromy", "Drawing supplies among the trees")),
        scout(("Portrét, co mrká", "The Portrait That Blinks"),
            ("Nechala jsem u vody nedokončený portrét Báry. Když jsem se vrátila, měla na něm zavřené oči. To jsem nenakreslila. Podívej se, jestli mi tam někdo nechal i vzkaz.",
             "I left my unfinished portrait of Barbara by the water. When I came back, her eyes were shut. I didn't draw them that way. See whether someone left me a message as well."),
            ("Takže mi někdo do kresby připsal vzkaz. Chce mít Báru se zavřenýma očima? Má smůlu, já kreslím, co vidím.",
             "So someone wrote on my drawing. They want Barbara with her eyes shut? Tough luck. I draw what I see."),
            object="find_papers", prompt=("Prohlédnout portrét", "Look at the portrait"),
            found=("Na portrétu má Bára zavřené oči a v koutě stojí tenkou tužkou: nevšimla si.", "In the portrait Barbara has shut eyes, and in the corner in fine pencil: she never noticed."),
            goal=("Rozkreslený portrét", "Unfinished portrait")),
    ])

    js.chain(14, person("Vězeňský kuchař Bedřich Kaše", "Frederick Porridge the Gaol Cook", "npc_baker"),
        ("Solím od oka. Oko se někdy plete.", "I salt by eye. Sometimes the eye is wrong."), [
        hunt(("Brouci u várky kaše", "Beetles at the Porridge Pot"),
            ("Přinesl jsem kaši pro lidi od soudu a brouci do ní skáčou, kdykoli se nedívám. Ten hlavní nosí na krovkách vařečku jako odznak. Vyžeň je, než začnu vydávat porce.",
             "I brought porridge for the people at court and beetles jump in whenever I look away. The chief one wears a wooden spoon like a badge. Drive them off before I start serving."),
            ("Kaše je bez hmyzu a bez soli. Obojí se dá napravit.",
             "The porridge is free of insects and free of salt. Both can be put right."),
            enemy="bug", count=4, champion=("Vařečkový Kapitán", "Spoon Captain"), strength=3.0, object="barrel", goal=("Kaše pro svědky", "Porridge for the witnesses")),
        cache(("Spižní truhla s porcemi", "The Rations Chest"),
            ("Porce pro svědky mám v truhle a zámek chce počet zapsaný jako text. Někdo sem napsal mínus dvě porce a brouci mu fandí. Zažeň je a otevři ji.",
             "The witnesses' rations are in a chest and the lock wants the count typed as text. Somebody typed minus two portions and the beetles cheered. Chase them off and open it."),
            ("Porcí bude dost i pro toho největšího křiklouna od soudu. Nenechám nikoho sedět u výslechu o hladu.",
             "There's enough for even the loudest mouth at court. I won't have anyone go hungry while they're being questioned."),
            enemy="bug", guards=2, prompt=("Zapsat počet na zámek", "Enter the count on the lock"), goal=("Spižní truhla", "The rations chest"),
            own=task(("Dostaneš počet porcí jako text. Vrať ho jako číslo. Když text není číslo nebo je číslo záporné, vrať -1. Nula je v pořádku.",
                      "You get the number of portions as text. Return it as a number. If the text is not a number or the number is negative return -1. Zero is fine."),
                entry="porce",
                starter="function porce(text) {\n    const n = Number(text);\n    if (Number.isNaN(n)) { return -1; }\n    return n;\n}\n",
                solution="function porce(text) {\n    const n = Number(text);\n    if (Number.isNaN(n) || n < 0) { return -1; }\n    return n;\n}\n",
                tests=[show(["5"], 5), show(["-2"], -1), hide(["abc"], -1), hide(["0"], 0)])),
    ])

    js.chain(14, person("Opisovačka Agáta Kopie", "Agatha Duplicate the Copyist", "npc_teacher"),
        ("Opisuju i svůj podpis. Pro jistotu dvakrát.", "I copy even my own signature. Twice to be safe."), [
        riddle(("Kdy spis zůstane otevřený", "When the File Stays Open"),
            ("Pomocnice mi napsala program na uzavírání spisů a tvrdí, že spis se zavře, i když se cestou něco pokazí. Podívej se, než to uvidí soudkyně.",
             "My assistant wrote a program for closing files and claims the file is shut even if something goes wrong on the way. Check before the judge sees it."),
            by=person("Pomocnice Dana", "Dana the Assistant", "npc_villager"),
            question=("Co program vypíše o spisu?", "What does the program print about the file?"),
            code="""
let stav = "otevřen";
function cti() {
    try { throw new Error("škrt"); }
    finally { stav = "zavřen"; }
}
try { cti(); } catch (e) { stav += `, ${e.message}`; }
console.log(stav);
""",
            answers=["zavřen, škrt", "otevřen, škrt", "zavřen", "otevřen"],
            hint=("finally běží, než se chyba dostane ven z funkce, a teprve pak ji chytá volající.", "finally runs before the error leaves the function, and only then does the caller catch it."),
            why=("Ano. finally nejprve spis zavře a teprve potom chyba doputuje k catch, který připíše svou zprávu.", "Yes. finally shuts the file first and only then the error reaches the catch, which adds its message."),
            thanks=("Zavřen, škrt. Přesně tak to píšu do knih, zavřeno a škrt za tím.", "Closed, strike. Exactly how I enter it in the ledger, closed, and a strike after it.")),
        cache(("Skříňka se soudními pečetěmi", "The Court Seal Cabinet"),
            ("Pečetě mám zamčené ve skříňce a vlci se u ní tváří, že jsou advokáti. Bez pečeti není žádný opis platný. Zažeň je a otevři ji.",
             "The seals are locked in a cabinet and wolves beside it are pretending to be advocates. No copy is valid without a seal. Drive them off and open it."),
            ("Pečetě jsou celé. Jednu otisknu Echu na záda, ať se ví, že patří jen sama sobě.",
             "The seals are whole. I shall press one on Echo's back, to show she belongs to nobody but herself."),
            enemy="wolf", guards=2, goal=("Skříňka s pečetěmi", "The seal cabinet")),
    ])

    js.chain(14, person("Šatnář Vilibald Věšák", "Wilibald Peg the Cloakroom Man", "npc_elder"),
        ("Kabáty věším podle barvy. Černých mám nejvíc, a ty jsou nejhorší.", "I hang coats by colour. I have mostly black ones, the worst."), [
        repair(("Balvan na cestě k šatnáři", "A Boulder on the Cloakroom Porter's Route"),
            ("Balvan zatarasil cestu, kudy nosím kabáty. Vnuk ho chce odsunout kouzlem, jenže kouzlo ani nezačne. Pomůžeš mu, ať se nezdržím do konce přelíčení?",
             "A boulder blocked the path where I carry the coats. My grandson is trying to move it with a spell, but it won't even start. Can you help him before the hearing ends?"),
            by=person("Vnuk Kubík", "Jimmy the Grandson", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kubíkovo kouzlo", "Fix Jimmy's spell")),
        defend(("Kabáty a kulisy", "Coats and Scenery"),
            ("Na praporu u cesty visí kabát z plakátů, co tam někdo pověsil za límec. Kostlivci si ho chtějí obléct a pak budou tvrdit, že jsou autoři. Ubraň kabát, já najdu jeho majitele.",
             "Someone hung a coat made of posters by its collar from the roadside banner. Skeletons want to put it on and then they'll claim they wrote the play. Guard the coat while I find its owner."),
            ("Kabát visí, kde má. V jeho kapse jsem našel lístek: Kdybyste mě jednou pochválili, neukradl bych nic.",
             "The coat hangs where it belongs. In its pocket I found a note: If you had praised me once, I would have stolen nothing."),
            object="banner_2", prompt=("Bránit kabát z plakátů", "Guard the coat of posters"), waves=[("skeleton", 3), ("skeleton", 3), ("golem", 2)],
            goal=("Prapor s kabátem", "Banner with the coat")),
    ])
