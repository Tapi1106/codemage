"""Putovní divadlo Jiskra, oblast 1: vesnice. Loutky ožívají a na plakátě se mění název hry."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")
SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.guild(("Putovní divadlo Jiskra", "The Spark Travelling Theatre"),
        ("Loutky ožívají, sotva se rozsvítí lampy, a někdo divadlu po nocích přepisuje hru. Jiskra jede přes celé království na slavnostní představení před Radou a cestou honí neviditelného režiséra.",
         "The puppets come alive the moment the lamps are lit, and somebody rewrites the play by night. The Spark is crossing the whole kingdom to perform before the Council, hunting an unseen director on the way."),
        relic=("Jiskra první opony", "Spark of the First Curtain"), slot="amulet")

    js.main("r1_main", ("Divadlo u pevnosti", "A Theatre by the Fortress"),
        ("Divadlo Jiskra dorazilo do vesnice a první zkouška skončila útěkem loutek. Stařešina slíbil místo na premiéru, ale jen když lidem pomůžeš s prací, která jim stojí. "
         "Cesta k další zastávce vede kolem pevnosti na severu a tam bdí Strážce Typů.",
         "The Spark Theatre has reached the village and its first rehearsal ended with the puppets running off. The elder promised a place to hold the premiere, but only if you help people get their work moving again. "
         "The road to the next stop runs past the northern fortress, where the Type Guardian keeps watch."))
    js.main("r1_boss", ("Kdo nepustí vůz s kulisami", "Who Will Not Let the Scenery Cart Pass"),
        ("Strážce Typů nepustí vůz divadla dál a jeho štít propustí jen pětinu síly tvých kouzel. Když sešle vlastní kouzlo, stiskni F a uprav jeho kód. "
         "Rozbité kouzlo jen zhasne, ale když mu přepíšeš cíl ze sebe na strážce, vrátí se k němu, zraní ho a na pár vteřin ho omráčí. Potom udeř naplno. "
         "Dvojitý náboj se vrátí jen tehdy, když ho zároveň oslabíš na 40 nebo méně.",
         "The Type Guardian will not let the theatre cart through, and his shield passes only a fifth of your spells' power. When he casts, press F and edit the code. "
         "A broken spell just fizzles, but point its target at the guardian instead of you and it flies back, wounds him and stuns him for a few seconds. Then strike with everything. "
         "The Double Charge only turns back if you also weaken it to 40 or less."))
    js.main("r1_meadow_patrol", ("Brouci v plátně", "Beetles in the Canvas"),
        ("Plátěné kulisy se suší na jižní louce a dva brouci si z nich udělali svačinu. Sedí východně od hlídky. Zbav nás jich, než z malovaného lesa zbudou jen díry.",
         "The canvas scenery is drying on the south meadow and two beetles have made a snack of it. They sit east of the patrol. Get rid of them before the painted forest is nothing but holes."))

    js.chain(1, BARA, ("Máme premiéru za tři dny a ještě jsem nevybrala, kdo bude hrát, no, však víš co, běžím!",
                       "We open in three days and I still have not picked who plays, well, you know what, must dash!"), [
        gather(("Loutky v křoví", "Puppets in the Bushes"),
            ("Kašpar rozsvítil lampu na zkoušku a loutky vzaly nohy na ramena. Schovaly se v křoví. Posbírej je dřív, než si z nich děti udělají, ani nevím co, a potom mi je dones!",
             "Kaspar lit a lamp for rehearsal and the puppets made a run for it. They're hiding in the bushes. Round them up before the children make goodness knows what out of them, then bring them back to me!"),
            ("Čtyři kusy, všechny živé a všechny uražené! To nikdy nedělaly, leda by někdo… no, běžím zavázat šňůrky.",
             "Four of them, all alive and all offended! They have never done this, unless somebody… well, I must go and tie their strings."),
            object="find_puppet", prompt=("Vytáhnout loutku z křoví", "Pull the puppet from the bush"), notes=[
                ("V křoví sedí král bez koruny a tváří se uraženě.", "A king without a crown sits in the bush looking offended."),
                ("Čert se drží větvičky a tvrdí, že on nikam neutekl.", "A devil clings to a twig and insists he never ran anywhere."),
                ("Princezna si mezitím natrhala kytku.", "The princess has been picking flowers in the meantime."),
                ("Poslední loutka šeptá slova, která v žádné hře nejsou.", "The last puppet whispers words that are in none of the plays.")],
            goal=("Křoví u cesty", "Bushes by the road")),
        riddle(("Šeptalova zkouška paměti", "Whisper's Memory Test"),
            ("Šeptal počítá loutky do beden a tvrdí, že mu vždycky jedna zbude navíc. Napsal si to na papír, aby mu nikdo neskákal do řeči. Zkontroluj, co mu vyjde.",
             "Whisper is packing puppets into crates and swears one is always left over. He has written it down so nobody can talk over him. Check what he gets."),
            by=SEPTAL,
            question=("Šeptám ti to jen jednou. Co program vypíše?", "I shall whisper it only once. What does the program print?"),
            code="""
