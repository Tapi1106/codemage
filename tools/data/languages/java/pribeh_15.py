"""Kávová kompanie, oblast 15: zkušební společná stanice v Dílně nástrojů."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
ROZALIE = person("Madam Levná", "Madame Bargain", "npc_merchant")


def fill(j):
    j.main("r15_main", ("Zkušební stanice", "The Trial Station"),
        ("Soud nařídil, aby sestry postavily zkušební stanici spolu. Dílna Nástrojů je jediné místo, kde se rozbité věci neopravují hádáním, ale nástroji. Mistryně Ida ukáže, jak se hledá chyba a jak se hlídá, aby se opravené znovu nerozbilo.",
         "The court ordered the sisters to build a trial station together. The Tool Workshop is the one place where broken things are fixed not by guessing but with tools. Master Ida shows how to find a fault and keep a fix from breaking again."))

    j.chain(15, JOHANA, ("Sestra tu ručně navíjí lano. To dělávala jako malá.", "My sister is winding rope by hand. She did that as a child."), [
        gather(("Díly kávovaru", "Parts of the Brewer"),
            ("Po soudu jsme dostali jeden společný kávovar a ten se cestou rozpadl. Posbírej díly, než si je sestry rozdělí na moje a tvoje.",
             "After the court we got one shared brewer and it fell apart on the road. Gather the parts before the sisters split them into mine and yours."),
            ("Všechno je tady a jeden díl přebývá. Rozálie říká, že ten byl od maminky a patří vždycky doprostřed.",
             "It is all here, with one part to spare. Rosalie says that one was mother's and always goes in the middle."),
            object="find_gear", prompt=("Zvednout díl", "Pick up a part"), count=5, goal=("Rozházené díly", "Scattered parts")),
        riddle(("Náhodou správně", "Right by Accident"),
            ("Kontrolorka Věra zkouší kávovar krátkým programem. Výsledek jí vyšel, a přesto mu nevěří. Zeptej se jí, než si sestry začnou vyčítat, kdo to pokazil.",
             "Inspector Vera tests the brewer with a short program. The result came out right, yet she does not trust it. Ask her before the sisters blame each other."),
            by=person("Kontrolorka Věra Lupová", "Vera Glass the Inspector", "npc_teacher"),
            question=("Cyklus končí o jeden prvek dřív. Co program vypíše?", "The loop stops one element early. What does the program print?"),
            code="""
