"""Putovní divadlo Jiskra, oblast 2: Les Podmínek. Loutkový vlk se přidal ke skutečným vlkům."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import hide, show

KASPAR = person("Loutkář Kašpar Nit", "Kaspar Thread the Puppeteer", "npc_villager")


def fill(js):
    js.main("r2_main", ("Karkulka bez vlka", "Red Riding Hood Without a Wolf"),
        ("Jiskra přijela do Lesa Podmínek a v noci jí utekl loutkový vlk. Hraničářka Vela ti ukáže, jak se rozhoduje, a lesní lidé potřebují tvoje kouzla. "
         "Až jim pomůžeš, čeká tě na severovýchodní mýtině Dvouhlavý Vlk, který si prý s tím naším povídá.",
         "The Spark has reached the Forest of Conditions and its wooden wolf slipped away in the night. Ranger Vela will show you how to decide, and the forest folk need your spells. "
         "Once you have helped them, the Two-Headed Wolf waits on the north-eastern glade, and they say he has been chatting with ours."))
    js.main("r2_boss", ("Dvě hlavy, dvě repliky", "Two Heads, Two Lines"),
        ("Každá hlava Dvouhlavého Vlka sesílá kouzlo s jinou podmínkou, jako by četly ze dvou různých scénářů. Rozbij je (F): prohoď „a zároveň“ s „nebo“, "
         "vyškrtni zápor, anebo oprav rozbočku na víc případů. Rozbité kouzlo vlka omráčí.",
         "Each head of the Two-Headed Wolf casts with a different condition, as though they were reading from two scripts. Break them (F): swap \"and\" with \"or\", "
         "strike out the \"not\", or mend the switch with its many cases. A broken spell stuns the wolf."))

    js.chain(2, KASPAR, ("Promiň, zrovna Krále přemlouvám, aby se přestal mračit.", "Sorry, I am just talking the King out of sulking."), [
        scout(("Přestřižené nitě", "The Cut Threads"),
            ("Po premiéře se změnil název na plakátu a teď mi chybí vlk z Karkulky. Ráno po něm zbyly jen nitě. Podívej se, jestli se přetrhly, nebo je někdo ustřihl. Bojím se, že ho to bolelo.",
             "The title on the poster changed after the premiere and now my wolf from Red Riding Hood is gone. This morning only his strings were left. See if they snapped or if somebody cut them. I'm afraid it hurt him."),
            ("Rovný střih nůžkami. To nikdo z nás neudělá, naše nůžky jsou tupé od doby, co s nimi Vendelín stříhal dráty.",
             "A clean cut with scissors. None of us would do that, our shears have been blunt since Wendel clipped wire with them."),
            object="find_rope", prompt=("Prohlédnout pařez s nitěmi", "Look at the stump with the threads"),
            found=("Na pařezu leží šest nití s rovným střihem a vedle nich otisk boty s ozdobnou přezkou.",
                   "Six threads lie on the stump, cleanly cut, and beside them is the print of a boot with a fancy buckle."),
            goal=("Pařez za vozem", "The stump behind the cart")),
        hunt(("Vlk mezi vlky", "A Wolf Among Wolves"),
            ("Náš vlk je ze dřeva a plyšové dečky, ale opravdová smečka ho vzala mezi sebe a on jí teď velí. Jsou u vody. Zaženeš je, než mu někdo ukousne hlavu nebo ji pochválí a on tam zůstane navždy?",
             "Our wolf is made of wood and an old plush blanket, but a real pack took him in and now he's in charge. They're by the water. Drive them off before one of them bites his head off, or tells him how handsome he is and he stays for good."),
            ("Mám ho! Mluví na mě, jenže v rolích, které jsme nikdy nehráli. Kdo mu je, pro všechno na světě, napsal?",
             "I have him! He talks to me, but in lines we have never played. Who on earth has been writing them for him?"),
            enemy="wolf", count=4, champion=("Šedá tlapa", "Greypaw"), strength=1.8, goal=("Vlčí smečka u vody", "Wolf pack by the water")),
        gather(("Vytrhané listy Karkulky", "Pages Torn from Red Riding Hood"),
            ("Ze scénáře Karkulky někdo vyrval listy a rozházel je po louce. Posbírej je, ať vím, co vlkovi ten cizí hlas diktuje. Přečti mi každý, který najdeš.",
             "Someone tore pages out of the Red Riding Hood script and scattered them across the meadow. Gather them so I know what the strange voice is telling the wolf to say. Read me each one you find."),
            ("Na posledním listu stojí O Karkulce, která nepřišla. A v rohu je malá opona jako na plakátu ve vsi. Někdo na zadní stranu dopsal zastávku v horách. Asi nás tam čeká.",
             "The last page says Red Riding Hood Who Never Came. And there's a little curtain in the corner, just like on the village poster. Someone wrote the name of our stop in the mountains on the back. I think they're expecting us."),
            object="find_papers", prompt=("Sebrat list scénáře", "Pick up the script page"), notes=[
                ("Vlk tu přestane výt a začne mluvit. Připsáno cizí rukou.", "Here the wolf stops howling and starts talking. Added in a strange hand."),
                ("Babička tu nemá nic říkat. Odjakživa měla dlouhý monolog.", "Grandmother says nothing here. She always had a long speech."),
                ("Karkulka jde domů jinou cestou a nikdo jí neotevře.", "Red Riding Hood takes another road home and nobody opens the door.")],
            goal=("Listy scénáře na louce", "Script pages in the meadow")),
    ], guild=True)

    js.chain(2, person("Dřevorubkyně Hedvika Sekerka", "Hedwig Hatchet", "npc_villager"),
        ("Každý kmen ťuknu kloubem. Dutý nesvědčí ani o dřevu, ani o lidech.", "I rap every trunk with my knuckle. A hollow one says nothing good about wood or people."), [
        repair(("Buk přes vozovou cestu", "The Beech across the Cart Road"),
            ("Vítr shodil buk na cestu, po které má jet vůz divadla. Moje sestřenice na něj volá kouzlo, ale ono se hned zadrhne a buk leží dál. Pomoz jí.",
             "The wind has dropped a beech across the road the theatre cart must take. My cousin keeps casting at it, but it seizes up at once and the beech stays put. Help her."),
            by=person("Sestřenice Libuše", "Lisbet the Cousin", "npc_ada"), obstacle="log", prompt=("Opravit Libušino kouzlo", "Fix Lisbet's spell")),
        gather(("Na voze chybí dříví", "Short of Firewood"),
            ("V noci bude zima a divadlo si nemá čím přitopit. Posbírej polena, co se mi rozkutálela u polí, ať si loutkáři nemusí topit kulisami.",
             "It'll be cold tonight and the theatre has no firewood. Pick up the logs that rolled away by the fields so the puppeteers don't have to burn their scenery."),
            ("To bude stačit na tři večery. A jedno poleno si nechám, vypadá jako malý herec.",
             "That will last three evenings. I will keep one log, it looks like a little actor."),
            object="woodpile", prompt=("Sebrat polena", "Pick up the logs"), count=4, goal=("Rozmetaná polena", "Scattered logs")),
    ])

    js.chain(2, person("Hajný Lubor Stopař", "Lubor the Forester", "npc_guard"),
        ("Na ptáky hvízdám a oni mi odpovídají líp než lidi.", "I whistle at the birds and they answer better than people do."), [
        trial(("Runa na lesní pěšině", "The Rune on the Forest Path"),
            ("Po pěšině chodí vlk a pocestní a moje runa nepozná jednoho od druhého. Seřiď ji, ať vlka zastaví a pocestného pustí dál.",
             "Both a wolf and travellers use the path and my rune cannot tell one from the other. Set it so that it stops the wolf and lets travellers through."),
            prompt=("Seřídit runu na pěšině", "Tune the rune on the path"),
            own=task(("Vrať true jen tehdy, když je druh „vlk“. Pro pocestného, loutku i cokoli jiného vrať false.",
                      "Return true only when the kind is \"vlk\". Return false for a traveller, a puppet and anything else."),
                entry="zastavit",
                starter="function zastavit(druh) {\n    return druh === \"vlk\" || \"poutnik\";\n}\n",
                solution="function zastavit(druh) {\n    return druh === \"vlk\";\n}\n",
                tests=[show(["vlk"], True), show(["poutnik"], False), hide(["loutka"], False), hide([""], False)])),
        hunt(("Smečka bez spaní", "A Pack That Never Sleeps"),
            ("Smečka v noci vyje, jako by zkoušela divadelní hru. Já nespím, ptáci nespí, nikdo nespí. Vyžeň ty, co vyjí nejvíc.",
             "The pack howls at night as if it's rehearsing a play. I can't sleep, the birds can't sleep, nobody can sleep. Drive off the loudest ones."),
            ("Konečně ticho. Jenom jeden kos teď tiše opakuje větu o babičce.",
             "Quiet at last. Only one blackbird is now softly repeating a line about a grandmother."),
            enemy="wolf", count=3, object="event_stump", goal=("Doupě u pařezu", "The den by the stump")),
    ])

    js.chain(2, person("Včelařka Zdislava Medová", "Zdislava the Beekeeper", "npc_monk"),
        ("Včelám říkám dobré ráno šeptem, jinak se urazí.", "I whisper good morning to the bees, otherwise they take offence."), [
        defend(("Soudek pro mlsné vlky", "A Barrel for Peckish Wolves"),
            ("Vlci vyčenichali med v soudku. Myslí si snad, že se na něj chytá medvěd? Postav se k soudku a uhájej ho, než se vrátím pro úly.",
             "The wolves have sniffed out my barrel of honey. Do they think it's bait for a bear? Stand by the barrel and keep them off while I fetch the hives."),
            ("Soudek drží a med je celý. Jedna včela mi bzučí něco o oponě, ale to bude jen únava.",
             "The barrel held, and the honey's safe. One of the bees is buzzing something about a curtain, but it's probably just tired."),
            object="barrel", prompt=("Bránit soudek s medem", "Guard the honey barrel"),
            waves=[("wolf", 2), ("slime", 2), ("wolf", 3)], goal=("Soudek s medem", "Honey barrel")),
        delivery(("Med na chraplák", "Honey for a Hoarse Throat"),
            ("Kašpar po zkoušce skřípe jako nenamazané kolo. Odnes mu sklenici medu, ať vydrží alespoň do Města.",
             "Kaspar sounds like a squeaky wheel after rehearsal. Take him a jar of honey so his voice lasts at least until the City."),
            to=person("Kašpar u vozu", "Kaspar at the Cart", "npc_villager"), prompt=("Podat sklenici medu", "Hand over the jar of honey"),
            found=("Kašpar: Med! Děkuju. Vlk se ptá, jestli je i pro něj, a já mu vysvětluju, že dřevo nemlsá.", "Kaspar: Honey! Thank you. The wolf is asking whether some is for him, and I am explaining that wood does not nibble.")),
    ])

    js.chain(2, person("Houbař Alois Křemen", "Aloysius the Mushroom Picker", "npc_elder"),
        ("Houby nosím v klobouku. Košík si vzal pes.", "I carry my mushrooms in my hat. The dog took the basket."), [
        riddle(("Která houba do hrnce", "Which Mushroom for the Pot"),
            ("Vnuk mi napsal, co dělat s muchomůrkou, a já z toho mám špatný pocit. Přečti si jeho radu dřív, než ji uvařím, a řekni, co z ní vypadne.",
             "My grandson has written down what to do with a fly agaric and I have a bad feeling about it. Read his advice before I cook it and tell me what comes out."),
            by=person("Vnuk Oskar", "Oscar the Grandson", "npc_villager"),
            question=("Děda bude vařit podle toho, co program vypíše. Co to tedy bude?", "Grandad will cook by whatever the program prints. So what is it?"),
            code="""
