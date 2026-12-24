"""Putovní divadlo Jiskra, oblast 17: Síň Rady. Premiéra před Radou a jméno, které na plakátu vždycky chybělo."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")


def fill(js):
    js.main("r17_main", ("Premiéra před Radou", "The Premiere before the Council"),
        ("Rada mágů zasedá v Síni Mistrů a chce vidět mistrovské dílo celé, od první opony po poslední repliku. Kdo chce titul Arcimága, ukáže, že umí z malých dílů složit jeden pořádný celek. "
         "Mistrová Vela ti pomůže s prvními díly a soubor s koncem, který nikdo předem nenapsal.",
         "The Mage Council sits in the Hall of Masters and wants to see a masterwork in full, from the first curtain to the last line. Whoever seeks the title of Archmage shows they can build one proper whole from small parts. "
         "Mistress Vela helps you with the first pieces and the company helps with an ending nobody wrote in advance."))

    js.chain(17, BARA, ("Za chvíli začínáme a já mám v hlavě jen, no, no, úplně všechno.",
                        "We start any moment and all I have in my head is, well, well, absolutely everything."), [
        defend(("Staré konce za oponou", "Old Endings behind the Curtain"),
            ("Sotva se zvedne opona, z jeviště se derou konce, které Ignác kdysi zahodil. Chtějí se hrát místo toho našeho a vzaly si na to kostry a golemy. Ubraň scénu, ať ta hra vůbec, no, začne.",
             "The moment the curtain rises, endings that Ignac once threw away come crowding onto the stage. They want to be played instead of ours and they have borrowed skeletons and golems for it. Hold the stage so the play can, well, begin."),
            ("Scéna stojí! Kašpar vystoupil před oponu a uvítal diváky sám, vlastním hlasem, a zakoktal se jen dvakrát. Staré konce sedí potichu v zákulisí a poslouchají.",
             "The stage holds! Kaspar stepped before the curtain and welcomed the audience himself, in his own voice, and only stammered twice. The old endings sit quietly in the wings and listen."),
            object="banner_0", prompt=("Zvednout oponu a bránit scénu", "Raise the curtain and guard the stage"),
            waves=[("skeleton", 4), ("golem", 2), ("skeleton", 5), ("golem", 3)], goal=("Jeviště v Síni Mistrů", "The stage in the Hall of Masters")),
        gather(("Listy z hlediště", "Pages from the Audience"),
            ("Při té rvačce se listy se hrou rozletěly do hlediště a diváci si je nechali na klíně. Posbírej je zpátky. Každý tam už něco připsal a to taky chci, protože, no, o to nám šlo.",
             "In the scuffle the pages of the play flew out into the audience and people kept them on their laps. Bring them back. Each of them has scribbled something on theirs and I want that too, because, well, that was the point."),
            ("Čtyři listy a na každém cizí rukopis. Dřív bych to vyškrtala, teď to hrajeme přesně takhle, protože ta hra je i jejich.",
             "Four pages and somebody else's handwriting on each. I used to strike such things out, now we play them exactly so, because the play is theirs as well."),
            object="crate", prompt=("Sebrat list", "Pick up the page"), notes=[
                ("Stařešina z první vesnice: Ať pekař nemlčí a zeptá se hvězdy sám.", "The elder from the first village: Let the baker speak up and ask the star himself."),
                ("Hraničářka z lesa: Vlk ať na konci najde svoje nitě.", "The ranger from the forest: Let the wolf find his threads in the end."),
                ("Kuchařka z Akademie: Do druhého dějství patří polévka.", "The cook from the Academy: The second act needs soup."),
                ("Někdo z poslední řady, bez podpisu: Nechte tam tu bramboru.", "Somebody in the back row, unsigned: Leave the potato in.")],
            goal=("Listy v hledišti", "Pages in the audience")),
        riddle(("Napovídá Echo", "Echo Prompts"),
            ("Vendelín drží scénu v úplné tmě a Šeptal sedí v hledišti, protože chce jednou vidět jeviště zepředu. Napovídám tedy já. Než něco řeknu, musím vědět, kdo už mluvil a kolikrát.",
             "Wendel is holding the stage in total darkness and Whisper sits among the audience, because for once he wants to see it from the front. So I am prompting. Before I say anything I need to know who has spoken and how often."),
            by=person("Loutka Echo", "Echo the Puppet", "npc_ada"),
            question=("Co program napíše na lístek pro nápovědu?", "What does the program write on the prompter's slip?"),
            code="""