void main() {
    int[] davky = {4, 8, 2};
    int max = 0;
    for (int i = 0; i < davky.length - 1; i++) {
        if (davky[i] > max) max = davky[i];
    }
    IO.println(max);
}
""",
            answers=["8", "4", "2", "14"],
            hint=("Poslední prvek se vůbec neprojde. Který to je?", "The last element is never visited. Which one is it?"),
            why=("Přesně. Vynechá se jen dvojka, takže největší zůstane osm.", "Exactly. Only the two is skipped, so the largest stays eight."),
            thanks=("Šlo to kolem chyby náhodou. Příště už to náhoda nezachrání.", "It slid past the bug by luck. Next time luck will not save it.")),
        repair(("Trám od kladky", "The Pulley Beam"),
            ("Trám od kladky spadl rovnou na cestu k naší zkušební stanici. Sestra na něj zkouší kouzlo sama a nejde jí to. Pomoz jí, ať v tom není sama.",
             "The pulley beam fell right onto the path to our trial station. My sister tries a spell on it alone and it will not work. Help her so she is not alone in it."),
            by=ROZALIE, obstacle="log", prompt=("Opravit Rozáliino kouzlo", "Fix Rosalie's spell")),
    ], guild=True)

    j.chain(15, person("Mechanik Zdeněk Matice", "Zdenek Nut the Mechanic", "npc_smith"),
        ("Šrouby dotahuju, dokud nepovolí. Pak je vyměním.", "I tighten bolts until they give. Then I replace them."), [
        cache(("Bedna s maticemi", "The Box of Nuts"),
            ("Matice jsem sbíral celý rok a teď je hlídají kostlivci. Zámek má v sobě chybu, takže otevři s hlavou.",
             "I collected nuts for a year and skeletons guard them now. The lock has a fault, so open it with care."),
            ("Všechny matice jsou tu. Jedna chybí, ale ta nikdy nebyla. Tak to vypadá v inventuře.",
             "All the nuts are here. One is missing, but it never was. Such is inventory."),
            enemy="skeleton", guards=3,
            own=task(("Vrať největší číslo v poli. Pole má aspoň jeden prvek.",
                      "Return the largest number in the array. The array has at least one element."),
                     entry="nejvetsi", starter="int nejvetsi(int[] d) {\n    int max = d[0];\n    for (int i = 0; i < d.length - 1; i++) {\n        if (d[i] > max) max = d[i];\n    }\n    return max;\n}\n",
                     solution="int nejvetsi(int[] d) {\n    int max = d[0];\n    for (int i = 0; i < d.length; i++) {\n        if (d[i] > max) max = d[i];\n    }\n    return max;\n}\n",
                     tests=[show([[1, 5, 9]], 9), show([[7, 2]], 7), hide([[3]], 3)]),
            goal=("Bedna s maticemi", "The nut box")),
        delivery(("Olej pro kávovar", "Oil for the Brewer"),
            ("Kávovar bez oleje skřípe jako kostlivec na schodech. Dones olej Bertě, co zkouší stroje.",
             "A brewer without oil squeaks like a skeleton on stairs. Take the oil to Bertha, who tests the machines."),
            to=person("Zkoušečka strojů Berta", "Bertha the Machine Tester", "npc_ada"), prompt=("Předat olej", "Hand over the oil"),
            found=("Berta: Tak, už neskřípe. Teď skřípe jen Madam, a to z nervů.", "Bertha: There, no more squeaking. Only Madame squeaks now, from nerves.")),
    ])

    j.chain(15, person("Nástrojářka Dobromila Pilníková", "Dora File the Toolmaker", "npc_ada"),
        ("Každý pilník má jméno. Ten hrubý se jmenuje Ludvík.", "Every file has a name. The coarse one is Louis."), [
        repair(("Vůz s pilníky", "The Cart of Files"),
            ("Vůz s nářadím uvízl cestou do dílny a učeň na něj volá kouzlo, které dělá jenom hluk.",
             "A tool cart is stuck on the way to the workshop and the apprentice's spell only makes noise."),
            by=person("Učeň Hynek", "Henry the Apprentice", "npc_villager"), obstacle="cart", prompt=("Opravit Hynkovo kouzlo", "Fix Henry's spell")),
        scout(("Podpis na rámu", "A Signature on the Frame"),
            ("Na rámu starého kávovaru od Levné ruky je něco vyryté a nikdo to nečetl. Podívej se tam, ať vím, kdo ho stavěl.",
             "Something is carved on the frame of the old Cheap Hand brewer and nobody has read it. Take a look so I know who built it."),
            ("Dvě písmena a vlnka. To vyryly dvě holky, co kreslily do všeho. Rozálie to smazat nestihla.",
             "Two initials and a wave. Two girls carved that, back when they drew on everything. Rosalie never got round to scraping it off."),
            object="event_forge_blocks", prompt=("Prohlédnout rám", "Inspect the frame"),
            found=("Do rámu je vyrytá vlnka a písmena J a R.", "A wave and the letters J and R are carved into the frame."),
            goal=("Rám kávovaru", "The brewer frame")),
    ])

    j.chain(15, person("Kontrolor Ctibor Pečlivý", "Steadfast Ctibor the Controller", "npc_guard"),
        ("Dvakrát zkontroluju, potřetí se zeptám, jestli to někdo už zkontroloval.", "I check twice, then ask if someone has checked already."), [
        hunt(("Havěť v dílně", "Vermin in the Workshop"),
            ("Slizové mi rozvlekli nářadí a polykají šroubky. Kávovar bez nich nepojede. Vyžeň je.",
             "Slimes have dragged my tools about and are swallowing screws. The brewer will not run without them. Drive them out."),
            ("Šroubky se dají sebrat z jejich zbytků. Nebudu vysvětlovat jak.",
             "The screws can be picked from the remains. I shall not explain how."),
            enemy="slime", count=5, champion=("Šroubohlt", "Screw Gulper"), strength=3.1, goal=("Slizí doupě", "The slime den")),
        cache(("Měrky v šuplíku", "Gauges in the Drawer"),
            ("Přesné měrky mám v bedně, jejíž zámek mě přestal poznávat, a sedí na ní golem. Otevři ho kouzlem.",
             "My gauges are in a box whose lock no longer knows me, and a golem sits on it. Open it with a spell."),
            ("Měrky jsou přesné. Kávovar bude dávat každému stejně. To je nejvíc, co od stroje čekám.",
             "The gauges are true. The brewer will give everyone the same. That is all I ask of a machine."),
            enemy="golem", guards=1, goal=("Bedna s měrkami", "The gauge box")),
    ])

    j.chain(15, person("Kuchtík Kvido Lžička", "Guy Spoon the Kitchen Boy", "npc_baker"),
        ("Ochutnávám, i když to není k jídlu.", "I taste even what is not food."), [
        defend(("První směna", "The First Shift"),
            ("Společná stanice otevírá a zbojníci, co dřív brali od Levné ruky, chtějí svůj díl. Ubraň první směnu, ať to nezačne krví.",
             "The shared station opens and bandits once paid by the Cheap Hand want their cut. Guard the first shift."),
            ("První hrnek nalit a nikdo se nepral. Dostala ho stará paní s holí a řekla, že chutná jako doma.",
             "The first mug is poured and nobody fought. An old lady with a stick got it and said it tasted of home."),
            object="lantern_post", prompt=("Rozsvítit lucernu stanice", "Light the station lantern"),
            waves=[("bandit", 3), ("goblin", 3), ("bandit", 3)], goal=("Zkušební stanice", "The trial station")),
        gather(("Lžičky na trávě", "Spoons in the Grass"),
            ("Uviděl jsem ty dvě sestry stát vedle sebe a vysypaly se mi všechny lžičky. Posbírej je, než si z nich někdo udělá kladívko.",
             "I saw those two sisters standing side by side and dropped every spoon. Gather them before someone makes a little hammer of them."),
            ("Jsou všechny čisté, jen jedna má vyrytou vlnku. Tu dám Rozálii.",
             "All clean, one carved with a wave. That I give to Rosalie."),
            object="find_tools", prompt=("Sebrat lžičku", "Pick up a spoon"), count=3, goal=("Rozsypané lžičky", "Spilled spoons")),
    ])

    j.chain(15, person("Sklenářka Růžena Tabulka", "Rosa Pane the Glazier", "npc_teacher"),
        ("Sklo řežu na první pokus. Druhý už nebývá.", "I cut glass first try. There is rarely a second."), [
        delivery(("Sklenice pro ochutnávku", "Glasses for Tasting"),
            ("Společná stanice chce průhledné sklenice, aby každý viděl, co pije. Vem je Kiliánovi, je u kávovaru.",
             "The joint station wants clear glasses so everyone sees what they drink. Take them to Kilian by the brewer."),
            to=person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker"), prompt=("Předat sklenice", "Hand over the glasses"),
            found=("Kilián: Průhledné! V tomhle se piliny neschovají. To je lepší než jakákoli pečeť.", "Kilian: Clear! No sawdust hides in these. Better than any seal.")),
        repair(("Praskající sklo", "Cracking Glass"),
            ("Kmen se svalil na cestu k mé peci, nedostanu se k ní a sklo mi v žáru praská. Můj syn na kmen kouzlí, ale ten se jen zavrtí.",
             "A log has fallen across the way to my kiln, I cannot reach it and the glass is cracking in the heat. My son casts at the log but it merely wriggles."),
            by=person("Sklenářčin syn Radek", "Ray the Glazier's Son", "npc_villager"), obstacle="log", prompt=("Opravit Radkovo kouzlo", "Fix Ray's spell")),
    ])
