"""Putovní divadlo Jiskra, oblast 7: Citadela. Soubor se pohádá, protože nová hra od režiséra zní lépe."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")
SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r7_main", ("Generálka před kastelánkou", "Dress Rehearsal for the Castellan"),
        ("Echo dostala lístek o hádce a v Citadele Tříd se začíná plnit. Kastelánka Ilsa tě naučí stavět třídy a pomoc potřebují i obyvatelé hradu. "
         "Rytíř Dědičnosti v trůnním sále zdědil kouzla po předcích a přepsal si je po svém, stejně jako někdo přepisuje nás.",
         "Echo got a slip about a quarrel, and at the Citadel of Classes it starts coming true. Castellan Ilsa teaches you to build classes and the castle folk need help too. "
         "In the throne room the Knight of Inheritance has inherited his ancestors' spells and rewritten them his own way, just as somebody is rewriting us."))
    js.main("r7_boss", ("Rytíř, který si přepisuje rodinu", "The Knight Who Rewrites His Family"),
        ("Rytíř útočí zděděnými kouzly: úderem přes odkaz na předka, pancířem z konstruktoru a ranou, kterou po předkovi přepsal. "
         "Rozbij je (F): osekej objekt jen na předka, postav pancíř jinak už při vzniku, nebo změň přepsanou metodu.",
         "The Knight attacks with inherited spells: a blow through a reference to his ancestor, armour from a constructor and a strike he has overridden. "
         "Break them (F): slice the object down to its ancestor, build the armour differently when it is made, or change the overriding method."))

    js.chain(7, BARA, ("Vendelín říká, že tohle je lepší text, a já říkám, že… ne, počkej, já to řeknu pořádně potom!",
                       "Wendel says this is the better text and I say that… no, wait, I will say it properly later!"), [
        riddle(("Čí repliku to vlastně je", "Whose Line Is It Anyway"),
            ("Vendelín se hádá, že jeho role v nové hře říká víc než v naší. Šeptal mi to přepsal na třídy, ať to jednou provždy rozsoudíme. Podívej se na to, já mezitím, no, běžím za kastelánkou.",
             "Wendel argues that his part says more in the new play than in ours. Whisper has set it out as classes so we can settle it once and for all. Look it over while I, well, run to the castellan."),
            by=SEPTAL,
            question=("Šeptám to jen tobě. Co Vendelín řekne?", "I whisper it to you alone. What will Wendel say?"),
            code="""