const houba = "muchomurka";
let rada = "";
switch (houba) {
    case "muchomurka": rada += "zahodit ";
    case "hrib": rada += "vařit"; break;
    default: rada += "koukat";
}
console.log(rada);
""",
            answers=["zahodit vařit", "zahodit", "zahodit koukat", "vařit"],
            hint=("Podívej se, co se stane po prvním případu, když v něm chybí slovo pro ukončení.",
                  "See what happens after the first case when it has no word to stop it."),
            why=("Ano. Bez break se pokračuje do dalšího případu, proto muchomůrka skončí i v hrnci.",
                 "Yes. Without break it falls into the next case, so the fly agaric ends up in the pot as well."),
            thanks=("Vařit muchomůrku! Zapíšu si, že vnukovi se recepty svěřovat nemají.", "Cook a fly agaric! I shall note that grandsons are not to be trusted with recipes.")),
        cache(("Dědova truhlice na sušené houby", "Grandad's Mushroom Chest"),
            ("Truhlu se sušenými houbami mi obsadil vlk a lehl si na víko. Sežeň ho dolů a otevři zámek, než si vnuk naservíruje něco jiného, než měl.",
             "A wolf has claimed my chest of dried mushrooms and is lying on the lid. Get him off and open the lock before my grandson serves up something he should not."),
            ("Všechny houby tu jsou a ani jedna červená. Ten vlk asi vnukovu radu četl.",
             "All the mushrooms are there and not one red one. That wolf must have read my grandson's advice."),
            enemy="wolf", guards=1, prompt=("Uvolnit zámek truhlice", "Free the chest lock"), goal=("Truhlice s houbami", "The mushroom chest")),
    ])

    js.chain(2, person("Uhlíř Vojta Dým", "Voytek the Charcoal Burner", "npc_merchant"),
        ("Utírám si čelo rukávem, takže vypadám jako zebra.", "I wipe my brow with my sleeve, so I look like a zebra."), [
        cache(("Pokladnička za uhlí", "The Charcoal Money Box"),
            ("Loutkáři si vzali uhlí na lampy a já nechal peníze v pokladničce v lese. Obsadili ji vlci. Zámek je na účet podle pytlů. Od pěti pytlů dávám slevu dva zlaté.",
             "The puppeteers took charcoal for their lamps and I left the money in a box in the woods. Wolves have it now. The lock checks the bill. For five sacks or more I knock two gold off the total."),
            ("Sleva sedí přesně. Aspoň jeden účet v celém lese se nezměnil.",
             "The discount comes out exactly. At least one bill in the whole forest has not been rewritten."),
            enemy="wolf", guards=2, prompt=("Spočítat účet na zámku", "Work out the bill on the lock"), goal=("Pokladnička u milíře", "The money box by the kiln"),
            own=task(("Pytel uhlí stojí 4 zlaté. Od 5 pytlů výš je sleva 2 zlaté z celé ceny. Vrať cenu za daný počet pytlů.",
                      "A sack of charcoal costs 4 gold. From 5 sacks up there is a 2 gold discount on the total. Return the price for the given number of sacks."),
                entry="cena",
                starter="function cena(pytle) {\n    if (pytle > 5) { return pytle * 4 - 2; }\n    return pytle * 4;\n}\n",
                solution="function cena(pytle) {\n    if (pytle >= 5) { return pytle * 4 - 2; }\n    return pytle * 4;\n}\n",
                tests=[show([4], 16), show([5], 18), hide([0], 0), hide([9], 34)])),
        repair(("Balvan na uhlířově cestě", "The Boulder on the Charcoal Burner's Path"),
            ("Ze stráně se skutálel balvan a zatarasil mi cestu. Učedník na něj čaruje celé dopoledne, ale kámen se ani nepohne. Spravíš mu kouzlo?",
             "A boulder rolled down the slope and blocked my path. The apprentice has been casting at it all morning and it hasn't budged. Can you fix his spell?"),
            by=person("Učedník Jiřík", "Georgie the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Jiříkovo kouzlo", "Fix Georgie's spell")),
    ])
