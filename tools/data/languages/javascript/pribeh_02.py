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
            ("Po premiéře na plakátu chyběl pekař a teď mi chybí vlk z Karkulky. Visel na háku vzadu za vozem a ráno tam zbyly jen nitě. "
             "Podívej se, jestli se přetrhly, nebo je někdo ustřihl. Já se bojím, že ho to bolelo.",
             "After the premiere the baker vanished from the poster, and now the wolf from Red Riding Hood is missing from me. He hung on a hook behind the cart and this morning only his threads were left. "
             "Look whether they snapped or somebody cut them. I am afraid it hurt him."),
            ("Rovný střih nůžkami. To nikdo z nás neudělá, naše nůžky jsou tupé od doby, co s nimi Vendelín stříhal dráty.",
             "A clean cut with scissors. None of us would do that, our shears have been blunt since Wendel clipped wire with them."),
            object="event_stump", prompt=("Prohlédnout pařez s nitěmi", "Look at the stump with the threads"),
            found=("Na pařezu leží šest nití s rovným střihem a vedle nich otisk boty s ozdobnou přezkou.",
                   "Six threads lie on the stump, cleanly cut, and beside them is the print of a boot with a fancy buckle."),
            goal=("Pařez za vozem", "The stump behind the cart")),
        hunt(("Vlk mezi vlky", "A Wolf Among Wolves"),
            ("Náš vlk je ze dřeva a plyšové dečky, ale skutečná smečka ho přijala mezi sebe a on jí teď velí. Jsou u brodu. "
             "Zaženeš je, než mu někdo z nich ukousne hlavu nebo ji pochválí a on tam zůstane navždy?",
             "Our wolf is made of wood and a plush rug, yet a real pack has taken him in and he now gives the orders. They are by the ford. "
             "Drive them off before one of them bites his head off, or praises him and he stays for good."),
            ("Mám ho! Mluví na mě, jenže v rolích, které jsme nikdy nehráli. Kdo mu je, pro všechno na světě, napsal?",
             "I have him! He talks to me, but in lines we have never played. Who on earth has been writing them for him?"),
            enemy="wolf", count=4, champion=("Šedá tlapa", "Greypaw"), strength=1.8, goal=("Smečka u brodu", "The pack by the ford")),
        gather(("Listy z větví", "Pages in the Branches"),
            ("Ze scénáře Karkulky někdo vyrval listy a rozházel je po lese. Posbírej je, ať vím, co mu ten druhý diktuje, a přečti mi nahlas každý, na který narazíš.",
             "Somebody has torn pages out of the Red Riding Hood script and scattered them through the woods. Gather them so I know what the other one is dictating, and read me each one you come across."),
            ("Poslední strana zní O Karkulce, která nepřišla. A na rohu stojí nakreslená malá opona, jako u truhličky ve vsi. Vydáme se do hor, někdo nás tam zve.",
             "The last page reads Red Riding Hood Who Never Came. In the corner is a little drawn curtain, like the one on the chest in the village. We are off to the mountains, somebody is inviting us there."),
            object="event_lectern", prompt=("Sebrat list scénáře", "Pick up the script page"), notes=[
                ("Vlk tu přestane výt a začne mluvit. Připsáno cizí rukou.", "Here the wolf stops howling and starts talking. Added in a strange hand."),
                ("Babička tu nemá nic říkat. Odjakživa měla dlouhý monolog.", "Grandmother says nothing here. She always had a long speech."),
                ("Karkulka jde domů jinou cestou a nikdo jí neotevře.", "Red Riding Hood takes another road home and nobody opens the door.")],
            goal=("Roztroušené listy", "The scattered pages")),
    ], guild=True)

    js.chain(2, person("Dřevorubkyně Hedvika Sekerka", "Hedwig Hatchet", "npc_villager"),
        ("Každý kmen ťuknu kloubem. Dutý nesvědčí ani o dřevu, ani o lidech.", "I rap every trunk with my knuckle. A hollow one says nothing good about wood or people."), [
        repair(("Buk přes vozovou cestu", "The Beech across the Cart Road"),
            ("Vítr shodil buk na cestu, po které má jet vůz divadla. Moje sestřenice na něj volá kouzlo, ale to se rozhodne přesně naopak, než má. Pomoz jí.",
             "The wind has dropped a beech across the road the theatre cart must take. My cousin keeps casting at it, but the spell decides exactly the opposite of what it should. Help her."),
            by=person("Sestřenice Libuše", "Lisbet the Cousin", "npc_ada"), obstacle="log", prompt=("Opravit Libušino kouzlo", "Fix Lisbet's spell")),
        gather(("Na voze chybí dříví", "Short of Firewood"),
            ("V noci bude v lese zima a divadlo si nemá čím přitopit. Posbírej polena, co mi vítr rozmetal po mýtině, ať si loutkáři nepodpálí kulisy.",
             "It gets cold in the woods at night and the theatre has nothing to burn. Gather the logs the wind scattered over the clearing, so the puppeteers do not set their scenery alight."),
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
        hunt(("Vlčí noční zkouška", "The Night Rehearsal of Wolves"),
            ("Od té doby, co vaše divadlo hraje, smečka v noci vyje repliky. Já nespím, ptáci nespí, nikdo nespí. Vyžeň ty, co vyjí nejvíc.",
             "Ever since your theatre started performing, the pack howls lines at night. I do not sleep, the birds do not sleep, nobody sleeps. Drive out the loudest ones."),
            ("Konečně ticho. Jenom jeden kos teď tiše opakuje větu o babičce.",
             "Quiet at last. Only one blackbird is now softly repeating a line about a grandmother."),
            enemy="wolf", count=3, object="event_stump", goal=("Doupě u pařezu", "The den by the stump")),
    ])

    js.chain(2, person("Včelařka Zdislava Medová", "Zdislava the Beekeeper", "npc_monk"),
        ("Včelám říkám dobré ráno šeptem, jinak se urazí.", "I whisper good morning to the bees, otherwise they take offence."), [
        defend(("Úly a hladoví diváci", "Hives and Hungry Guests"),
            ("Vlci přišli na med, protože se prý dneska hraje o medvědovi. Já žádnou takovou hru neviděla, ale úly ti svěřím. Ubraň je, dokud včely neusnou.",
             "Wolves have come for the honey because apparently tonight's play is about a bear. I never saw any such play, but I am trusting you with the hives. Hold them until the bees fall asleep."),
            ("Včely spí a plást je celý. Ještě mi jedna bzučí něco o oponě, ale to bude jen únava.",
             "The bees are asleep and the comb is whole. One is still buzzing something about a curtain, but that must be tiredness."),
            object="event_nest", prompt=("Zapálit kadidlo a bránit úly", "Light the smoker and guard the hives"),
            waves=[("wolf", 2), ("slime", 2), ("wolf", 3)], goal=("Úly na mýtině", "The hives in the clearing")),
        delivery(("Med na chraplák", "Honey for a Hoarse Throat"),
            ("Loutkáři po zkoušce skřípou jako nenamazaná kola. Odnes mu sklenici medu, ať vydrží alespoň do Města.",
             "The puppeteer is creaking like an ungreased wheel after rehearsal. Take him a jar of honey so he lasts at least until the City."),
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
            ("Loutkáři si vzali uhlí na lampy a peníze jsem nechal v pokladničce u milíře. Obsadili ji vlci, a zámek je na účet podle pytlů. Od pěti pytlů dávám slevu dva zlaté.",
             "The puppeteers took charcoal for their lamps and I left the money in a box by the kiln. Wolves have it now, and the lock works on the bill by the sack. From five sacks up I knock two gold off."),
            ("Sleva sedí přesně. Aspoň jeden účet v celém lese se nezměnil.",
             "The discount comes out exactly. At least one bill in the whole forest has not been rewritten."),
            enemy="wolf", guards=2, prompt=("Spočítat účet na zámku", "Work out the bill on the lock"), goal=("Pokladnička u milíře", "The money box by the kiln"),
            own=task(("Pytel uhlí stojí 4 zlaté. Od 5 pytlů výš je sleva 2 zlaté z celé ceny. Vrať cenu za daný počet pytlů.",
                      "A sack of charcoal costs 4 gold. From 5 sacks up there is a 2 gold discount on the total. Return the price for the given number of sacks."),
                entry="cena",
                starter="function cena(pytle) {\n    if (pytle > 5) { return pytle * 4 - 2; }\n    return pytle * 4;\n}\n",
                solution="function cena(pytle) {\n    if (pytle >= 5) { return pytle * 4 - 2; }\n    return pytle * 4;\n}\n",
                tests=[show([4], 16), show([5], 18), hide([0], 0), hide([9], 34)])),
        repair(("Balvan před milířem", "The Boulder before the Kiln"),
            ("Ze stráně se skutálel balvan a zavalil cestu k milíři. Učedník na něj čaruje celé dopoledne, ale podmínka v kouzle se mu pořád plete. Spraví ji někdo?",
             "A boulder has rolled down the slope and blocked the way to the kiln. The apprentice has been casting at it all morning, but the condition in his spell keeps getting muddled. Will somebody set it right?"),
            by=person("Učedník Jiřík", "Georgie the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Jiříkovo kouzlo", "Fix Georgie's spell")),
    ])
