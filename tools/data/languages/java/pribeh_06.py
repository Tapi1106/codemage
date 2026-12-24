"""Kávová kompanie, oblast 6: ztracená karavana, dvě mapy ukazují na jedno místo."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
FELIX = person("Mapař Felix Kompas", "Felix Compass the Mapmaker", "npc_teacher")


def fill(j):
    j.main("r6_main", ("Karavana nad propastí", "The Caravan above the Abyss"),
        ("Po pilinových pytlích v bažině přišla horší zpráva: karavana kompanie zmizela na římsách nad Propastí Ukazatelů. Strážkyně Vesna říká, že dole čeká Stín a kouzla, která ukazují na to, co už není. "
         "Nauč se ukazovat bezpečně a pomoz lidem z říms.",
         "After the sawdust sacks in the swamp came worse news: a company caravan vanished on the ledges above the Abyss of Pointers. Warden Vesna says the Shadow waits below, along with spells pointing at what is gone. "
         "Learn to point safely and help the ledge folk."))
    j.main("r6_boss", ("Stín na cestě karavan", "The Shadow on the Caravan Road"),
        ("Stín bere povozy, které se chtějí vrátit. Útočí ukazováním: ranou přes odkaz, celou řadou ran z paměti a úderem, který má jediného majitele. Stiskni F a kouzla rozbij: "
         "přesměruj odkaz, vyprázdni pole, nebo dej útok někomu jinému.",
         "The Shadow takes the carts that try to turn back. It attacks by pointing: a wound through a reference, a whole row of wounds from memory and a blow with a single owner. Press F and break the spells: "
         "redirect the reference, empty the array, or give the attack to someone else."))

    j.chain(6, FELIX, ("Na sever ukazuju palcem. Když se spletu, omluvím se oběma palci.", "I point north with my thumb. When wrong, I apologise with both."), [
        scout(("Stopa karavany", "The Caravan's Trail"),
            ("Pytle v bažině šly po mé druhé mapě a teď zmizela i karavana. Johana je na cestě ke mně. Jdi k rozštípenému praporu na římse, odtamtud karavana naposled zamávala.",
             "The swamp sacks followed my second map and now the caravan has vanished too. Joanna is on her way to me. Go to the torn banner on the ledge, the caravan last waved from there."),
            ("Stopy se rozdvojují a hned zase spojí. Dvě mapy, jedno místo. Já to nakreslil, a nevěděl jsem, že je to tatáž.",
             "The tracks fork and at once rejoin. Two maps, one place. I drew it and did not know it was the same one."),
            object="banner_0", prompt=("Prohlédnout stopy", "Study the tracks"),
            found=("Koleje se rozejdou a po třech krocích splynou. Kdo šel podle první mapy, i podle druhé skončil na téže římse.",
                   "The ruts part and merge again after three paces. Whoever followed either map ended on the same ledge."),
            goal=("Roztržený prapor", "The torn banner")),
        riddle(("Dvě jména pro jednu mapu", "Two Names for One Map"),
            ("Kopista Matyáš mi kopíroval mapy a tvrdí, že má dvě. Poslechni si, co udělal s druhou. Ať to víme, než ji pošleme dalším povozům.",
             "Matthias the copyist copied my maps and claims he has two. Hear what he did with the second before we send it to more carts."),
            by=person("Kopista Matyáš", "Matthias the Copyist", "npc_messenger"),
            question=("Matyáš dal druhému jménu tutéž mapu a přepsal jednu hodnotu. Co se vypíše?", "Matthias gave the second name the same map and changed one value. What is printed?"),
            code="""