const loutky = 17;
const bedna = 5;
const bedny = Math.trunc(loutky / bedna);
console.log(`${bedny} a ${loutky % bedna}`);
""",
            answers=["3 a 2", "3.4 a 2", "4 a 2", "3 a 0"],
            hint=("Nejdřív zjisti, kolik celých beden naplníš. Pak se podívej, kolik loutek zbylo venku.",
                  "First find how many whole crates you can fill. Then see how many puppets are left outside."),
            why=("Ano. Odříznutí desetinné části dá tři bedny a zbytek po dělení jsou dvě loutky.",
                 "Yes. Cutting off the fraction gives three crates and the remainder is two puppets."),
            thanks=("Dvě navíc! A já myslel, že mě jen šálí uši.", "Two extra! And I thought my ears were playing tricks.")),
        defend(("Premiéra u lesa", "Premiere by the Woods"),
            ("Dnes večer hrajeme O pekaři a hvězdě, jenže lampy přilákaly i slizy a brouky z louky. Kdyby lampa u jeviště zhasla, loutky by se rozutekly znovu. "
             "Stůj u ní a nikoho k ní nepouštěj, dokud nedohrajeme.",
             "Tonight we play The Baker and the Star, but the lamps have drawn slimes and beetles off the meadow. If the stage lamp goes out, the puppets will scatter again. "
             "Stand by it and let nothing near until we finish."),
            ("Potlesk! Jenže než jsme se stihli uklonit, na plakátu se objevil jiný název: O pekaři, který mlčel. Pod ním někdo přikreslil malou oponu. A já takovou hru nikdy, ale nikdy, no, nehráli jsme ji!",
             "Applause! But before we could take a bow, the title on the poster changed to The Baker Who Said Nothing. Someone had drawn a little curtain underneath. And I have never, but never, well, we haven't played that one!"),
            object="lantern_post", prompt=("Bránit jevištní lampu", "Guard the stage lamp"),
            waves=[("slime", 2), ("bug", 3)], goal=("Jevištní lampa u lesa", "Stage lamp by the woods")),
    ], guild=True)

    js.chain(1, person("Pekař Čeněk Houska", "Vincent the Baker", "npc_baker"),
        ("Na pultu vždycky třikrát zaklepu. Jinak chleba nevykyne.", "I always knock three times on the counter, or the bread will not rise."), [
        delivery(("Cedulka místo slova", "A Sign Instead of a Word"),
            ("Dneska nedokážu říct rohlík. Vím, co to je, jen to z pusy neleze. Namaloval jsem ho zákaznici na cedulku. Dones jí ji, prosím.",
             "Today I can't say the word for a crescent roll. I know what it is, but the word just won't come out. I drew one on a sign for my customer. Could you take it to her?"),
            to=person("Zákaznice Ludka Sedmá", "Ludka, a Customer", "npc_villager"), prompt=("Předat cedulku", "Hand over the sign"),
            found=("Ludka: Rohlík? Á, už mi to došlo! Jenže já zase zapomněla, jak se říká mouce.", "Ludka: A crescent roll? Ah, now I get it! Only I have forgotten what flour is called.")),
        cache(("Kniha receptů pod zámkem", "The Locked Recipe Book"),
            ("Dal jsem knihu receptů do truhly, aby mi ji nikdo neopsal. Teď u ní krouží brouci a já zapomněl, jak se zámek otvírá. "
             "Bez receptu na rohlíky jsem jen chlap se zástěrou.",
             "I locked my recipe book in a chest so nobody could copy it. Now beetles circle it and I have forgotten how the lock opens. "
             "Without the roll recipe I am just a man in an apron."),
            ("Recept je celý, jen na poslední straně je nové slovo, kterému nerozumím. Vypadá jako od někoho cizího.",
             "The recipe is whole, only on the last page there is a new word I do not understand. It looks like somebody else wrote it."),
            enemy="bug", guards=2, found=("V knize někdo tence přepsal slovo rohlík na slovo ticho.", "Somebody has lightly written over the word for roll with the word silence."),
            goal=("Truhla s recepty", "The recipe chest")),
    ])

    js.chain(1, person("Kominík Prokop Saze", "Prokop the Sweep", "npc_villager"),
        ("Pískám si, když lezu. Sazím to nevadí.", "I whistle while I climb. The soot does not mind."), [
        scout(("Kouř, který hraje", "Smoke That Performs"),
            ("Z komína na kraji vsi jde kouř a dělá tvary, jako by někdo tahal za provázky. Ráno tam byla hlava koně, odpoledne ruka. Jdi se na to mrknout, já na tu střechu dnes nevylezu.",
             "Smoke from a chimney at the edge of the village is taking shapes, as though someone were pulling strings. This morning it was a horse's head, this afternoon a hand. Go and have a look, I am not going up that roof today."),
            ("Ta ruka měla na prstech smyčky? Tak to není obyčejný kouř, to je něco od kejklířů.",
             "The hand had loops on its fingers? Then that is no ordinary smoke, that is some showman's doing."),
            object="find_rope", prompt=("Prohlédnout nitě v kouři", "Inspect the threads in the smoke"),
            found=("Pod komínem leží dřevěný křížek na vodění loutek a z něj visí pět tenkých nití vzhůru do kouře.",
                   "Under the chimney lies a wooden puppet control bar with five thin threads rising into the smoke."),
            goal=("Nitě pod komínem", "Threads beneath the chimney")),
        hunt(("Brouci v sazích", "Beetles in the Soot"),
            ("V sazích se usadili brouci a každou noc mi sežerou kus koštěte. Ten největší si z toho dělá hnízdo. Vyžeň je, než budu zametat holýma rukama.",
             "Beetles have settled in the soot and eat a piece of my broom every night. The biggest one is building a nest out of it. Drive them out before I have to sweep with my bare hands."),
            ("Koště je ohlodané, ale drží. A pod hnízdem ležela malá rolnička z loutky, tu ti nechám pro principálku.",
             "The broom is chewed but holds together. And under the nest lay a little puppet bell, which I will leave with you for the manager."),
            enemy="bug", count=3, champion=("Sazoun", "Sootback"), strength=1.6, goal=("Brouci u komína", "Beetles at the chimney")),
    ])

    js.chain(1, person("Švadlena Anežka Jehlová", "Agnes the Seamstress", "npc_ada"),
        ("Mluvím se špendlíky v puse, tak mi moc nerozumíš, no.", "I talk with pins in my mouth, so you will not catch much."), [
        gather(("Látky pro krále", "Cloth for the King"),
            ("Šiju kostýmy pro loutky a vítr mi rozfoukal látky. Bez červené bude král chodit v pytli. Posbírej je, než si na ně počíhá koza.",
             "I'm making costumes for the puppets and the wind has blown my cloth away. Without the red cloth the king will be wearing a sack. Gather it before the goat gets to it."),
            ("Všechny tři barvy! A v červené látce je dírka přesně ve tvaru opony. Tu ukážu Kašparovi.",
             "All three colours! And there's a hole in the red cloth shaped exactly like a curtain. I'll show Kaspar."),
            object="find_cloth", prompt=("Sebrat látku", "Pick up the cloth"), count=3, goal=("Rozfoukané látky", "Windblown cloth")),
        repair(("Kláda na cestě k prádelně", "The Log on the Washing Path"),
            ("Spadlá kláda leží přes cestu k potoku, kde peru látky. Moje učednice na ni čaruje, ale kouzlo se jí pokaždé sesype. Zkus jí ho opravit, ať mám kostýmy do soboty.",
             "A fallen log blocks the path to the stream where I wash my cloth. My apprentice keeps casting at it, but the spell crumbles every time. Fix it for her, so I have the costumes by Saturday."),
            by=person("Učednice Málinka", "Raspberry the Apprentice", "npc_villager"), obstacle="log", prompt=("Opravit Málinčino kouzlo", "Fix Raspberry's spell")),
    ])

    js.chain(1, person("Sedlák Bartoloměj Klas", "Bartholomew the Farmer", "npc_merchant"),
        ("Strakatá kráva ví všechno. Zeptej se jí, mně neřekne nic.", "The spotted cow knows everything. Ask her, she tells me nothing."), [
        repair(("Vůz se senem na zádech", "The Hay Cart on Its Back"),
            ("Vůz se senem leží koly vzhůru a ucpal cestu u vody. Soused počítá, kolik bude potřeba jízd, a pořád mu vychází o jednu méně. "
             "Uveze šest balíků naráz. Spravíš mu to?",
             "The hay cart is wheels up and blocks the way by the water. My neighbour is working out how many trips we need and keeps coming out one short. "
             "It carries six bales at a time. Can you mend it?"),
            by=person("Soused Rudolf", "Rudolf the Neighbour", "npc_elder"), obstacle="cart", prompt=("Opravit počítání jízd", "Fix the trip count"),
            own=task(("Vrať, kolik jízd potřebuje vůz, který uveze nejvýš 6 balíků. Neúplný náklad je také jízda a pro 0 balíků je jízd 0.",
                      "Return how many trips a cart that carries at most 6 bales needs. A part load is also a trip and 0 bales need 0 trips."),
                entry="jizdy",
                starter="function jizdy(baliky) {\n    return Math.trunc(baliky / 6);\n}\n",
                solution="function jizdy(baliky) {\n    return Math.ceil(baliky / 6);\n}\n",
                tests=[show([12], 2), show([13], 3), hide([0], 0), hide([5], 1)])),
        defend(("Slizové v seně", "Slimes in the Hay"),
            ("Seno mám na sezení pro diváky a slizové si v něm chtějí udělat lázně. Postav se ke kupce a zažeň je, ať má publikum kam usednout.",
             "I've set aside hay for the audience to sit on, but the slimes want to bathe in it. Stand by the haystack and drive them off so the audience has somewhere to sit."),
            ("Seno je suché, kráva spokojená. Říká bůůů, čímž myslí, že přijde i ona na představení.",
             "The hay is dry and the cow is content. She says moo, which means she is coming to the show as well."),
            object="haystack", prompt=("Bránit seno", "Guard the hay"), waves=[("slime", 2), ("slime", 2), ("slime_blue", 1)],
            goal=("Kupa sena", "The haystack")),
    ])

    js.chain(1, person("Ponocný Hynek Roh", "Hynek the Night Watchman", "npc_guard"),
        ("Vyvolávám hodiny. Občas se mi mezi ně připlete nějaká replika, ani nevím odkud.",
         "I call out the hours. Sometimes a line from a play slips out and I've no idea where I heard it."), [
        cache(("Truhlička pro principálku", "A Chest for the Manager"),
            ("V noci se tu objevila truhlička s nápisem Pro principálku. Stráží ji dva brouci a zámek nechce povolit. Otevři ji, ať vím, jestli je bezpečné ji nést.",
             "A little chest marked For the Manager turned up overnight. Two beetles guard it and the lock won't give. Open it so I know whether it's safe to carry."),
            ("Je v ní jen list papíru. Poslední replika hry přeškrtnutá a místo ní nic. To je od koho?",
             "There is only a sheet of paper. The last line of the play is struck out and nothing is put in its place. Who is that from?"),
            enemy="bug", guards=2, found=("Uvnitř je list s přeškrtnutou replikou. Místo podpisu je na něm nakreslená malá opona.",
                                          "Inside is a sheet with a line crossed out. There is a little drawing of a curtain in place of a signature."), goal=("Truhlička", "The little chest")),
        scout(("Plakát s cizím písmem", "The Poster in a Strange Hand"),
            ("Na nástěnce visí plakát, který tam večer nebyl. Já ho tam nepřibil a v obrázku zůstalo po pekaři jen prázdné místo. Přečti mi, co na něm stojí. Mně písmenka tančí před očima.",
             "There's a poster on the noticeboard that wasn't there last night. I didn't put it up, and there's a blank where the baker ought to be. Read it for me. The letters are dancing before my eyes."),
            ("Hrát se bude O pekaři, který mlčel. Tak to tedy mlčel on, nebo já? Nějak mi to plete hlavu.",
             "Now playing: The Baker Who Said Nothing. So was it he who was silent, or me? It is muddling my head."),
            object="notice_board", prompt=("Přečíst plakát", "Read the poster"),
            found=("Pod novým názvem stojí malým písmem: A nikdo se nezeptal proč.", "Under the new title, in small letters: And nobody asked why."),
            goal=("Nástěnka s plakátem", "Noticeboard with a poster")),
    ])
