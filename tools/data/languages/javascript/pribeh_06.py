"""Putovní divadlo Jiskra, oblast 6: Propast ukazatelů. Echo zjistí, že jí někdo posílá pokyny z dálky."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import changed, hide, show

ECHO = person("Loutka Echo", "Echo the Puppet", "npc_ada")


def fill(js):
    js.main("r6_main", ("Nitě nad propastí", "Threads across the Abyss"),
        ("Echo od bažiny slyší cizí pokyny a stopa vede do Propasti ukazatelů. Strážkyně Vesna tě naučí poznat, kdy se dvě jména vztahují k téže hodnotě a kdy hodnota chybí. Pomoc potřebují i lidé z říms. "
         "Dole čeká Stín Dangling, který prý Echovy nitě drží, i když už na nich nikdo není.",
         "Echo has been hearing strange directions since the swamp, and the trail leads into the Pointer Abyss. Warden Vesna will show you when two names refer to the same value and how to tell when a value is missing. The folk on the ledges need help too. "
         "Down below waits the Dangling Shadow, said to be holding Echo's threads even when nobody is on them any more."))
    js.main("r6_boss", ("Stín, který drží nitě", "The Shadow Holding the Strings"),
        ("Stín čte sílu z vybraného pole nebo objektu. V editoru kouzel (F) vyber záložní pole či objekt se silou nula. U kouzla s ?. můžeš zkusit místo objektu použít null a sledovat, jakou sílu dosadí ??.",
         "The Shadow reads its strength from a selected array or object. In the spell editor (F), select the backup array or the object with zero strength. In the spell using ?., try supplying null in place of the object and see what strength ?? supplies."))

    js.chain(6, ECHO, ("Někdo mi zase šeptá a já nevím, odkud. Teď říkám já: odkud?", "Someone is whispering to me again and I do not know from where. Now it is me saying: where from?"), [
        scout(("Kolík s cizí nití", "The Post with a Strange Thread"),
            ("Když mi někdo šeptá, cítím tah za levé rameno. V lese je kolík, ke kterému vede nit. Podívej se, kdo je na druhém konci. Já se bojím, že mě zase někam potáhne.",
             "When someone whispers to me, I feel a tug on my left shoulder. There's a post in the woods where the thread leads. See who's at the other end. I'm afraid it'll pull me somewhere again."),
            ("Takže ta nit nevede k nikomu. Jenže když na ni nikdo není, proč za ni pořád někdo tahá?",
             "So the thread leads to nobody. But if nobody is on it, why does somebody keep pulling?"),
            object="mooring_post", prompt=("Prohlédnout kolík s nitěmi", "Examine the post with the threads"),
            found=("Na kolíku je uvázáno sedm nití a na každé visí cedulka se jménem. Na té nejnovější stojí Echo.",
                   "Seven threads are tied to the post, each with a name tag. The newest one reads Echo."),
            goal=("Kolík v lese", "Post in the woods")),
        gather(("Režijní lístky", "Director's Slips"),
            ("Vítr mi od vody přináší lístky s pokyny. Echo, zakašli. Echo, neboj se. Posbírej je a přečti mi je, ať vím, co mám nedělat.",
             "The wind brings slips with instructions from the water. Echo, cough. Echo, don't be afraid. Gather them up and read them to me so I know what not to do."),
            ("Takže tohle mi kdosi píše a podpis je jen opona. Já si vyberu, co udělám. Dnes udělám nic.",
             "So someone writes me these, signed with only a curtain. I shall choose what I do. Today I will do nothing."),
            object="find_papers", prompt=("Sebrat lístek s pokynem", "Pick up the slip"), notes=[
                ("Lístek: Echo, opakuj po Vendelínovi slovo zůstaň.", "A slip: Echo, repeat Wendel's word stay after him."),
                ("Lístek: Echo, mlč, když se ptají, kdo psal hru.", "A slip: Echo, say nothing when they ask who wrote the play."),
                ("Lístek: Echo, naslouchej Báře, ona nikdy nedořekne.", "A slip: Echo, listen to Barbara, she never finishes."),
                ("Lístek: Režie: nikdo. Vyplněno dopředu.", "A slip: Director: nobody. Filled in ahead of time.")],
            goal=("Lístky s režijními pokyny", "Slips with stage directions")),
        defend(("Průchod pro divadlo", "A Way Through for the Theatre"),
            ("Kolem vody vede cesta. Říkají, že u ní čekají bandité. Echo to slovo ještě nezná, tak říkám jen: ubraň nás. Potom se uvidí, co bude v Citadele.",
             "There's a path past the water. They say bandits are waiting there. Echo doesn't know that word yet, so I'll just say this: keep us safe. Then we'll see what happens at the Citadel."),
            ("Přešli jsme. Na posledním lístku stojí: V Citadele se pohádáte. Já to nechci, ale on to už napsal.",
             "We are across. The last slip reads: At the Citadel you will quarrel. I do not want to, but it is already written."),
            object="banner_0", prompt=("Vztyčit prapor a bránit průchod", "Raise the banner and hold the path"),
            waves=[("bandit", 2), ("skeleton", 3), ("bandit", 3)], goal=("Průchod u vody", "Path by the water")),
    ], guild=True)

    js.chain(6, person("Provazník Izidor Lanko", "Isidore Cord the Ropemaker", "npc_elder"),
        ("Když přemýšlím, uvážu si na bradě uzel. Takže teď jich mám pět.", "When I think I tie a knot in my beard. I have five just now."), [
        repair(("Balvan na provazníkově stezce", "The Boulder on the Ropemaker's Path"),
            ("Na cestu, kudy vozím lana, sjel balvan. Tovaryš zkouší kouzlo, které má do výbavy přidat lano a starý soupis nechat beze změny. Teď se mu mění oba soupisy naráz. Pomoz mu.",
             "A boulder rolled onto the path where I cart my ropes. My apprentice's spell should add a rope to the kit while leaving the old list intact. At the moment both lists change at once. Help him."),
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
            ("Konopí je suché. Upletu loutkářům nit tak tenkou, že si diváci budou myslet, že se loutky hýbou samy.",
             "The hemp is dry. I'll make the puppeteers thread so fine their audience will think the puppets move by themselves."),
            enemy="skeleton", guards=2, goal=("Truhla s konopím", "The hemp chest")),
    ])

    js.chain(6, person("Jeskyňářka Bohdana Křišťálová", "Bohdana Crystal the Caver", "npc_guard"),
        ("Krystalům přeju dobrý den. Některé odpovídají.", "I wish the crystals good day. Some answer."), [
        gather(("Krystaly, co svítily", "The Crystals That Shone"),
            ("Loni krystaly svítily tak, že se dalo číst i o půlnoci. Teď se mi rozsypaly po písku. Posbírej je, ať mají loutkáři aspoň nějaké světlo na zkoušku.",
             "Last year the crystals shone brightly enough to read by at midnight. Now they've spilled across the sand. Gather them so the puppeteers have some light to rehearse by."),
            ("Čtyři krystaly a všechny teplé. Jeden je divný, je v něm vidět otisk opony.",
             "Four crystals, all warm. One is odd, a print of a curtain shows inside."),
            object="crystal_1", prompt=("Sebrat krystal", "Pick up the crystal"), count=4, goal=("Rozsypané krystaly", "Scattered crystals")),
        hunt(("Golem z jeskyně", "The Golem from the Cave"),
            ("Z jeskyně vylezl golem a chodí s krystalem v puse jako se sušenkou. Jeho dva mladší ho napodobují. Bez mých krystalů se ani nepodívám na cestu.",
             "A golem has crawled out of the cave and walks about with a crystal in its mouth like a biscuit. Two younger ones copy it. Without my crystals I cannot even find my way."),
            ("Vyplivl ho! Trochu slizký, ale pořád svítí. To je lepší než nic, a nic už jsme měli.",
             "It spat it out! A bit slimy but still shining. Better than nothing, and nothing is what we had."),
            enemy="golem", count=3, champion=("Sušenkář", "Biscuit Eater"), strength=2.2, object="crystal_2", goal=("Golemové u krystalů", "Golems by the crystals")),
    ])

    js.chain(6, person("Lávkař Prokop Prkno", "Prokop Plank the Bridge Walker", "npc_merchant"),
        ("Šlapu jen na každé druhé prkno. Některá lidem nepatří.", "I step on every second plank only. Some do not belong to people."), [
        repair(("Kmen na stezce k lávce", "A Trunk on the Way to the Footbridge"),
            ("Bouře hodila kmen na stezku a průvod s kulisami stojí. Bratranec na něj čaruje, ale kouzlo jen zabzučí a nic se nestane. Opravíš mu ho?",
             "The storm dropped a trunk on the path and the scenery cart can't get through. My cousin casts at it, but the spell just hums and nothing happens. Can you fix it?"),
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
            ("U runového kamene se mé jméno nevrátí a v kameni je důlek jako po lahvi. Podívej se tam, než zapomenu, co mi měla ozvěna odpovědět.",
             "My name doesn't echo back by the rune stone, and there's a hollow in it shaped like a bottle. Have a look before I forget what my echo was meant to say."),
            ("Otisk lahve s voskovou oponou. Takže i moji ozvěnu si někdo odnesl ve skle. Jméno si aspoň pamatuju.",
             "The mark of a bottle with a wax curtain. So someone carried off my echo in a bottle too. At least I still remember my name."),
            object="rune_stone_2", prompt=("Prohlédnout runový kámen", "Inspect the rune stone"),
            found=("V kameni je vybroušená kulatá prohlubeň, vosk na okraji a kus papírku se slovem Am…", "A round hollow is polished into the stone, wax on the rim and a scrap with the word Am…"),
            goal=("Kámen bez ozvěny", "The stone without an echo")),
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
            why=("Ano. Básník v objektu chybí, takže výraz s ?. vrátí undefined a operátor ?? použije náhradu „nic“.", "Yes. The poet is missing from the object, so the expression with ?. returns undefined and ?? uses the fallback ‘nic’."),
            thanks=("Básník tedy řekne nic, a to hlasitě. To mu sedne.", "So the poet will say nic, and loudly. It suits him.")),
    ])

    js.chain(6, person("Lampář Benedikt Svíčka", "Benedict Wick the Lamplighter", "npc_messenger"),
        ("Knot zastřihuju dvakrát. Jednou pro sebe, jednou pro tmu.", "I trim the wick twice, once for me and once for the dark."), [
        defend(("Světlo pro pocestné", "A Light for Travellers"),
            ("Bez lampy tu pocestní v noci sejdou z cesty. Slizové mi lezou po knotu a kostlivci cinkají na sklo. Ubraň ji, ať má večer kudy projít i ten, kdo tu ještě nebyl.",
             "Without the lamp, travellers lose the path at night. Slimes are climbing up the wick and skeletons are rattling the glass. Guard it so even strangers can find their way after dark."),
            ("Lampa svítí. Teď je aspoň z dálky vidět, kudy se jde. To mi stačí.",
             "The lamp is burning. Now you can see which way to go from a distance. That's enough for me."),
            object="lantern_post", prompt=("Rozsvítit a bránit lampu", "Light and guard the lamp"),
            waves=[("slime", 3), ("skeleton", 2)], goal=("Lampa u stezky", "Lamp by the path")),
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
