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
             "The moment the curtain rises, endings that Ignác once threw away come crowding onto the stage. They want to be played instead of ours and they have borrowed skeletons and golems for it. Hold the stage so the play can, well, begin."),
            ("Scéna stojí! Kašpar vystoupil před oponu a uvítal diváky sám, vlastním hlasem, a zakoktal se jen dvakrát. Staré konce sedí potichu v zákulisí a poslouchají.",
             "The stage holds! Kaspar stepped before the curtain and welcomed the audience himself, in his own voice, and only stammered twice. The old endings sit quietly in the wings and listen."),
            object="banner_0", prompt=("Zvednout oponu a bránit scénu", "Raise the curtain and guard the stage"),
            waves=[("skeleton", 4), ("golem", 2), ("skeleton", 5), ("golem", 3)], goal=("Venkovní jeviště pro Radu", "Outdoor stage for the Council")),
        gather(("Listy popsané diváky", "Pages Annotated by the Audience"),
            ("Při té rvačce se listy se hrou rozletěly na nádvoří. Diváci je chytali a na každý někdo něco připsal. Posbírej je i s těmi přípisky. To je totiž, no, přesně to, oč nám šlo.",
             "During the scuffle the pages flew across the courtyard. The audience caught them and someone added a line to each one. Gather them, additions and all. That's, well, exactly what we were hoping for."),
            ("Čtyři listy a na každém cizí rukopis. Dřív bych to vyškrtala, teď to hrajeme přesně takhle, protože ta hra je i jejich.",
             "Four pages and somebody else's handwriting on each. I used to strike such things out, now we play them exactly so, because the play is theirs as well."),
            object="find_papers", prompt=("Sebrat list", "Pick up the page"), notes=[
                ("Stařešina z vesnice: Ať pekař nemlčí a zeptá se hvězdy sám.", "The village elder: Let the baker speak up and ask the star himself."),
                ("Hajný z lesa: Vlk ať na konci najde svoje nitě.", "The forester: Let the wolf find his strings in the end."),
                ("Kuchařka z Akademie: Do druhého dějství patří polévka.", "The cook from the Academy: The second act needs soup."),
                ("Někdo bez podpisu: Tichou lahvičku tam nechte.", "Someone left no signature: Keep the silent bottle in."),
            ],
            goal=("Listy na nádvoří", "Pages in the courtyard")),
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
            ("Dohráli jsme a jeviště ještě stojí. Na plakátu zbývá prázdný řádek a tentokrát to dořeknu celé: Tu hru jsme dohráli my a napsal ji Ignác Opona. Tečka. Dones mu plakát, ať to má černé na bílém.",
             "We finished the play and the stage is still standing. There's a blank line on the poster and this time I'll finish the sentence: We performed this play, and Ignác Curtain wrote it. Full stop. Take him the poster so he has it in black and white."),
            to=person("Ignác v poslední řadě", "Ignác in the Back Row", "npc_elder"), prompt=("Podat plakát", "Hand over the poster"),
            found=("Ignác dlouho čte jediný řádek. Pak si sundá kabát z plakátů, vytáhne z podšívky jiskru z první opony a podá ti ji: Tu jsem nechtěl dát nikomu. Teď už ji mám komu.",
                   "Ignác spends a long while on one single line. Then he takes off the coat of posters, draws the spark of the first curtain from its lining and holds it out to you: I never wanted to give this to anyone. Now I have someone to give it to.")),
    ], guild=True)

    js.chain(17, person("Herold Servác Trubka", "Cyril Horn the Herald", "npc_messenger"),
        ("Ohlašuju každého, kdo vejde. Kočku taky.", "I announce everyone who comes in. Cats too."), [
        hunt(("Skřeti na pozvánkách", "Goblins with the Invitations"),
            ("Skřeti ukradli svazek pozvánek a nádvoří teď vládne ten s korunkou z obálek. Bez pozvánky nikoho neohlásím a Rada mi to neodpustí. Zažeň je.",
             "Goblins stole a bundle of invitations and the one with a crown of envelopes now rules the courtyard. I can't announce anyone without an invitation, and the Council won't forgive that. Drive them off."),
            ("Pozvánky jsou zpátky, jen ohryzané. Ohlásím je jako starodávné, to Rada ráda.",
             "The invitations are back, merely gnawed. I shall announce them as ancient, the Council likes that."),
            enemy="goblin", count=4, champion=("Obálkový Král", "The Envelope King"), strength=3.8, object="banner_2", goal=("Nádvoří s pozvánkami", "Courtyard with the invitations")),
        delivery(("Program s velkými písmeny", "A Programme in Large Letters"),
            ("Rádce Nepomuk vidí na malé písmo jen s nosem na papíře. Na premiéře by tak viděl jen první řádek a zbytek by si vymyslel. Dones mu program s velkými písmeny.",
             "Councillor Nepomuk can only read small print with his nose on the page. At the premiere he would see the first line and invent the rest. Take him a programme in large letters."),
            to=person("Rádce Nepomuk", "Councillor Nepomuk", "npc_elder"), prompt=("Podat program", "Hand over the programme"),
            found=("Nepomuk: Poslední replika tu není? To já na Radě zažívám pořád. Tentokrát ji aspoň uslyším z první řady.", "Nepomuk: The last line isn't here? Happens all the time at Council. At least this time I'll hear it from the front row.")),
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
        repair(("Vůz s křesly na nádvoří", "A Cart of Chairs in the Courtyard"),
            ("Vůz s křesly pro rádce se zasekl na nádvoří a nikdo z publika se kolem něj neprotáhne. Kočí ho zkouší kouzlem posunout, ale něco popletl. Pomůžeš mu?",
             "The cart with the councillors' chairs has got stuck in the courtyard and nobody in the audience can squeeze past. The driver tries to move it with a spell, but he's got something muddled. Can you help him?"),
            by=person("Kočí Ferdinand", "Ferdinand the Driver", "npc_villager"), obstacle="cart", prompt=("Opravit Ferdinandovo kouzlo", "Fix Ferdinand's spell")),
        scout(("Kdo čeká u zadní lampy", "Who's Waiting by the Back Lamp?"),
            ("U zadní lampy někdo postává a já od vstupu neodejdu ani kvůli zemětřesení. Podívej se, kdo tam čeká, a proč ještě nepřišel dovnitř.",
             "Someone's lingering by the back lamp and I wouldn't leave the entrance for an earthquake. See who's waiting and why they haven't come in."),
            ("Jsou to lidé z celé naší cesty! Prý nás cestou leccos naučili a chtějí vidět, jak to dopadne. Pustím je. Bez udání důvodu, poprvé v životě.",
             "They are folk from all along our road! They say they taught us a thing or two and want to see how it turns out. I shall let them in. Without asking why, for the first time in my life."),
            object="lantern_post", prompt=("Podívat se k zadní lampě", "Check the back lamp"),
            found=("U lampy stojí stařešina z vesnice, mudrc z hor a lidé z bažiny s květinami v rukou.",
                   "The village elder, the mountain sage and people from the swamp are waiting by the lamp, flowers in hand."),
            goal=("Zadní lampa u nádvoří", "Back lamp by the courtyard")),
    ])

    js.chain(17, person("Pečetník Arnošt Vosk", "Ernest Wax the Sealer", "npc_smith"),
        ("Na každou listinu patří pečeť a na každou pečeť trocha trpělivosti.", "Every document needs a seal and every seal needs a little patience."), [
        repair(("Balvan před pečetníkem", "A Boulder in the Seal Maker's Way"),
            ("Balvan mi zatarasil cestu a já potřebuju odnést vosk k peci. Tovaryš ho zkouší kouzlem odsunout, jenže něco v něm spletl. Pomůžeš mu?",
             "A boulder has blocked my route and I need to carry the wax to the furnace. My apprentice tries to move it with a spell, but he got something wrong. Can you help him?"),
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
            object="find_herbs", prompt=("Natrhat květiny", "Pick the flowers"), count=4, goal=("Květiny u nádvoří", "Flowers by the courtyard")),
        scout(("Komu je mezi stromy tma", "Who's in the Dark Among the Trees?"),
            ("Mezi stromy někdo šeptá a já se bojím jít sama, je tam černo. Podívej se ty. Kdyby to byl drak, řekni mu, že přijdu později.",
             "Someone's whispering among the trees and I'm afraid to go alone. It's so dark there. Go and look for me. If it's a dragon, tell it I'll come later."),
            ("Vendelín! Sám, potmě a schválně. Říkal, že si tu tmu nejdřív ohmatá, aby ji na jevišti znal. Pak mi dal lucernu a řekl, ať ji nerozsvěcuju.",
             "Wendel! Alone, in the dark and on purpose. He said he is getting to know the dark before he meets it on stage. Then he gave me a lantern and told me not to light it."),
            object="event_lantern", prompt=("Prohlédnout zhasnutou lucernu", "Inspect the unlit lantern"),
            found=("U zhasnuté lucerny sedí Vendelín se zavřenýma očima a polohlasem si opakuje repliku.",
                   "Wendel sits by the unlit lantern with his eyes shut, quietly repeating a line."),
            goal=("Zhasnutá lucerna mezi stromy", "Unlit lantern among the trees")),
    ])
