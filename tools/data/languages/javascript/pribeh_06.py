"""Putovní divadlo Jiskra, oblast 6: Propast ukazatelů. Echo zjistí, že jí někdo posílá pokyny z dálky."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import changed, hide, show

ECHO = person("Loutka Echo", "Echo the Puppet", "npc_ada")


def fill(js):
    js.main("r6_main", ("Nitě nad propastí", "Threads across the Abyss"),
        ("Echo od bažiny tvrdí, že jí někdo posílá pokyny, a ty vedou přes Propast ukazatelů. Strážkyně Vesna tě naučí ukazovat bezpečně a lidé z říms potřebují pomoc. "
         "Dole čeká Stín Dangling, který prý Echovy nitě drží, i když už na nich nikdo není.",
         "Ever since the swamp Echo says somebody is sending her instructions, and they lead across the Pointer Abyss. Warden Vesna teaches you to point safely and the folk on the ledges need help. "
         "Down below waits the Dangling Shadow, said to be holding Echo's threads even when nobody is on them any more."))
    js.main("r6_boss", ("Stín, který drží nitě", "The Shadow Holding the Strings"),
        ("Stín útočí přes ukazatele: ranou na adresu, celým polem ran ze zásoby a úderem, který někomu patří. Rozbij jeho kouzla (F): přesměruj, kam ukazují, "
         "vyprázdni zásobu ran, nebo předej vlastnictví úderu jinam.",
         "The Shadow attacks through pointers: a wound through an address, a whole array of wounds from a store and a blow that somebody owns. Break his spells (F): redirect where they point, "
         "empty the store of wounds, or hand the ownership of the blow to someone else."))

    js.chain(6, ECHO, ("Někdo mi zase šeptá a já nevím, odkud. Teď říkám já: odkud?", "Someone is whispering to me again and I do not know from where. Now it is me saying: where from?"), [
        scout(("Kolík nad propastí", "The Post above the Drop"),
            ("Když mi někdo šeptá, cítím tah za levé rameno. Na okraji propasti je kolík, ke kterému ta nit vede. Podívej se na něj, já tam nechci stát, mě by to mohlo odfouknout.",
             "When someone whispers I feel a tug on my left shoulder. At the edge of the drop there is a post the thread leads to. Go and look at it, I would rather not stand there, I might blow away."),
            ("Takže ta nit nevede k nikomu. Jenže když na ni nikdo není, proč za ni pořád někdo tahá?",
             "So the thread leads to nobody. But if nobody is on it, why does somebody keep pulling?"),
            object="mooring_post", prompt=("Prohlédnout kolík s nitěmi", "Examine the post with the threads"),
            found=("Na kolíku je uvázáno sedm nití a na každé visí cedulka se jménem. Na té nejnovější stojí Echo.",
                   "Seven threads are tied to the post, each with a name tag. The newest one reads Echo."),
            goal=("Kolík na okraji", "The post on the edge")),
        gather(("Režijní lístky", "Director's Slips"),
            ("Když foukne z propasti, přilétají lístky s pokyny. Echo, zakašli. Echo, neboj se. Posbírej je a přečti mi je, ať vím, co mám nedělat.",
             "When the wind blows up from the depths, slips with instructions come flying. Echo, cough. Echo, be not afraid. Gather them and read them to me so I know what not to do."),
            ("Takže tohle mi kdosi píše a podpis je jen opona. Já si vyberu, co udělám. Dnes udělám nic.",
             "So someone writes me these, signed with only a curtain. I shall choose what I do. Today I will do nothing."),
            object="event_lectern", prompt=("Sebrat lístek s pokynem", "Pick up the slip"), notes=[
                ("Lístek: Echo, opakuj po Vendelínovi slovo zůstaň.", "A slip: Echo, repeat Wendel's word stay after him."),
                ("Lístek: Echo, mlč, když se ptají, kdo psal hru.", "A slip: Echo, say nothing when they ask who wrote the play."),
                ("Lístek: Echo, naslouchej Báře, ona nikdy nedořekne.", "A slip: Echo, listen to Barbara, she never finishes."),
                ("Lístek: Režie: nikdo. Vyplněno dopředu.", "A slip: Director: nobody. Filled in ahead of time.")],
            goal=("Lístky na římse", "Slips on the ledge")),
        defend(("Lávka, po které jede divadlo", "The Theatre's Footbridge"),
            ("Máme přejít přes lávku, ale ozvaly se hlasy, že tam na nás čekají bandité. Echo nezná slovo bandité, tak říkám: ubraň nás. Potom se uvidí, co bude v Citadele.",
             "We are to cross the footbridge but voices warn that bandits wait there for us. Echo does not know the word bandits, so I say: defend us. Then we shall see what waits at the Citadel."),
            ("Přešli jsme. Na posledním lístku stojí: V Citadele se pohádáte. Já to nechci, ale on to už napsal.",
             "We are across. The last slip reads: At the Citadel you will quarrel. I do not want to, but it is already written."),
            object="banner_0", prompt=("Zahrát na lávku a bránit ji", "Sound the bridge and hold it"),
            waves=[("bandit", 2), ("skeleton", 3), ("bandit", 3)], goal=("Lávka přes propast", "The footbridge over the abyss")),
    ], guild=True)

    js.chain(6, person("Provazník Izidor Lanko", "Isidore Cord the Ropemaker", "npc_elder"),
        ("Když přemýšlím, uvážu si na bradě uzel. Takže teď jich mám pět.", "When I think I tie a knot in my beard. I have five just now."), [
        repair(("Balvan na lanové dílně", "The Boulder by the Rope Walk"),
            ("Na moje dvě nejdelší lana sedl balvan a nemůžu je ani stáčet. Můj tovaryš ho zkouší kouzlem odsunout, ale pořád odsune jen kopii balvanu a ten originál leží. Pomoz mu.",
             "A boulder has settled on my two longest ropes and I cannot even coil them. My journeyman tries to shift it with a spell but he only ever moves a copy of the boulder while the real one stays. Help him."),
            by=person("Tovaryš Pepík", "Joey the Journeyman", "npc_villager"), obstacle="rock_big", prompt=("Opravit Pepíkovo kouzlo", "Fix Joey's spell"),
            own=task(("Dostaneš seznam rekvizit. Vrať nový seznam, do kterého přidáš „lano“ na konec. Původní seznam nesmí zůstat změněný.",
                      "You get a list of props. Return a new list with \"lano\" added at the end. The original list must not be changed."),
                entry="pridej",
                starter="function pridej(rekvizity) {\n    const novy = rekvizity;\n    novy.push(\"lano\");\n    return novy;\n}\n",
                solution="function pridej(rekvizity) {\n    return [...rekvizity, \"lano\"];\n}\n",
                tests=[show([["kolík"]], ["kolík", "lano"]), changed([["meč", "plášť"]], [["meč", "plášť"]]), hide([[]], ["lano"])])),
        cache(("Truhla s konopím", "The Hemp Chest"),
            ("Truhlu s konopím mi obsadily kostry, vylezly ze stěny a zpátky nechtějí. Zažeň je a uvolni zámek. Bez konopí nenapletu ani provázek na loutku.",
             "Skeletons have climbed out of the wall and taken over my chest of hemp, and they will not go back. Drive them off and free the lock. Without hemp I cannot plait so much as a puppet string."),
            ("Konopí je suché. Echu upletu nit, která nevede nikam, ať si může dělat, co chce.",
             "The hemp is dry. I shall plait Echo a thread that leads nowhere, so she can do as she pleases."),
            enemy="skeleton", guards=2, goal=("Truhla s konopím", "The hemp chest")),
    ])

    js.chain(6, person("Jeskyňářka Bohdana Křišťálová", "Bohdana Crystal the Caver", "npc_guard"),
        ("Krystalům přeju dobrý den. Některé odpovídají.", "I wish the crystals good day. Some answer."), [
        gather(("Krystaly, co svítily", "The Crystals That Shone"),
            ("Loni krystaly svítily tak, že se dalo číst i o půlnoci. Teď se jich většina schovala po římse. Posbírej mi je, ať mají loutkáři na šňůrách aspoň trochu světla.",
             "Last year the crystals shone bright enough to read by at midnight. Now most of them have hidden along the ledge. Gather them for me so the puppeteers have a little light on the ropes."),
            ("Čtyři krystaly a všechny teplé. Jeden je divný, je v něm vidět otisk opony.",
             "Four crystals, all warm. One is odd, a print of a curtain shows inside."),
            object="crystal_1", prompt=("Sebrat krystal", "Pick up the crystal"), count=4, goal=("Krystaly na římse", "Crystals on the ledge")),
        hunt(("Golem z jeskyně", "The Golem from the Cave"),
            ("Z jeskyně vylezl golem a chodí s krystalem v puse jako se sušenkou. Jeho dva mladší ho napodobují. Bez mých krystalů se ani nepodívám na cestu.",
             "A golem has crawled out of the cave and walks about with a crystal in its mouth like a biscuit. Two younger ones copy it. Without my crystals I cannot even find my way."),
            ("Vyplivl ho! Trochu slizký, ale pořád svítí. To je lepší než nic, a nic už jsme měli.",
             "It spat it out! A bit slimy but still shining. Better than nothing, and nothing is what we had."),
            enemy="golem", count=3, champion=("Sušenkář", "Biscuit Eater"), strength=2.2, object="crystal_2", goal=("Ústí jeskyně", "The cave mouth")),
    ])

    js.chain(6, person("Lávkař Prokop Prkno", "Prokop Plank the Bridge Walker", "npc_merchant"),
        ("Šlapu jen na každé druhé prkno. Některá lidem nepatří.", "I step on every second plank only. Some do not belong to people."), [
        repair(("Kmen na lávce", "The Trunk on the Walkway"),
            ("Bouře hodila kmen přes lávku a průvod s kulisami stojí. Můj bratranec na něj čaruje, ale kouzlo jen hledá někoho, kdo tam vůbec není, a nic se nestane. Opravíš mu ho?",
             "A storm threw a trunk across the walkway and the procession with the scenery has stopped. My cousin casts at it, but the spell only looks for somebody who is not there, and nothing happens. Will you fix it?"),
            by=person("Bratranec Štěpán", "Stephen the Cousin", "npc_villager"), obstacle="log", prompt=("Opravit Štěpánovo kouzlo", "Fix Stephen's spell")),
        delivery(("Prkna pro kostýmy", "Planks for the Costumes"),
            ("Mám z lávky zbylá prkna a kostymérka by je chtěla na stojan. Doneseš jí je? Kdybych šel já, šlapal bych jen na každé druhé a byl bych tam zítra.",
             "I have planks left over from the walkway and the wardrobe mistress wants them for a stand. Will you take them to her? If I went, I would step on every second one and arrive tomorrow."),
            to=person("Kostymérka Ludmilka", "Lucy the Wardrobe Mistress", "npc_ada"), prompt=("Předat prkna", "Hand over the planks"),
            found=("Ludmilka: Na stojan to je! A tenhle plášť tam nikdo nezavěsil, ještě ráno tu nebyl.", "Lucy: That will make a stand! And nobody hung this cloak here, it was not here this morning.")),
    ])

    js.chain(6, person("Ozvěnářka Amálie Dutá", "Amalia Hollow the Echo Keeper", "npc_teacher"),
        ("Každé ráno křičím do propasti svoje jméno, abych nezapomněla.", "Every morning I shout my name into the abyss so I do not forget it."), [
        scout(("Místo bez ozvěny", "The Spot with No Echo"),
            ("Na jednom místě u skály se mé jméno nevrátí a ve tvaru skály je díra jako po lahvi. Podívej se tam, než na to zapomenu i já.",
             "At one spot by the rock my name does not come back and the stone has a hollow as though a bottle stood there. Go and look before I forget it too."),
            ("Otisk lahve s voskovou oponou. Takže i moje ozvěnu si někdo odnesl do skla. Já si aspoň jméno pamatuju.",
             "The mark of a bottle with a wax curtain. So somebody has carried off my echo in glass too. At least I still remember my name."),
            object="rune_stone_2", prompt=("Prohlédnout hladkou skálu", "Examine the smooth rock"),
            found=("V kameni je vybroušená kulatá prohlubeň, vosk na okraji a kus papírku se slovem Am…", "A round hollow is polished into the stone, wax on the rim and a scrap with the word Am…"),
            goal=("Skála bez ozvěny", "The rock without an echo")),
        riddle(("Jména, která se ztratila", "Names That Went Missing"),
            ("Moje žačka má program, který říká, co má která role na jevišti povědět. Jedna role tam ale vůbec není. Podívej se, co z něj vypadne, ať nevyleká publikum.",
             "My pupil has a program that tells each role on stage what to say. One role is not there at all. See what comes out, lest it frighten the audience."),
            by=person("Žačka Kamilka", "Millie the Pupil", "npc_villager"),
            question=("Kamilka chce vědět, co řekne král a co básník. Co se vypíše?", "Millie wants to know what the king and the poet say. What gets printed?"),
            code="""