class Herec {
    rikej() { return "Ano"; }
}
class Silak extends Herec {
    rikej() { return `${super.rikej()}, pane`; }
}
console.log(new Silak().rikej());
""",
            answers=["Ano, pane", "Ano", "pane", "undefined, pane"],
            hint=("Zjisti, co vrátí metoda předka, a teprve pak k tomu přidej slova potomka.", "Find what the parent method returns first, then add the child's words to it."),
            why=("Ano. Slovo super zavolá metodu předka a potomek k jejímu výsledku přidá své.", "Yes. super calls the parent method and the child adds its own words to the result."),
            thanks=("Ano, pane. Takhle to Vendelín neumí ani ve snu, a to prý spí s režisérovým dopisem.", "Yes, sir. Wendel could not manage it even in his sleep, and they say he sleeps with the director's letter.")),
        cache(("Truhla s kostýmy, zamčená ve vzteku", "The Costume Chest Locked in Anger"),
            ("Vendelín zamkl truhlu s kostýmy a klíč hodil do příkopu. Na truhle teď spí kostlivci, protože si myslí, že je to rakev. Otevři ji, jinak budeme hrát, no, v čem jsme přišli.",
             "Wendel locked the costume chest and threw the key into the moat. Skeletons are now asleep on it, taking it for a coffin. Open it or we shall play in, well, whatever we arrived in."),
            ("Pláště jsou celé. Ale v kapse Vendelínova pláště ležel dopis. Kdo s autorem půjde, ten prý už nikdy nebude ve tmě.",
             "The cloaks are whole. But in the pocket of Wendel's cloak lay a letter. Whoever follows its writer, it says, will never be in the dark again."),
            enemy="skeleton", guards=3, found=("Na dopise je voskem otisknutá opona a jediná věta: Lampa bude svítit pořád.", "The letter carries a curtain pressed in wax and one sentence: The lamp will always burn."),
            goal=("Kostýmní truhla", "The costume chest")),
        defend(("Zkouška bez siláka", "A Rehearsal without the Strongman"),
            ("Vendelín trucuje za stěnou a my musíme zkoušet bez něj. Skřeti z hradního příkopu si myslí, že představení je jejich. Postav se před jeviště, ať Vendelín slyší, co mu uteklo.",
             "Wendel sulks behind the wall and we must rehearse without him. Goblins from the moat think the show is theirs. Stand before the stage so Wendel can hear what he is missing."),
            ("Potlesk ze stěny! Tleskal jednou rukou, druhou držel dopis. To je, no, začátek.",
             "Applause from the wall! He clapped with one hand, the other holding the letter. That is, well, a beginning."),
            object="banner_1", prompt=("Zahrát fanfáru a bránit jeviště", "Sound the fanfare and hold the stage"),
            waves=[("goblin", 3), ("skeleton", 2), ("goblin", 3)], goal=("Jeviště na nádvoří", "The stage in the courtyard")),
    ], guild=True)

    js.chain(7, person("Erbovní malíř Kvido Erbovník", "Kvido Blazon the Herald Painter", "npc_teacher"),
        ("Lidi rozliším podle barvy štítu. Kdo nemá štít, pro mě neexistuje.", "I tell people apart by their shield colour. No shield, no existence, to me."), [
        gather(("Štíty, co spadly ze zdi", "Shields Fallen from the Wall"),
            ("Od včerejška mi padají štíty ze zdi a jeden po druhém si mění barvu, jako by je někdo přebarvoval. Posbírej je, ať vím, které rodiny se mi rozpadají.",
             "Since yesterday the shields keep falling off the wall and one after another they change colour, as though someone were repainting them. Gather them so I can see which families are coming apart."),
            ("Čtyři štíty, a na každém pod novou barvou stará. Že to někdo přemaluje, je mi jasné, jen nevím, kdo maluje oponu místo erbu.",
             "Four shields, each with the old colour under the new. That somebody is repainting is clear, only I do not know who paints curtains instead of coats of arms."),
            object="banner_0", prompt=("Sebrat štít", "Pick up the shield"), count=4, goal=("Štíty pod hradbami", "Shields beneath the wall")),
        repair(("Kmen před bránou erbovny", "The Trunk before the Armoury Door"),
            ("Kmen z opravy hradeb zablokoval dveře do mé dílny. Synovec se ho snaží zvednout kouzlem, ale kouzlo mu pokaždé zůstane stát v půli cesty. Pomůžeš mu?",
             "A beam from the wall repairs has jammed the door of my workshop. My nephew tries to lift it with a spell, but the spell stops halfway every time. Will you help him?"),
            by=person("Synovec Ctibor", "Ctibor the Nephew", "npc_villager"), obstacle="log", prompt=("Opravit Ctiborovo kouzlo", "Fix Ctibor's spell")),
    ])

    js.chain(7, person("Kuchařka Brigita Pánvičková", "Brigid Skillet the Cook", "npc_baker"),
        ("Ochutnávám vším stejnou lžící. Stejná lžíce, stejná pravda.", "I taste everything with the same spoon. Same spoon, same truth."), [
        hunt(("Brouci ve spíži", "Beetles in the Larder"),
            ("Brouci mi přes noc vyžrali spíž a ten velký si sedí na soudku s medem jako král. Jestli ho nevyženeš, bude zkoušet korunu z mých koblih.",
             "Beetles have emptied my larder overnight and a big one sits on the honey keg like a king. If you do not drive him out, he will try on a crown of my doughnuts."),
            ("Král abdikoval a koblihy jsou zachráněné. Jednu dostane Vendelín, ať mu to v hlavě posedí.",
             "The king has abdicated and the doughnuts are saved. One goes to Wendel to settle his head."),
            enemy="bug", count=4, champion=("Koblihový Král", "Doughnut King"), strength=2.4, object="barrel", goal=("Spíž pod věží", "The larder under the tower")),
        delivery(("Koblihy pro zkoušku", "Doughnuts for Rehearsal"),
            ("Principálka běhá tak rychle, že nestíhá jíst. Doneseš jí koblihy na nádvoří? Když jí je dáš do ruky, sní je cestou.",
             "The manager rushes so fast she has no time to eat. Will you take her doughnuts to the courtyard? Put them in her hand and she will eat them on the run."),
            to=person("Principálka na nádvoří", "Barbara in the Courtyard", "npc_merchant"), prompt=("Předat koblihy", "Hand over the doughnuts"),
            found=("Bára: Koblihy! Děkuju, dneska jsem ještě nic neměla, tedy kromě té hádky, a ta mi, no… chutnala hořce.", "Barbara: Doughnuts! Thank you, I have had nothing today, except that quarrel, and it… tasted bitter.")),
    ])

    js.chain(7, person("Sokolník Hanuš Křídlo", "Hanus Wing the Falconer", "npc_guard"),
        ("Sokol ví všechno. Řekne mi to, až bude mít hlad.", "My falcon knows everything. It tells me when it gets hungry."), [
        scout(("Sokolí hnízdo s lístky", "A Nest Full of Slips"),
            ("Sokol nosí z věže papírky místo myší a je z toho nervózní, já taky. Podívej se do jeho hnízda na hradbě a zjisti, kde je sbírá.",
             "My falcon brings slips of paper from the tower instead of mice, and he is nervous about it and so am I. Look into his nest on the wall and find out where he gets them."),
            ("Lístky z režiséra! Sokol myslel, že jsou to myši. Takže ten někdo píše nahoře, ve Věži, a posílá to dolů po větru.",
             "Slips from the director! The falcon thought they were mice. So that somebody writes up there in the Tower and sends it down on the wind."),
            object="event_nest", prompt=("Prohlédnout sokolí hnízdo", "Examine the falcon's nest"),
            found=("V hnízdě leží trs lístků a na nejnovějším je nadpis: Věž, druhé jednání.", "A clump of slips lies in the nest, and the newest is headed: Tower, Act Two."),
            goal=("Hnízdo na hradbě", "The nest on the wall")),
        defend(("Holubi a jeden sokol", "Doves and a Falcon"),
            ("Vlci z podhradí zase táhnou k voliéře a sokol je na půlce cesty. Ubraň voliéru, než ti dravci začnou přiznávat, co viděli, a budou mluvit o mně.",
             "The wolves below the castle are making for the aviary again and the falcon is halfway there. Hold the aviary before the birds start telling what they saw and talk about me."),
            ("Voliéra stojí a sokol sedí na rameni, jako by nic. Slíbil, že o mně nebude mluvit. Nevěřím mu.",
             "The aviary stands and the falcon sits on my shoulder as though nothing happened. He promised not to talk about me. I do not believe him."),
            object="event_lantern", prompt=("Zapálit lampu a bránit voliéru", "Light the lamp and guard the aviary"),
            waves=[("wolf", 2), ("wolf", 3)], goal=("Voliéra pod hradbami", "The aviary below the wall")),
    ])

    js.chain(7, person("Štolba Vincek Podkova", "Vincek Shoe the Stable Master", "npc_knight"),
        ("Koním se dívám do zubů a lidem na podkovy.", "I look horses in the mouth and people in the boots."), [
        repair(("Vůz v bráně stáje", "The Cart in the Stable Gate"),
            ("Kolovrátek od vozu s kulisami praskl a celý vůz stojí v bráně stáje. Učeň na něj zkouší kouzlo, ale nic se ani nehne. Spravíš mu to?",
             "The scenery cart's winch broke and the whole cart is wedged in the stable gate. My lad tries a spell on it, but nothing so much as stirs. Will you fix it?"),
            by=person("Učeň Jeník", "Jenik the Stable Lad", "npc_villager"), obstacle="cart", prompt=("Opravit Jeníkovo kouzlo", "Fix Jenik's spell")),
        cache(("Bedna s ovsem", "The Oat Bin"),
            ("Oves mám v bedně se zámkem, který se ptá na dávku podle věku koně. Skřeti si na ni sedli a krmí se. Zažeň je a spočítej dávku.",
             "My oats are in a bin with a lock that asks for a ration by the horse's age. Goblins are sitting on it and feeding themselves. Drive them off and work out the ration."),
            ("Kůň je spokojený, já taky. Vendelínovi jsem přihodil otep sena, ať má na čem trucovat.",
             "The horse is content and so am I. I threw in a bale for Wendel so he has something to sulk on."),
            enemy="goblin", guards=2, prompt=("Spočítat dávku na zámku", "Work out the ration on the lock"), goal=("Bedna s ovsem", "The oat bin"),
            own=task(("Vrať denní dávku ovsa koně podle věku. Mladší než 3 roky dostane 2 měřice, ostatní 5.",
                      "Return a horse's daily oat ration by age. Younger than 3 years gets 2 measures, others get 5."),
                entry="davka",
                starter="class Kun {\n    constructor(vek) {\n        this.vek = vek;\n    }\n    davka() {\n        return vek < 3 ? 2 : 5;\n    }\n}\nfunction davka(vek) {\n    return new Kun(vek).davka();\n}\n",
                solution="class Kun {\n    constructor(vek) {\n        this.vek = vek;\n    }\n    davka() {\n        return this.vek < 3 ? 2 : 5;\n    }\n}\nfunction davka(vek) {\n    return new Kun(vek).davka();\n}\n",
                tests=[show([2], 2), show([7], 5), hide([3], 5), hide([1], 2)])),
    ])

    js.chain(7, person("Tkadlena Dobroslava Útková", "Dobroslava Weft the Weaver", "npc_ada"),
        ("Zpívám si u stavu. Jakmile ztichnu, spadne vzor.", "I sing at the loom. The moment I stop, the pattern falls apart."), [
        gather(("Rozházené cívky z gobelínu", "Threads of the Tapestry"),
            ("Tkám hradní gobelín pro divadelní oponu a skřeti mi rozházeli klubíčka. Posbírej je, ať mi z draka nevyjde kachna.",
             "I am weaving a castle tapestry for the theatre's curtain and goblins have scattered my balls of thread. Gather them before my dragon comes out as a duck."),
            ("Drak bude drak. A zamotala se mi do něj tenoučká nit, co nikdo nepřivázal. Takové u nás netkáme.",
             "The dragon will be a dragon. And a hair-thin thread nobody tied got caught in it. We weave nothing of that kind here."),
            object="crate", prompt=("Sebrat klubíčko", "Pick up the ball of thread"), count=5, goal=("Klubíčka po chodbě", "Balls of thread in the hall")),
        riddle(("Jméno na tapiserii", "The Name on the Tapestry"),
            ("Dcera chtěla na gobelín vyšít krále a pro legraci napsala program, co má král o sobě říct. Jenže kopie krále se tváří jako jiný. Zkontroluj, než to vyšiju.",
             "My daughter wanted to stitch a king on the tapestry and wrote a program for fun saying what the king says about himself. Only the copy of the king acts like someone else. Check before I stitch it."),
            by=person("Dcera Terezka", "Tess the Daughter", "npc_villager"),
            question=("Koho kopie vlastně představuje?", "Whom does the copy introduce?"),
            code="""
const kral = {
    jmeno: "Karel",
    pozdrav() { return `Jsem ${this.jmeno}`; }
};
const druhy = { ...kral, jmeno: "Jiří" };
console.log(druhy.pozdrav());
""",
            answers=["Jsem Jiří", "Jsem Karel", "Jsem undefined", "Jsem"],
            hint=("Podívej se, na který objekt ukazuje this, když metodu voláš přes kopii.", "See which object this points to when you call the method through the copy."),
            why=("Ano. this znamená objekt před tečkou, a to je kopie s novým jménem.", "Yes. this means the object before the dot, and that is the copy with the new name."),
            thanks=("Takže druhý král je Jiří. Vyšiju ho, ale s Karlovým nosem.", "So the second king is George. I shall stitch him with Karel's nose.")),
    ])