const repliky = new Map();
const rekni = (kdo) =>
  repliky.set(kdo, (repliky.get(kdo) ?? 0) + 1);
for (const kdo of ["Echo", "Vendelín", "Echo", "Bára"]) {
  rekni(kdo);
}
console.log(`${repliky.size} ${repliky.get("Echo")}`);
""",
            answers=["3 2", "4 2", "3 1", "4 1"],
            hint=("Stejný klíč se v mapě neopakuje, jen se mu mění hodnota. Vlastnost size počítá klíče.", "A key does not repeat in a map, only its value changes. The size property counts keys."),
            why=("Ano. Mluvili tři a Echo dvakrát.", "Yes. Three of them spoke and Echo spoke twice."),
            thanks=("Mluvili tři a já dvakrát. Tak teď jsi na řadě, Vendelíne. Já stojím vedle tebe. Já.", "Three have spoken and I twice. So it is your turn now, Wendel. I am standing beside you. I am.")),
        delivery(("Jméno na plakát", "A Name on the Poster"),
            ("Dohráli jsme a sál stojí. Na plakátu zbývá prázdný řádek a tentokrát to dořeknu celé: Tu hru jsme dohráli my a napsal ji Ignác Opona. Tečka. Dones mu ten plakát, ať to má černé na bílém.",
             "We finished and the hall is on its feet. One line on the poster is still blank and this time I shall say it all: We played this to the end and it was written by Ignac Curtain. Full stop. Take him the poster so he has it in black and white."),
            to=person("Ignác v poslední řadě", "Ignac in the Back Row", "npc_elder"), prompt=("Podat plakát", "Hand over the poster"),
            found=("Ignác dlouho čte jediný řádek. Pak si sundá kabát z plakátů, vytáhne z podšívky jiskru z první opony a podá ti ji: Tu jsem nechtěl dát nikomu. Teď už ji mám komu.",
                   "Ignac spends a long while on one single line. Then he takes off the coat of posters, draws the spark of the first curtain from its lining and holds it out to you: I never wanted to give this to anyone. Now I have someone to give it to.")),
    ], guild=True)

    js.chain(17, person("Herold Servác Trubka", "Cyril Horn the Herald", "npc_messenger"),
        ("Ohlašuju každého, kdo vejde. Kočku taky.", "I announce everyone who comes in. Cats too."), [
        hunt(("Goblini na pozvánkách", "Goblins on the Invitations"),
            ("Goblini ukradli svazek pozvánek a vchodu teď vládne ten s korunkou z obálek. Bez pozvánky nikoho neohlásím, a jestli za to můžou goblini, Rada mi to neodpustí. Zažeň je.",
             "Goblins have stolen a bundle of invitations and one with a crown made of envelopes now rules the doorway. I announce nobody without an invitation, and if goblins are to blame the Council will not forgive me. Drive them off."),
            ("Pozvánky jsou zpátky, jen ohryzané. Ohlásím je jako starodávné, to Rada ráda.",
             "The invitations are back, merely gnawed. I shall announce them as ancient, the Council likes that."),
            enemy="goblin", count=4, champion=("Obálkový Král", "The Envelope King"), strength=3.8, object="banner_2", goal=("Vchod do Síně", "The entrance to the Hall")),
        delivery(("Program s velkými písmeny", "A Programme in Large Letters"),
            ("Rádce Nepomuk vidí na malé písmo jen s nosem na papíře. Na premiéře by tak viděl jen první řádek a zbytek by si vymyslel. Dones mu program s velkými písmeny.",
             "Councillor Nepomuk can only read small print with his nose on the page. At the premiere he would see the first line and invent the rest. Take him a programme in large letters."),
            to=person("Rádce Nepomuk", "Councillor Nepomuk", "npc_elder"), prompt=("Podat program", "Hand over the programme"),
            found=("Nepomuk: Konec, který nikdo nenapsal? To já na Radě zažívám pořád, ale nikdy tak hezky.", "Nepomuk: An ending nobody wrote? I get those in Council all the time, though never so nicely.")),
    ])

    js.chain(17, person("Písařka Ludovika Brk", "Louisa Quill the Scribe", "npc_teacher"),
        ("Zapíšu všechno. Kašel taky, ten má v zápisu svoje místo.", "I record everything. Coughs too, they have their own place in the record."), [
        cache(("Truhla s hlasy rádců", "The Chest of Councillors' Votes"),
            ("Hlasovací lístky rádců leží v truhle a golem si na ni sedl a tvrdí, že počítá. Zámek chce vědět, kolik bylo ano a kolik ne. Zažeň ho, než Rada začne hlasovat podruhé.",
             "The councillors' ballots lie in a chest and a golem has sat on it claiming to count. The lock wants to know how many said yes and how many said no. Drive him off before the Council votes a second time."),
            ("Výsledek je zapsaný. Jeden lístek měl na sobě místo ano srdíčko, to zapíšu do poznámek a tvářit se budu vážně.",
             "The result is recorded. One ballot had a heart instead of a yes, I shall put that in the notes and keep a straight face."),
            enemy="golem", guards=2, prompt=("Sečíst hlasy na zámku", "Count the votes on the lock"), goal=("Truhla s lístky", "The ballot chest"),
            own=task(("Dostaneš seznam hlasů, každý je \"ano\" nebo \"ne\". Vrať text s počtem ano a ne oddělený dvojtečkou, třeba 2:1.",
                      "You get a list of votes, each \"ano\" or \"ne\". Return text with the count of ano and ne split by a colon, such as 2:1."),
                entry="vysledek",
                starter="function vysledek(hlasy) {\n    return hlasy.filter((h) => h === \"ano\").length;\n}\n",
                solution="function vysledek(hlasy) {\n    const ano = hlasy.filter((h) => h === \"ano\").length;\n    return `${ano}:${hlasy.length - ano}`;\n}\n",
                tests=[show([["ano", "ne", "ano"]], "2:1"), show([["ne"]], "0:1"), hide([[]], "0:0"), hide([["ano", "ano"]], "2:0")])),
        riddle(("Čistopis zápisu", "The Fair Copy"),
            ("Můj učedník udělal čistopis a tvrdí, že tím přepsal i původní zápis. Mně se to nezdá. Přečti si to a řekni, co program doopravdy vypíše.",
             "My apprentice made a fair copy and claims that rewrote the original record too. I doubt it. Read it and tell me what the program really prints."),
            by=person("Učedník Vítek", "Vitek the Apprentice", "npc_villager"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
const zapis = { hra: "Pekař a hvězda", konec: "?" };
const cisty = { ...zapis, konec: "šťastný" };
console.log(`${zapis.konec} ${cisty.konec} ${cisty.hra}`);
""",
            answers=["? šťastný Pekař a hvězda", "šťastný šťastný Pekař a hvězda", "? ? Pekař a hvězda", "? šťastný undefined"],
            hint=("Tři tečky zkopírují vlastnosti do nového objektu. Co je napsané za nimi, má poslední slovo.", "Three dots copy the properties into a new object. What is written after them has the last word."),
            why=("Ano. Původní zápis zůstal, čistopis má nový konec a název hry po předloze.", "Yes. The original stayed, the copy has a new ending and the title from the original."),
            thanks=("Takže kopie je kopie. Tak já si ten původní otazník nechám, hodí se na poznámky.", "So a copy is a copy. I shall keep the original question mark, it suits my notes.")),
    ])

    js.chain(17, person("Vrátná Dorota Zámková", "Dorothy Latch the Porter", "npc_guard"),
        ("Kdo jde dovnitř, ať řekne proč. Kdo jde ven, taky.", "Whoever goes in, say why. Whoever goes out, too."), [
        repair(("Vůz s křesly před dveřmi", "The Cart of Chairs at the Door"),
            ("Vůz s křesly pro rádce se zasekl přímo ve vchodu a za ním stojí celé publikum. Kočí ho zkouší kouzlem pohnout, ale něco v něm popletl. Pomůžeš mu?",
             "The cart with the councillors' chairs is jammed right in the doorway and the whole audience stands behind it. The driver tries to shift it with a spell but has muddled something in it. Will you help him?"),
            by=person("Kočí Ferdinand", "Ferdinand the Driver", "npc_villager"), obstacle="cart", prompt=("Opravit Ferdinandovo kouzlo", "Fix Ferdinand's spell")),
        scout(("Kdo klepe na zadní vrátka", "Who Knocks at the Back Gate"),
            ("Někdo klepe na zadní vrátka a já od předních neodejdu ani kvůli zemětřesení. Podívej se, kdo to je, a proč nejde předem.",
             "Someone is knocking at the back gate and I would not leave the front one for an earthquake. See who it is and why they will not come round."),
            ("Jsou to lidé z celé naší cesty! Prý nás cestou leccos naučili a chtějí vidět, jak to dopadne. Pustím je. Bez udání důvodu, poprvé v životě.",
             "They are folk from all along our road! They say they taught us a thing or two and want to see how it turns out. I shall let them in. Without asking why, for the first time in my life."),
            object="lantern_post", prompt=("Posvítit na vrátka", "Light up the back gate"),
            found=("Za vrátky stojí stařešina z vesnice, mudrc z hor a lidé z bažiny s květinami v rukou.",
                   "Behind the gate stand the village elder, the sage from the mountains and folk from the swamp with flowers in their hands."),
            goal=("Zadní vrátka", "The back gate")),
    ])

    js.chain(17, person("Pečetník Arnošt Vosk", "Ernest Wax the Sealer", "npc_smith"),
        ("Na každou listinu patří pečeť a na každou pečeť trocha trpělivosti.", "Every document needs a seal and every seal needs a little patience."), [
        repair(("Balvan nad pecí s voskem", "The Boulder over the Wax Stove"),
            ("Do dílny se propadl kus stropu a leží na peci, kde se ohřívá vosk. Tovaryš ho zkouší kouzlem odsunout, jenže něco v něm spletl. Pomůžeš mu?",
             "A lump of ceiling has fallen into the workshop and rests on the stove where the wax warms. My journeyman tries a spell to shift it but got something in it wrong. Will you help him?"),
            by=person("Tovaryš Metoděj", "Method the Journeyman", "npc_monk"), obstacle="rock_big", prompt=("Opravit Metodějovo kouzlo", "Fix Method's spell")),
        cache(("Pečetidlo Rady", "The Council Seal"),
            ("Pečetidlo, bez kterého není titul platný, leží v truhle a brouci ji ohlodávají, protože voní po vosku. Zažeň je a otevři ji dřív, než vyryjí erb po svém.",
             "The seal without which no title is valid lies in a chest and bugs are gnawing it because it smells of wax. Drive them off and open it before they carve their own crest."),
            ("Pečetidlo je celé. Jen erb má teď jednu dírku navíc, budeme tomu říkat hvězda.",
             "The seal is whole. The crest has one extra hole now, we shall call it a star."),
            enemy="bug", guards=4, goal=("Truhla s pečetidlem", "The seal chest")),
    ])

    js.chain(17, person("Vnučka rádce Madlenka", "Maddie the Councillor's Grandchild", "npc_villager"),
        ("Chci vidět každou loutku zblízka. A pak ještě jednou.", "I want to see every puppet close up. And then once more."), [
        gather(("Kytka pro loutky", "A Bunch for the Puppets"),
            ("Po představení dávají lidi květiny hercům a na loutky se zapomíná. Natrhej se mnou květiny, ať je každá dostane.",
             "After a show people give flowers to the players and forget the puppets. Pick flowers with me so every puppet gets some."),
            ("Kytka je velká jako já. Nejvíc dostane Echo, protože mi zamávala první.",
             "The bunch is as big as me. Echo gets the most, because she waved to me first."),
            object="flowerbed", prompt=("Natrhat květiny", "Pick the flowers"), count=4, goal=("Záhony před Síní", "Flower beds outside the Hall")),
        scout(("Komu je pod jevištěm tma", "Who Sits in the Dark"),
            ("Pod jevištěm někdo šeptá a já se bojím jít sama, je tam černo. Podívej se ty. Kdyby to byl drak, tak mu řekni, že přijdu později.",
             "Someone is whispering under the stage and I am afraid to go alone, it is pitch black there. You look. If it is a dragon, tell it I will come later."),
            ("Vendelín! Sám, potmě a schválně. Říkal, že si tu tmu nejdřív ohmatá, aby ji na jevišti znal. Pak mi dal lucernu a řekl, ať ji nerozsvěcuju.",
             "Wendel! Alone, in the dark and on purpose. He said he is getting to know the dark before he meets it on stage. Then he gave me a lantern and told me not to light it."),
            object="event_cargo", prompt=("Nahlédnout pod jeviště", "Peek under the stage"),
            found=("Pod jevištěm sedí Vendelín se zavřenýma očima a polohlasem si opakuje repliku.",
                   "Under the stage sits Wendel with his eyes shut, repeating a line under his breath."),
            goal=("Pod jevištěm", "Under the stage")),
    ])