const role = { kral: { replika: "Ticho!" } };
const a = role.kral?.replika ?? "nic";
const b = role.basnik?.replika ?? "nic";
console.log(`${a} ${b}`);
""",
            answers=["Ticho! nic", "Ticho! undefined", "nic nic", "Ticho! Ticho!"],
            hint=("Otazník s tečkou zastaví hledání, když tam nikdo není, a druhý operátor dosadí náhradu.",
                  "The question mark dot stops the search when nobody is there, and the other operator puts in a stand-in."),
            why=("Ano. Básník v objektu chybí, takže výraz skončí jako prázdný a dosadí se slovo nic.", "Yes. The poet is missing from the object, so the expression ends up empty and the word nic is put in."),
            thanks=("Básník tedy řekne nic, a to hlasitě. To mu sedne.", "So the poet will say nic, and loudly. It suits him.")),
    ])

    js.chain(6, person("Lampář Benedikt Svíčka", "Benedict Wick the Lamplighter", "npc_messenger"),
        ("Knot zastřihuju dvakrát. Jednou pro sebe, jednou pro tmu.", "I trim the wick twice, once for me and once for the dark."), [
        defend(("Lampy na římse", "Lamps along the Ledge"),
            ("Bez lamp se na římse spadne i ten, kdo nechce. Slizi mi lezou po knotech a kostry cinkají na sklo. Ubraň mi je, než ta poslední zhasne a Echo se rozpadne strachy.",
             "Without lamps even the unwilling fall off the ledge. Slimes crawl up my wicks and skeletons tap on the glass. Hold them off before the last goes out and Echo falls to pieces with fright."),
            ("Lampy svítí a Echo říká svítí. Pro mě dost.",
             "The lamps are lit and Echo says lit. Good enough for me."),
            object="lantern_post", prompt=("Zapálit lampy a bránit římsu", "Light the lamps and hold the ledge"),
            waves=[("slime", 3), ("skeleton", 2)], goal=("Římsa s lampami", "The ledge with lamps")),
        cache(("Skříň s jmény na oleji", "The Cabinet of Named Oils"),
            ("Oleje do lamp mám v bedně a na každé lahvi jméno majitele. Když majitel chybí, zámek chce neznámý. Otevři ji, než zhasne i ten poslední knot.",
             "My lamp oils sit in a chest with the owner's name on each bottle. Where there is no owner the lock asks for unknown. Open it before the last wick dies."),
            ("Jedna lahev byla bez majitele a zámek ji vzal. Zdá se, že tma nemá jméno, ale zato má spoustu místa.",
             "One bottle had no owner and the lock took it. It seems the dark has no name, but it does have a lot of room."),
            enemy="bug", guards=3, prompt=("Vyplnit jméno na zámku", "Fill in the name on the lock"), goal=("Bedna s oleji", "The oil chest"),
            own=task(("Dostaneš záznam o lahvi, nebo null. Vrať jméno majitele. Když záznam nebo jméno chybí, vrať „neznámý“. Prázdný text je jméno a zůstává.",
                      "You get a record of a bottle, or null. Return the owner's name. If the record or the name is missing, return \"neznámý\". An empty text is a name and stays."),
                entry="majitel",
                starter="function majitel(zaznam) {\n    return zaznam?.jmeno || \"neznámý\";\n}\n",
                solution="function majitel(zaznam) {\n    return zaznam?.jmeno ?? \"neznámý\";\n}\n",
                tests=[show([{"jmeno": "Ema"}], "Ema"), show([None], "neznámý"), hide([{}], "neznámý"), hide([{"jmeno": ""}], "")])),
    ])