void main() {
    int[] prvni = {3, 5};
    int[] druha = prvni;
    druha[0] = 9;
    IO.println(prvni[0] + " " + druha[0]);
}
""",
            answers=["9 9", "3 9", "3 3", "9 3"],
            hint=("Přiřazení pole nedělá kopii. Kolik polí tu doopravdy je?", "Assigning an array makes no copy. How many arrays are there really?"),
            why=("Přesně. Obě jména drží stejnou mapu, takže změna je vidět z obou.", "Exactly. Both names hold the same map, so the change shows from both."),
            thanks=("Takže jsme měli jednu mapu ve dvou kapsách. Udělám pořádnou kopii.", "So we had one map in two pockets. I will make a proper copy.")),
        gather(("Roztroušený náklad", "The Strewn Cargo"),
            ("Z karavany zbyly stopy po římse, pytle, lahve a jeden klobouk. Posbírej, co je na nich, ať víme, co se s lidmi stalo.",
             "Traces of the caravan lie along the ledge, sacks, flasks and one hat. Gather what they tell us about the people."),
            ("Vozkové jsou v pořádku a spí v jeskyni. Dostali zadarmo hrnek, a teď netuší, jaký byl včerejšek. To mi nedá spát.",
             "The drivers are well and asleep in a cave. They got a free mug and now have no notion what yesterday was. That keeps me awake."),
            object="crate", prompt=("Zvednout věc z karavany", "Pick up caravan gear"), notes=[
                ("Prázdný hrnek s nakreslenou rukou.", "An empty mug painted with a hand."),
                ("Lístek: Zdarma pro unavené vozky.", "A slip: Free for weary drivers."),
                ("Johanin klobouk tu není. Kapitánka karavanu nevedla.", "Joanna's hat is not here. The captain did not lead this one.")],
            goal=("Římsa s nákladem", "The ledge of cargo")),
    ], guild=True)

    j.chain(6, person("Kartografka Eleonora Azimut", "Eleanor Azimuth the Surveyor", "npc_ada"),
        ("Měřím dvakrát a kreslím jednou. Jednou jsem kreslila dvakrát, vyšly dvě Prahy.", "I measure twice and draw once. I once drew twice and got two capitals."), [
        repair(("Balvan na římse", "The Boulder on the Ledge"),
            ("Na úzké římse leží balvan a kompanie nemůže k táboru. Pomocník na něj čaruje a kámen se jen třese. Zkus mu pomoct.",
             "A boulder sits on the narrow ledge and the company cannot reach the camp. My helper casts at it and the stone only trembles. Lend him a hand."),
            by=person("Pomocník Radovan", "Roland the Helper", "npc_villager"), obstacle="rock_big", prompt=("Opravit Radovanovo kouzlo", "Fix Roland's spell")),
        cache(("Mapová tubus", "The Map Tube"),
            ("Tubus s původními mapami zůstal v bedně u propasti a usadili se u něj pavoučí kostlivci. Zámek prolom, ať máme pravý originál.",
             "A tube with the original maps is in a box by the abyss and bony creatures have settled near. Break the lock so we have a true original."),
            ("Originál! Teď se dá zjistit, která mapa byla kopie a která jen druhé jméno téže věci.",
             "The original! Now we can tell which map was a copy and which merely a second name for the same thing."),
            enemy="skeleton", guards=3,
            own=task(("Vrať cíl cesty. Když je mapa prázdná (null), vrať „neznámo“.",
                      "Return the destination. If the map is null, return \"neznámo\"."),
                     entry="cil", starter="String cil(String mapa) {\n    return mapa;\n}\n",
                     solution="String cil(String mapa) {\n    return mapa == null ? \"neznámo\" : mapa;\n}\n",
                     tests=[show(["sever"], "sever"), show([None], "neznámo"), hide(["most"], "most")]),
            goal=("Bedna s mapami", "The map box")),
    ])

    j.chain(6, person("Horolezkyně Olina Lanová", "Olina Rope the Climber", "npc_guard"),
        ("Lano kontroluju i ve spaní. Manžel to snáší špatně.", "I check my rope even asleep. My husband takes it badly."), [
        delivery(("Voda pro vozky", "Water for the Drivers"),
            ("Vozkové v jeskyni mají žízeň a jen kávu pít nesmí, dokud si nevzpomenou. Vezmi jim džbán vody na horní římse.",
             "The drivers in the cave are thirsty and must not drink coffee until their memory returns. Take them a jug of water on the upper ledge."),
            to=person("Vozka Kliment", "Clement the Driver", "npc_merchant"), prompt=("Podat džbán", "Hand over the jug"),
            found=("Kliment: Voda! Teď si vybavuju, že jsme zastavili u stánku s rukou. Pak je bílo.", "Clement: Water! Now I recall we stopped by a stall with a hand. Then it goes white.")),
        hunt(("Skřeti na laně", "Goblins on the Rope"),
            ("Skřeti si berou moje lana na houpačky a moje horolezecké háky na vidličky. Zažeň je, než spadnou i s nimi.",
             "Goblins take my ropes for swings and my pitons for forks. Chase them off before they fall, ropes and all."),
            ("Lana jsou moje. Jedno je okousané, ale drží, zkusila jsem ho na sobě.",
             "The ropes are mine again. One is nibbled but holds, I tried it on myself."),
            enemy="goblin", count=4, champion=("Houpavý Kaz", "Swingy Kaz"), strength=2.2, goal=("Skřetí houpačka", "The goblin swing")),
    ])

    j.chain(6, person("Strážkyně majáku Rozálie Kahanová", "Rosalie Wickham the Beacon Keeper", "npc_villager"),
        ("Zapaluju maják, i když žádné moře nevidím. Někdo jednou pluje i po skalách.", "I light a beacon though I see no sea. Someone may one day sail over rocks."), [
        defend(("Maják nad hlubinou", "The Beacon over the Deep"),
            ("Po setmění vyletují z propasti stíny a zhášejí maják. Bez světla se povozy zřítí. Ubraň ho a nenech ohně zhasnout.",
             "After dark, shadows rise from the abyss and snuff the beacon. Without light the carts plunge. Hold it and keep the flame."),
            ("Oheň hoří a dole se mihne povoz, který sem jinak nechtěl. Dnes ho uvidí.",
             "The fire burns and below a cart passes that would not otherwise come. Today it will see."),
            object="torch", prompt=("Zapálit maják a bránit ho", "Light the beacon and defend it"),
            waves=[("skeleton", 2), ("skeleton", 3), ("golem", 1)], goal=("Maják nad propastí", "The beacon")),
        repair(("Kláda místo mostu", "The Log that Was a Bridge"),
            ("Spadlý kmen mi zahradil stezku k majáku. Posel na něj kouzlí a vždycky odkutálí jen sebe. Oprav mu to.",
             "A fallen trunk bars the path to the beacon. A courier casts at it and always rolls only himself away. Fix it."),
            by=person("Kurýr Metod", "Method the Courier", "npc_messenger"), obstacle="log", prompt=("Opravit Metodovo kouzlo", "Fix Method's spell")),
    ])

    j.chain(6, person("Sběratel klíčů Alois Kroužek", "Louis Ring the Key Collector", "npc_merchant"),
        ("Klíče mám i od zámků, které už nejsou. Na ukázku.", "I have keys to locks that no longer exist. For show."), [
        cache(("Klíč od ničeho", "A Key to Nothing"),
            ("Jeden zámek na téhle bedně má klíč, který ukazuje do prázdna. Stráží ji slizové. Prolom ji, ať vím, jestli v ní kdy něco bylo.",
             "One lock on this box has a key that points to nothing. Slimes guard it. Break it so I learn whether anything was ever inside."),
            ("Prázdná! A na dně stojí ADRESA ZRUŠENA. To si nechám na poličku k prvnímu klíči.",
             "Empty! And on the bottom: ADDRESS REMOVED. That goes on the shelf beside my first key."),
            enemy="slime", guards=2, found=("Uvnitř je jen lístek s adresou přeškrtnutou tužkou.", "Inside is only a slip with an address struck out in pencil."),
            goal=("Bedna s prázdným klíčem", "The box with a key to nothing")),
        scout(("Vyrytý nápis", "The Scratched Notice"),
            ("Na skále u římsy stojí nápis a turisté se hádají, na co ukazuje. Přečti ho, než si na to dají na drahé kávě.",
             "On the cliff by the ledge is a notice and travellers argue what it points to. Read it before they bet a pricey coffee on it."),
            ("Takže šipka ukazuje k místu, které tu už dávno není? To je jako moje sbírka.",
             "So the arrow points to a place that is long gone? Just like my collection."),
            object="rune_stone_2", prompt=("Přečíst vyrytý nápis", "Read the notice"),
            found=("STANICE U VISUTÉ LÁVKY. Lávka tu není už deset let.", "STATION AT THE HANGING BRIDGE. No bridge for ten years."),
            goal=("Skalní nápis", "The rock notice")),
    ])

    j.chain(6, person("Kamenický mistr Hynek Dlabal", "Henry Gouge the Mason", "npc_smith"),
        ("Kámen poslouchám uchem. Ten, co mlčí, je prasklý.", "I put my ear to stone. The silent one is cracked."), [
        gather(("Mosazné značky", "Brass Markers"),
            ("Kdysi jsem na římse rozmístil mosazné značky, aby povozy věděly, kudy. Skřeti je rozházeli. Posbírej je, než povoz zabočí do vzduchu.",
             "I once set brass markers on the ledge so carts would know the way. Goblins scattered them. Gather them before a cart turns into thin air."),
            ("Vracím je na místo a do každé vyryju i šipku dolů. Na té je napsáno NE.",
             "I am putting them back with a downward arrow cut into each. It says NO."),
            object="crystal_2", prompt=("Zvednout značku", "Pick up a marker"), count=4, goal=("Rozházené značky", "Scattered markers")),
        cache(("Dláta v jeskyni", "Chisels in the Cave"),
            ("Dláta mám v bedně v jeskyni a ta mi od té doby, co si v ní udělal pelech vlk, nechce otevřít. Jdi do toho s kouzlem.",
             "My chisels are in a box in a cave that will not open since a wolf made his bed there. Go at it with a spell."),
            ("Dláta jsou ostrá. Vytesám z nich nápis pro propast, ať nikdo nepadne.",
             "The chisels are sharp. I will carve a warning for the abyss, so nobody falls."),
            enemy="wolf", guards=2, prompt=("Prolomit bednu s dláty", "Break open the chisel box"), goal=("Jeskynní bedna", "The cave box")),
    ])
