"""Bratrstvo Hlubiny, oblast 16: Čtrnáctka si poprvé něco půjčí a v Akademii najde výkres s prázdným místem (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

CTRNACTKA = person("Čtrnáctka", "Fourteen", "npc_knight")
LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
OTAKAR = person("Docent Otakar", "Lecturer Oscar", "npc_teacher")


def fill(c):
    c.main("r16_main", ("Smím si půjčit?", "May I Borrow?"),
        ("Šachta číslo 16 vede pod Akademii, kde se staré zápisy učí znovu a líp. Čtrnáctka se tu chce naučit, jak si od stroje půjčovat a vracet, "
         "a proto se ptá víc, než kdy dřív. Děkanka Moderna nás přijme, když studentům pomůžeme.",
         "Shaft number 16 runs beneath the Academy, where old writings are learnt anew and better. Fourteen wants to learn how to borrow from the machine "
         "and give back, and so it asks more than ever before. Dean Moderna will take us in once we help her students."))

    c.chain(16, CTRNACTKA, ("DOTAZ: smím se na něco zeptat? DOTAZ: už se ptám?", "QUERY: may I ask something? QUERY: am I asking already?"), [
        delivery(("Půjčené kladivo", "The Borrowed Hammer"),
            ("Dnes jsem si poprvé sama něco půjčila: Ludmilino kladivo. Slíbila jsem, že ho do setmění vrátím. DOTAZ: "
             "doneseš jí ho? Ještě jí to nedokážu říct do očí.",
             "Today I borrowed something myself for the first time: Ludmila's hammer. I promised to return it by "
             "dusk. QUERY: will you take it to her? I can't quite face her yet."),
            to=LUDMILA, prompt=("Vrátit kladívko", "Return the hammer"),
            found=("Ludmila potěžká kladívko. „Vrácené a umyté. To umí málokdo. Řekni Čtrnáctce, že si ho může půjčit znovu, když se zeptá.“",
                   "Ludmila weighs the hammer in her hand. \"Returned and washed. Few manage that. Tell Fourteen it may borrow it again, so long as it asks.\"")),
        cache(("Příznaky kamenů", "The Stone Flags"),
            ("V akademické skříni má každý kámen svůj přepínač: půjčený, nebo doma. Zámek se ptá na jeden konkrétní "
             "kámen. Kolem jsou brouci. DOTAZ: vyženeš je a otevřeš?",
             "Each stone has a switch in the Academy's cabinet: out on loan or back home. The lock asks about one "
             "stone in particular. There are beetles round it. QUERY: will you drive them off and open it?"),
            ("Skříň říká, že všechny kameny jsou doma kromě jednoho. DOTAZ: kterého? ODPOVĚĎ skříně: „strážce“.",
             "The cabinet says every stone is home but one. QUERY: which one? The cabinet ANSWERS: \"keeper\"."),
            enemy="bug", guards=3, prompt=("Zeptat se skříně", "Ask the cabinet"),
            own=task(("Stavy kamenů jsou uložené v bitech čísla priznaky a kámen číslo kamen má bit číslo kamen. Vrať 1, když je jeho bit zapnutý (půjčený), jinak 0.",
                      "The stone states are packed into the bits of priznaky, and bit number kamen belongs to stone kamen. Return 1 if its bit is set (borrowed), otherwise 0."),
                entry="pujceny",
                starter="int pujceny(int priznaky, int kamen) {\n    return (priznaky & kamen) != 0;\n}\n",
                solution="int pujceny(int priznaky, int kamen) {\n    return (priznaky >> kamen) & 1;\n}\n",
                tests=[{"args": [5, 0], "expect": 1, "visible": True}, {"args": [5, 1], "expect": 0, "visible": True},
                       {"args": [4, 2], "expect": 1, "visible": False}, {"args": [0, 3], "expect": 0, "visible": False}]),
            goal=("Skříň s přepínači", "The switch cabinet")),
        scout(("Prázdné místo na výkresu", "The Blank on the Drawing"),
            ("Na stojanu u akademických budov leží starý výkres Srdcostroje. Jedno místo na něm je prázdné a já nevím "
             "proč. DOTAZ: podíváš se na to se mnou?",
             "An old drawing of the Heart-engine sits on a stand near the Academy buildings. One place on it is empty "
             "and I don't know why. QUERY: will you look with me?"),
            ("Tvar jako hruď. Moje hruď. DOTAZ: proč mi to přijde tak povědomé? Toto se musím ještě naučit unést.",
             "A shape like a chest. My chest. QUERY: why does it look so familiar? I still have to learn how to bear this."),
            object="event_lectern", prompt=("Prohlédnout výkres", "Study the drawing"),
            found=("Uprostřed výkresu je prázdný obrys ve tvaru hrudního pancíře a vedle něj jediné slovo: STRÁŽCE.",
                   "In the middle of the drawing is an empty outline shaped like a breastplate, with a single word beside it: KEEPER."),
            goal=("Výkres na stojanu", "The drawing on the stand")),
    ], guild=True)

    c.chain(16, OTAKAR, ("Přednáším tak dlouho, až usnu jako první.", "I lecture so long that I am the first to fall asleep."), [
        riddle(("Zapnout a vypnout", "Switch On, Switch Off"),
            ("Vymyslel jsem na přednášku přepínače v jednom čísle a teď je studenti vypínají rychleji, než je stíhám zapínat. Kolik z toho zbude?",
             "For my lecture I invented switches packed into one number, and students switch them off faster than I can switch them on. What is left of it?"),
            by=OTAKAR, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int priznaky = 0;
    priznaky |= 1 << 2;
    priznaky |= 1 << 0;
    priznaky &= ~(1 << 2);
    printf("%d", priznaky);
}
""",
            answers=["1", "5", "4", "0"],
            hint=("Posun 1 o dvě místa dá čtyřku. Zjisti, který z bitů na konci zůstane zapnutý.", "Shifting 1 by two places gives four. Find which bits are still set at the end."),
            why=("Zapnou se bity 2 a 0, to je pětka. Potom se bit 2 vypne a zbude jen bit 0, tedy jednička.",
                 "Bits 2 and 0 are set, which makes five. Then bit 2 is cleared and only bit 0 remains, which is one."),
            thanks=("Jednička! Někdo musel zůstat vzhůru. To budu vysvětlovat příští hodinu.", "One! Somebody had to stay awake. I shall explain that next lesson.")),
        delivery(("Poznámky pro studentku", "Notes for a Student"),
            ("Studentka Katka prospala celou přednášku o příznacích a já to nechci vědět. Dones jí moje poznámky a nic jí neříkej.",
             "Katie slept through the whole lecture on flags and I do not wish to know about it. Take her my notes and say nothing."),
            to=person("Studentka Katka", "Katie the Student", "npc_villager"), prompt=("Předat poznámky", "Hand over the notes"),
            found=("Katka: Poznámky! Napsal je sám docent, i s kresbou spícího docenta na okraji. Díky.",
                   "Katie: Notes! In the lecturer's own hand, with a sleeping lecturer drawn in the margin. Thank you.")),
        scout(("Kdo píše po tabuli", "Who Writes on the Board"),
            ("Každé ráno je na tabuli ve venkovní učebně dopsaný příklad a já to nebyl, protože jsem spal. Zjisti, co tam přibylo dnes.",
             "Every morning a sum has been finished on the board in the open-air classroom, and it was not me, for I was asleep. Find out what appeared today."),
            ("Příklad s vypůjčeným kamenem a otazník? Někdo se poctivě připravuje. Nechám u tabule křídu navíc.",
             "An example about borrowing a stone and a question mark? Someone's putting in the work. I'll leave extra "
             "chalk by the board."),
            object="notice_board", prompt=("Přečíst tabuli", "Read the board"),
            found=("Na tabuli stojí hranatým písmem: „KÁMEN PŮJČEN. KÁMEN VRÁCEN. Co se má zapsat dál?“",
                   "The board reads in block letters: ‘STONE BORROWED. STONE RETURNED. What should the register say "
                   "next?’"),
            goal=("Venkovní tabule u polí", "Outdoor board by the fields")),
    ])

    c.chain(16, person("Zkoušející Dobroslav", "Examiner Goodwin", "npc_elder"),
        ("Jedničku dávám jen tomu, kdo se zeptá na otázku, na kterou já nevím.", "I give top marks only to whoever asks a question I cannot answer."), [
        repair(("Kvádr na akademickém nádvoří", "A Stone Block in the Academy Courtyard"),
            ("Po otřesu spadl na akademické nádvoří kvádr a nosiči se kolem něj s nákladem neprotáhnou. Vavřinec na "
             "něj zkouší kouzlo. Ukaž mu, kde dělá chybu.",
             "The tremor brought a stone block down in the Academy courtyard and porters can't squeeze past it with "
             "their loads. Lawrence is trying a spell. Show him where he's going wrong."),
            by=person("Student Vavřinec", "Lawrence the Student", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vavřincovo kouzlo", "Fix Lawrence's spell")),
        hunt(("Rušitelé zkoušky", "Disturbers of the Exam"),
            ("Slizové vtrhli mezi studenty při zkoušce a ti se rozutekli. Slizové zůstali v lese a ten největší má "
             "pořád profesorskou čepici. Vyžeň je, než ji spolkne.",
             "Slimes burst in on the students during an exam and everyone scattered. The slimes stayed in the woods "
             "and the biggest is still wearing the professor's cap. Drive them off before it swallows it."),
            ("Ticho jako před zkouškou. Profesorskou čepici si nechám, bude mi slušet.",
             "Quiet as before an exam. I shall keep the professor's cap, it will suit me."),
            enemy="slime_blue", count=5, champion=("Profesor Slizoň", "Professor Ooze"), strength=3.6, goal=("Slizové v lese",
                                                                                                              "Slimes in the woods")),
    ])

    c.chain(16, person("Školnice Alžběta", "Elsie the Caretaker", "npc_baker"),
        ("Koště půjčuju jen proti podpisu. I sama sobě.", "I only lend my broom against a signature. Even to myself."), [
        cache(("Koště ve střežené truhle", "A Broom under Guard"),
            ("Zmizelo mi koště a u truhly poblíž cesty stojí kostlivci. Předvádějí, jak se má správně zametat. Zažeň "
             "je a truhlu otevři, třeba tam bude.",
             "My broom's gone missing and skeletons are standing by the chest near the road, showing one another how "
             "to sweep. Chase them off and open the chest. It might be in there."),
            ("Koště je tady! A vedle něj lístek „vrátím“, který jsem napsala já. Aha.",
             "The broom is here! With a slip saying \"I will return it\" which I wrote myself. Ah."),
            enemy="skeleton", guards=2, goal=("Truhla u cesty", "The chest by the road")),
        defend(("Knihy na zpáteční cestě", "Books on Their Way Back"),
            ("Položila jsem u cesty knihy, které mám vrátit do knihovny. Golemové kolem nich krouží, jako by uměli "
             "číst. Pohlídej je, než si donesu brašnu.",
             "I put the books I'm taking back to the library down by the road. Golems are circling them as though "
             "they can read. Guard the books while I fetch my bag."),
            ("Knihy mám všechny. Jeden golem si odnesl jen záložku. Tu mu nechám.",
             "I've got every book. One golem took a bookmark. He can keep that."),
            object="find_book", prompt=("Hlídat knihy", "Guard the books"),
            waves=[("golem", 2), ("golem", 2), ("golem", 3)], goal=("Knihy u cesty", "The books by the road")),
    ])

    c.chain(16, person("Zahradník akademie Leoš", "Leo the Academy Gardener", "npc_monk"),
        ("Stromy v zahradě pojmenovávám po studentech. Ty staré rostou nejlíp.", "I name the garden trees after students. The old ones grow best."), [
        gather(("Vytřesená zelenina", "Shaken-out Vegetables"),
            ("Otřes ze šachty vytřásl zeleninu ze záhonů a studenti ji berou jako střelivo. Posbírej ji, než někdo trefí děkanku.",
             "A tremor from the shaft shook the vegetables out of their beds and students use them as ammunition. Gather them before somebody hits the Dean."),
            ("Šest kousků! Nejtvrdší kedluben si nechám na obranu, nejlepší mrkev je tvoje.",
             "Six of them! The hardest turnip stays with me for defence, the best carrot is yours."),
            object="crop_veg", prompt=("Zvednout zeleninu", "Pick up the vegetable"), count=6, goal=("Zahrada Akademie", "The Academy garden")),
        repair(("Kmen cestou k záhonům", "A Fallen Tree on the Garden Track"),
            ("Přes cestu k záhonům leží kmen a s konví se kolem něj neprotáhnu. Zkusil jsem kouzlo z učebnice, jenže "
             "učebnice je letošní a chyba v ní taky. Najdi ji.",
             "A tree's fallen across the path to the beds and I can't squeeze past it with the watering can. I tried "
             "a spell from this year's textbook. The mistake's new as well. See if you can find it."),
            by=person("Zahradník akademie Leoš", "Leo the Academy Gardener", "npc_monk"), obstacle="log", prompt=("Opravit kouzlo z učebnice", "Fix the textbook spell")),
    ])
