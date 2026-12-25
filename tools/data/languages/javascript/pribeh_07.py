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
        ("Rytíř zesiluje zděděný úder násobkem, pancíř staví z plátů a třída Kopi přepisuje metodu sila. V editoru kouzel (F) zkus změnit násobek u super.rana(), počet plátů při tvorbě pancíře nebo třídu, ze které vznikne zbraň.",
         "The Knight multiplies an inherited blow, builds armour out of plates, and uses a spear class that overrides the sila method. In the spell editor (F), try changing the multiplier on super.rana(), the plate count passed to the armour constructor, or the class used to create the weapon."))

    js.chain(7, BARA, ("Vendelín říká, že tohle je lepší text, a já říkám, že… ne, počkej, já to řeknu pořádně potom!",
                       "Wendel says this is the better text and I say that… no, wait, I will say it properly later!"), [
        riddle(("Čí je to vlastně replika", "Whose Line Is It Anyway?"),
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
            ("Vendelín trucuje u zdi a my musíme zkoušet bez něj. Skřeti si myslí, že náš prapor je pozvánka. Postav se k němu a odežeň je, ať Vendelín slyší, o co přišel.",
             "Wendel is sulking by the wall and we have to rehearse without him. The goblins think our banner is an invitation. Stand by it and drive them off so Wendel can hear what he's missing."),
            ("Vendelín nás poslouchal! Nezatleskal, celou dobu svíral ten dopis. Viděla jsem, jak potom vstal a šel, no, ani nevím kam.",
             "Wendel was listening! He didn't clap. He held on to that letter the whole time. Afterwards he got up and went, well, I don't know where."),
            object="banner_1", prompt=("Zahrát fanfáru a bránit jeviště", "Sound the fanfare and hold the stage"),
            waves=[("goblin", 3), ("skeleton", 2), ("goblin", 3)], goal=("Jevištní prapor u hradeb", "Stage banner by the walls")),
    ], guild=True)

    js.chain(7, person("Erbovní malíř Kvido Erbovník", "Kvido Blazon the Herald Painter", "npc_teacher"),
        ("Lidi rozliším podle barvy štítu. Kdo nemá štít, pro mě neexistuje.", "I tell people apart by their shield colour. No shield, no existence, to me."), [
        gather(("Prapory, které změnily barvu", "Banners That Changed Colour"),
            ("Od včerejška mi vítr rve prapory a jeden po druhém mění barvu. Posbírej je u vody, ať zjistím, jaké rody na nich ještě poznám.",
             "Since yesterday the wind has been tearing down my banners and they've been changing colour one by one. Gather them by the water so I can see which families I still recognise."),
            ("Čtyři prapory a na každém pod novou barvou stará. Přemalovat erb umí kdejaký učeň, ale proč na ně někdo maluje oponu?",
             "Four banners, with the old colours showing beneath the new ones. Any apprentice can paint over a coat of arms, but why would someone paint a curtain on them?"),
            object="banner_0", prompt=("Sebrat prapor", "Pick up the banner"), count=4, goal=("Prapory u vody", "Banners by the water")),
        repair(("Kmen po opravě hradeb", "A Timber from the Wall Repairs"),
            ("Kmen z opravy hradeb spadl na dlažbu a vozík s barvami kolem něj neprojede. Synovec ho zkouší nadzvednout kouzlem, jenže se mu pokaždé zadrhne. Pomůžeš mu?",
             "A timber from the wall repairs fell across the paving and my paint cart can't get past. My nephew tries to lift it with a spell, but it sticks every time. Will you help him?"),
            by=person("Synovec Ctibor", "Ctibor the Nephew", "npc_villager"), obstacle="log", prompt=("Opravit Ctiborovo kouzlo", "Fix Ctibor's spell")),
    ])

    js.chain(7, person("Kuchařka Brigita Pánvičková", "Brigid Skillet the Cook", "npc_baker"),
        ("Ochutnávám vším stejnou lžící. Stejná lžíce, stejná pravda.", "I taste everything with the same spoon. Same spoon, same truth."), [
        hunt(("Broučí král na soudku", "The Beetle King on the Barrel"),
            ("Brouci mi vlezli do zásob a ten velký si u cesty sedí na soudku s medem jako král. Vyžeň ho, než si nasadí korunu z mých koblih.",
             "Beetles got into my supplies, and the big one is sitting on a barrel of honey by the path like a king. Drive him off before he crowns himself with my doughnuts."),
            ("Král abdikoval a koblihy jsou zachráněné. Jednu dostane Vendelín, ať mu to v hlavě posedí.",
             "The king has abdicated and the doughnuts are saved. One goes to Wendel to settle his head."),
            enemy="bug", count=4, champion=("Koblihový Král", "Doughnut King"), strength=2.4, object="barrel", goal=("Soudek s medovou zásobou", "Barrel of honey")),
        delivery(("Koblihy pro zkoušku", "Doughnuts for Rehearsal"),
            ("Principálka běhá tak rychle, že nestíhá jíst. Doneseš jí koblihy? Když jí je dáš rovnou do ruky, sní je za pochodu.",
             "The manager runs about so fast she never stops to eat. Will you take her some doughnuts? Put them straight into her hand and she'll eat them on the move."),
            to=person("Principálka na nádvoří", "Barbara in the Courtyard", "npc_merchant"), prompt=("Předat koblihy", "Hand over the doughnuts"),
            found=("Bára: Koblihy! Děkuju. Dneska jsem měla akorát seznam věcí, co musím stihnout, a ten se špatně kouše.", "Barbara: Doughnuts! Thank you. All I've had today is a list of things to do, and that's rather hard to chew.")),
    ])

    js.chain(7, person("Sokolník Hanuš Křídlo", "Hanus Wing the Falconer", "npc_guard"),
        ("Sokol ví všechno. Řekne mi to, až bude mít hlad.", "My falcon knows everything. It tells me when it gets hungry."), [
        scout(("Sokolí hnízdo s lístky", "A Nest Full of Slips"),
            ("Sokol mi nosí papírky místo myší a začínáme z toho být nervózní oba. Podívej se do hnízda mezi stromy a zkus zjistit, kde je sbírá.",
             "My falcon brings back scraps of paper instead of mice. It's starting to worry us both. Look in his nest among the trees and see if you can tell where he finds them."),
            ("Režijní lístky! Sokol myslel, že jsou to myši. Podle nadpisu někdo píše další dějství pro Věž. Tam se po něm poptáme.",
             "Stage directions! My falcon thought they were mice. Judging by the heading, someone's writing the next act for the Tower. That's where we'll ask about them."),
            object="event_nest", prompt=("Prohlédnout sokolí hnízdo", "Examine the falcon's nest"),
            found=("V hnízdě leží trs lístků a na nejnovějším je nadpis: Věž, druhé jednání.", "A clump of slips lies in the nest, and the newest is headed: Tower, Act Two."),
            goal=("Sokolí hnízdo mezi stromy", "Falcon's nest among the trees")),
        defend(("Sokolovo světlo v mokřadu", "The Falcon's Light in the Marsh"),
            ("Vlci se motají kolem lampy, podle které se můj sokol vrací. Ubraň ji, ať ho ve tmě nic nepřekvapí. Stačí, že mi přestal nosit myši.",
             "Wolves are circling the lamp my falcon follows home. Guard it so nothing takes him by surprise in the dark. It's bad enough that he's stopped bringing me mice."),
            ("Lampa vydržela a sokol mi sedí na rameni, jako by nic. Slíbil, že o mně nebude mluvit. Nevěřím mu.",
             "The lamp held and the falcon is on my shoulder as if nothing happened. He promised he wouldn't talk about me. I don't believe him."),
            object="event_lantern", prompt=("Hlídat sokolovu lampu", "Guard the falcon's lamp"),
            waves=[("wolf", 2), ("wolf", 3)], goal=("Sokolova lampa", "Falcon's lamp")),
    ])

    js.chain(7, person("Štolba Vincek Podkova", "Vincek Shoe the Stable Master", "npc_knight"),
        ("Koním se dívám do zubů a lidem na podkovy.", "I look horses in the mouth and people in the boots."), [
        repair(("Vůz se zlomenou osou", "The Cart with a Broken Axle"),
            ("Voze s kulisami praskla osa a nedá se kolem něj projet. Učeň na něj zkouší kouzlo, ale vůz se ani nehne. Spravíš mu ho?",
             "The scenery cart broke an axle and nobody can get past it. My apprentice is trying a spell, but the cart won't budge. Will you fix it for him?"),
            by=person("Učeň Jeník", "Jenik the Stable Lad", "npc_villager"), obstacle="cart", prompt=("Opravit Jeníkovo kouzlo", "Fix Jenik's spell")),
        cache(("Bedna s ovsem", "The Oat Bin"),
            ("Oves mám v bedně se zámkem, který se ptá na dávku podle věku koně. Skřeti si na ni sedli a krmí se. Zažeň je a spočítej dávku.",
             "My oats are in a bin with a lock that asks for a ration by the horse's age. Goblins are sitting on it and feeding themselves. Drive them off and work out the ration."),
            ("Kůň má oves a já mám klid. Tedy dokud si nepřijde pro druhou dávku.",
             "The horse has his oats and I have some peace. At least until he comes back for seconds."),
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
        gather(("Rozfoukaná tkanina na oponu", "Windblown Cloth for the Curtain"),
            ("Tkám gobelín na divadelní oponu a skřeti mi roztahali hotové kusy po lese. Posbírej je, ať mi z draka nevyjde kachna.",
             "I'm weaving a tapestry for the theatre curtain and goblins dragged the finished pieces off into the woods. Gather them so my dragon doesn't end up looking like a duck."),
            ("Drak bude drak. A zamotala se mi do něj tenoučká nit, co nikdo nepřivázal. Takové u nás netkáme.",
             "The dragon will be a dragon. And a hair-thin thread nobody tied got caught in it. We weave nothing of that kind here."),
            object="find_cloth", prompt=("Sebrat kus tkaniny", "Pick up a piece of cloth"), count=5, goal=("Tkanina v lese", "Cloth in the woods")),
        riddle(("Jméno na tapiserii", "The Name on the Tapestry"),
            ("Dcera chtěla na gobelín vyšít krále a pro legraci napsala program, co má král o sobě říct. Jenže kopie krále se tváří jako jiný. Zkontroluj, než to vyšiju.",
             "My daughter wanted to stitch a king on the tapestry and wrote a program for fun saying what the king says about himself. Only the copy of the king acts like someone else. Check before I stitch it."),
            by=person("Dcera Terezka", "Tess the Daughter", "npc_villager"),
            question=("Co kopie vypíše, když se představí?", "What does the copy print when it introduces itself?"),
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
