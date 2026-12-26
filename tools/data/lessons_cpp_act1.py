"""Minilekce C++ pro 1. dějství, které nejsou v lessons_content.py. Příklady běží v cpplite, {v} mění hráč."""
from __future__ import annotations

from lessons_kit import L, t

LESSONS = {
    "functions_basics": L(
        t("Počítač potřebuje vědět, kde začít a které příkazy patří k sobě. Proto je C++ balí do funkcí. První řádek je hlavička: "
          "typ výsledku, jméno a závorky pro vstupy. Mezi { a } je tělo a jeho příkazy běží shora dolů. "
          "I kouzlo je funkce: jmenuje se cast a hra ji zavolá, když ho sešleš.",
          "The computer needs to know where to start and which statements belong together. That is why C++ packs them into functions. "
          "The first line is the header: result type, name and parentheses for inputs. The body sits between { and } and runs top to bottom. "
          "A spell is a function too: it is called cast and the game calls it when you cast the spell."),
        """int svitek() {
    int sila = {v};
    sila = sila + 2;
    return sila;
}
""", "svitek", 3,
        t("Hra zavolala svitek. Proběhly tři řádky těla a číslo za return se vrátilo.",
          "The game called svitek. The three body lines ran and the number after return came back."),
        t("Kdy se provedou příkazy uvnitř funkce?", "When do the statements inside a function run?"),
        [t("Když ji někdo zavolá", "When someone calls it"), t("Hned při překladu", "During compilation"),
         t("Hned po spuštění hry", "As soon as the game starts")], 0,
        t("Napsaná funkce jen čeká. Teprve volání ji spustí.", "A written function just waits. Only a call runs it."),
        t("Hlavička říká jméno, vstupy a typ výsledku. Práce se děje v těle mezi { a }.",
          "The header gives the name, inputs and result type. The work happens in the body between { and }."),
        t("int svitek { return 5; }\nChybí závorky za jménem. Funkce je potřebuje i bez vstupů: int svitek() { return 5; }",
          "int svitek { return 5; }\nThe parentheses after the name are missing. A function needs them even without inputs: int svitek() { return 5; }")),
    "semicolon": L(
        t("Konec řádku pro C++ nic neznamená, jeden příkaz můžeš rozepsat třeba na tři řádky. Kde končí, řekne až středník. "
          "Když chybí, překladač čte dál a zarazí se až na dalším slově. Hláška pak ukazuje na místo, kde se ztratil, a chyba bývá těsně před ním.",
          "A line break means nothing to C++, you may spread one statement over three lines. Only the semicolon says where it ends. "
          "When it is missing, the compiler reads on and trips over the next word. The message points to where it got lost, and the mistake is usually just before it."),
        """int lektvary() {
    int pocet = {v};
    pocet = pocet + 1;
    return pocet;
}
""", "lektvary", 3,
        t("Tři příkazy, tři středníky. Za závorky { a } funkce se nepíše.",
          "Three statements, three semicolons. None after the function's { and }."),
        t("Hláška ukazuje na začátek řádku 4, slovo return. Kde budeš hledat chybějící středník?",
          "The message points to the start of line 4, the word return. Where do you look for the missing semicolon?"),
        [t("Na konci řádku 3", "At the end of line 3"), t("Na konci řádku 4", "At the end of line 4"),
         t("Za závorkou }", "After the brace }")], 0,
        t("Příkaz na řádku 3 neskončil, a tak slovo return překladač nečekal.",
          "The statement on line 3 never ended, so the compiler did not expect the word return."),
        t("Každý příkaz ukonči středníkem. Když hláška nedává smysl, podívej se o řádek výš.",
          "End every statement with a semicolon. If a message makes no sense, look one line up."),
        t("int soucet(int a, int b); { return a + b; }\nStředník za hlavičkou funkci utne a tělo zůstane viset samo. Za hlavičku patří rovnou {.",
          "int soucet(int a, int b); { return a + b; }\nThe semicolon after the header cuts the function off and leaves the body on its own. The header is followed directly by {.")),
    "compound_ops": L(
        t("Přidat ke zlatu 5 můžeš zapsat zlato = zlato + 5. Dělá se to tak často, že C++ má zkratku zlato += 5. "
          "Stejně fungují -=, *=, /= a %=. Pro změnu o jedničku stačí zlato++ nebo zlato--. "
          "Vždy se přečte stará hodnota, spočítá nová a uloží se zpět do stejné proměnné.",
          "Adding 5 to your gold (zlato) can be written zlato = zlato + 5. It is so common that C++ has a short form, zlato += 5. "
          "-=, *=, /= and %= work the same way. To change by one, write zlato++ or zlato--. "
          "Each time the old value is read, the new one is computed and stored back in the same variable."),
        """int mesec() {
    int zlato = {v};
    zlato += 5;
    zlato *= 2;
    zlato--;
    return zlato;
}
""", "mesec", 10,
        t("10, pak 15, pak 30, nakonec 29. Každý řádek pokračuje s výsledkem předchozího.",
          "10, then 15, then 30, finally 29. Each line continues with the previous result."),
        t("int x = 4;  x *= 3;  x--;  Kolik je x?", "int x = 4;  x *= 3;  x--;  What is x?"),
        ["12", "11", "8"], 1,
        t("4 * 3 = 12 a x-- ubere jedničku.", "4 * 3 = 12 and x-- takes one away."),
        t("x += 2 znamená x = x + 2. Změna se uloží přímo do x.", "x += 2 means x = x + 2. The change is stored in x itself."),
        t("zlato + 5;\nSoučet se spočítá a zahodí, zlato zůstane stejné. Aby se změnilo, napiš zlato += 5;",
          "zlato + 5;\nThe sum is computed and thrown away, zlato stays the same. To change it, write zlato += 5;")),
    "const": L(
        t("Cena vstupného se během výpočtu měnit nemá, ale překlep ji přepsat může. Slovo const před typem proměnnou zamkne. "
          "Hodnotu dostane hned při vzniku a každý další pokus o přiřazení zastaví překladač. "
          "Pojmenovaná konstanta také vysvětlí, co číslo znamená: CENA řekne víc než 5.",
          "The entrance fee should not change during a calculation, yet a typo can overwrite it. The word const before the type locks the variable. "
          "It gets its value when it is created and the compiler stops any later assignment. "
          "A named constant also explains the number: CENA (price) says more than 5."),
        """int vstupne() {
    const int CENA = 5;
    int lidi = {v};
    return lidi * CENA;
}
""", "vstupne", 3,
        t("Počet lidí měnit můžeš, CENA zůstane 5.", "You can change the number of people (lidi), CENA stays 5."),
        t("Co udělá  const int MAX = 10;  MAX = 12; ?", "What does  const int MAX = 10;  MAX = 12;  do?"),
        [t("MAX bude 12", "MAX becomes 12"), t("Druhý příkaz se přeskočí", "The second statement is skipped"),
         t("Kód se nepřeloží", "The code does not compile")], 2,
        t("Konstantu po vzniku měnit nejde. Chybu se dozvíš ještě před spuštěním.",
          "A constant cannot change once created. You learn about it before the program runs."),
        t("Hodnotu, která se nemá měnit, zamkni slovem const a hned jí přiřaď číslo.",
          "Lock a value that must not change with const and give it a number right away."),
        t("const int CENA;\nKonstanta bez hodnoty se nepřeloží, protože později už ji nastavit nejde. Napiš const int CENA = 5;",
          "const int CENA;\nA constant without a value does not compile, because you could never set it later. Write const int CENA = 5;")),
    "char": L(
        t("Na jedno písmeno, třeba značku na mapě, stačí typ char. Píše se do apostrofů: 'A'. "
          "Počítač si místo znaku pamatuje číslo, u 'A' je to 65, u 'B' 66. Proto jde se znaky počítat: 'A' + 1 je číslo 66, "
          "a když ho uložíš zpět do char, máš 'B'.",
          "A single letter, such as a mark on a map, fits in the type char. Write it in apostrophes: 'A'. "
          "The computer stores a number for each character, 65 for 'A' and 66 for 'B'. That lets you calculate with characters: 'A' + 1 is the number 66, "
          "and storing it back in a char gives 'B'."),
        """void sifra() {
    char znak = 'A';
    znak += {v};
    print(znak);
}
""", "sifra", 2,
        t("Číslo posune znak v abecedě. Od 0 do 25 vyjde velké písmeno, jinak jiný znak.",
          "The number shifts the character along the alphabet. 0 to 25 gives a capital letter, anything else another character."),
        t("Kolik je 'D' - 'A'?", "What is 'D' - 'A'?"),
        ["3", "4", "'C'"], 0,
        t("Odečítají se kódy: 68 - 65 = 3. Tak zjistíš pořadí písmena od nuly.",
          "The codes are subtracted: 68 - 65 = 3. That gives the letter's position counted from zero."),
        t("Znak patří do apostrofů 'A' a uvnitř je to číslo, takže s ním jde počítat.",
          "A character goes in apostrophes 'A' and is a number inside, so you can calculate with it."),
        t("char znak = \"A\";\nUvozovky dělají text, a ten se do char neuloží. Jeden znak má apostrofy: 'A'.",
          "char znak = \"A\";\nDouble quotes make text, which does not fit in a char. One character uses apostrophes: 'A'.")),
    "auto": L(
        t("Typ proměnné často poznáš už z hodnoty vpravo a psát ho podruhé je zbytečné. Slovo auto ho nechá odvodit překladač: "
          "auto x = 2.5; vytvoří double. Typ je pak pevný, stejně jako kdybys ho napsal ručně. "
          "Hodí se hlavně u dlouhých typů, které potkáš později.",
          "The value on the right often makes the type obvious, so writing it again is wasted effort. The word auto lets the compiler deduce it: "
          "auto x = 2.5; creates a double. The type is then fixed, exactly as if you had written it yourself. "
          "It helps most with the long types you will meet later."),
        """double dil() {
    int zlato = {v};
    auto podil = zlato / 2.0;
    return podil;
}
""", "dil", 7,
        t("int děleno 2.0 je double, proto je podil také double.", "An int divided by 2.0 is a double, so podil is a double too."),
        t("Jaký typ má x po  auto x = 7 / 2; ?", "What type is x after  auto x = 7 / 2; ?"),
        ["int", "double", "auto"], 0,
        t("Obě čísla jsou int, výsledek je int 3. auto jeho typ jen převezme.",
          "Both numbers are int, the result is the int 3. auto only takes over its type."),
        t("auto převezme typ hodnoty vpravo. Sleduj, jaký typ dá výraz za =.",
          "auto takes the type of the value on the right. Check what type the expression after = has."),
        t("auto zlato;\nBez hodnoty nemá překladač z čeho typ odvodit a kód se nepřeloží. Napiš auto zlato = 0;",
          "auto zlato;\nWithout a value the compiler has nothing to deduce the type from, so it does not compile. Write auto zlato = 0;")),
    "static_cast": L(
        t("Máš součet i počet v proměnných typu int a chceš přesný průměr. Připsat .0 k proměnné nejde. "
          "static_cast<double>(soucet) vezme hodnotu a vyrobí z ní double, samotná proměnná se nezmění. "
          "Když je jedna strana dělení double, počítá se desetinně. Opačný převod static_cast<int>(3.9) desetiny usekne a dá 3.",
          "Your sum and count are int variables and you want the exact average. You cannot append .0 to a variable. "
          "static_cast<double>(soucet) takes the value and makes a double from it, the variable itself does not change. "
          "Once one side of the division is a double, decimals are kept. The other way, static_cast<int>(3.9) cuts the decimals and gives 3."),
        """double prumer() {
    int soucet = {v};
    int pocet = 2;
    return static_cast<double>(soucet) / pocet;
}
""", "prumer", 7,
        t("Nejdřív se 7 převede na 7.0, teprve pak se dělí.", "First 7 becomes 7.0, only then comes the division."),
        t("Kolik je  static_cast<int>(5.8) ?", "What is  static_cast<int>(5.8) ?"),
        ["5", "6", "5.8"], 0,
        t("Převod na int nezaokrouhluje, desetinnou část usekne.", "Converting to int does not round, it cuts the decimals off."),
        t("Převeď jedno číslo ještě před dělením: static_cast<double>(a) / b.",
          "Convert one number before dividing: static_cast<double>(a) / b."),
        t("static_cast<double>(soucet / pocet)\nZávorka se počítá první, takže 7 / 2 dá 3 a převod z toho udělá jen 3.0. Převeď samotný soucet.",
          "static_cast<double>(soucet / pocet)\nThe parentheses go first, so 7 / 2 gives 3 and the cast only turns it into 3.0. Convert soucet itself.")),
    "elements": L(
        t("Kdyby se živly značily čísly, nikdo by nevěděl, jestli je 2 oheň, nebo led. Hra proto má typ Element s pojmenovanými hodnotami: "
          "Element::Fire, Element::Ice, Element::Lightning, Element::Earth a Element::Arcane. Před :: je typ, za ním jedna z jeho hodnot. "
          "Živel uložíš do proměnné, porovnáš přes == a předáš kouzlu.",
          "If elements were plain numbers, nobody would know whether 2 means fire or ice. The game therefore has the type Element with named values: "
          "Element::Fire, Element::Ice, Element::Lightning, Element::Earth and Element::Arcane. The type comes before ::, one of its values after it. "
          "You can store an element in a variable, compare it with == and pass it to a spell."),
        """void zasah() {
    Element strela = Element::Ice;
    int sila = {v};
    print(strela == Element::Ice);
    print(sila * 2);
}
""", "zasah", 4,
        t("Led je slabina ohnivého slizu. Zásah do slabiny zraní dvojnásobně.",
          "Ice is a fire slime's weakness. Hitting a weakness deals double damage."),
        t("Jak zapíšeš blesk?", "How do you write lightning?"),
        ["Element::Lightning", "Element.Lightning", "Lightning"], 0,
        t("Hodnota patří typu Element, proto před ni patří jeho jméno a dvě dvojtečky.",
          "The value belongs to the type Element, so its name and two colons come first."),
        t("Živel se píše Element::Jméno. Vyber ten, který je slabinou cíle.",
          "An element is written Element::Name. Pick the one the target is weak to."),
        t("me.shoot(Fire, me.facing(), 5);\nSamotné Fire překladač nezná, jméno žije uvnitř typu Element. Napiš Element::Fire.",
          "me.shoot(Fire, me.facing(), 5);\nThe compiler does not know Fire alone, the name lives inside the type Element. Write Element::Fire.")),
    "blocks": L(
        t("Složené závorky { } dělají ze skupiny příkazů jeden celek, blok. Díky nim překladač ví, kde začíná a končí tělo funkce, "
          "a později i co patří k podmínce nebo cyklu. Blok může být i uvnitř jiného bloku. Každá otevřená závorka potřebuje svou zavřenou. "
          "Odsazení překladač nečte, pomáhá jen tobě.",
          "Braces { } turn a group of statements into one unit, a block. They tell the compiler where a function body starts and ends, "
          "and later what belongs to a condition or a loop. A block may sit inside another block. Every opening brace needs its closing one. "
          "The compiler ignores indentation, it only helps you."),
        """int sklad() {
    int zlato = {v};
    {
        int odmena = 5;
        zlato += odmena;
    }
    return zlato;
}
""", "sklad", 10,
        t("Vnitřní blok změnil zlato. Proměnná odmena za jeho } přestala existovat.",
          "The inner block changed zlato. The variable odmena ceased to exist after its }."),
        t("Kolik závorek } potřebuje kód, ve kterém jsou tři { ?", "How many } does code with three { need?"),
        ["1", "2", "3"], 2,
        t("Každý blok zavírá vlastní závorka.", "Every block is closed by its own brace."),
        t("Příkazy funkce patří mezi její { a }. Ke každé { najdi odpovídající }.",
          "The statements of a function go between its { and }. Match every { with a }."),
        t("int f() { int a = 1; } return a;\nPříkaz return stojí až za závorkou }, tedy mimo funkci. Přesuň ho před poslední }.",
          "int f() { int a = 1; } return a;\nThe return comes after the }, outside the function. Move it before the last }.")),
    "hacking": L(
        t("Většinu času budeš číst kód, který napsal někdo jiný. Neluští se slovo po slovu. Najdi, co funkce vrací, a jdi od toho zpátky: "
          "ze kterých proměnných výsledek vznikl a co je naposledy změnilo. Pak si zkus dosadit jedno číslo a projít řádky s tužkou. "
          "Když víš, který řádek výsledek ovládá, stačí změnit jen ten.",
          "Most of the time you will read code somebody else wrote. Do not decipher it word by word. Find what the function returns and walk back: "
          "which variables made the result and what changed them last. Then plug in one number and trace the lines on paper. "
          "Once you know which line controls the result, change only that one."),
        """int kouzloBosse() {
    int sila = {v};
    int bonus = sila * 2;
    int zasah = sila + bonus;
    return zasah;
}
""", "kouzloBosse", 4,
        t("Čti odzadu: zasah vznikl ze sila a bonus, bonus zase ze sila. Všechno řídí první řádek těla.",
          "Read backwards: zasah comes from sila and bonus, bonus comes from sila. The first line of the body controls everything."),
        t("Smíš přepsat jediný řádek. Který vynuluje zásah?", "You may rewrite a single line. Which one brings the hit to zero?"),
        ["int bonus = 0;", "int sila = 0;"], 1,
        t("S nulovým bonusem by ještě zbyla samotná sila. Nulová sila vynuluje i bonus.",
          "With a zero bonus, sila itself would remain. A zero sila makes the bonus zero too."),
        t("Začni od výsledku a hledej zpátky řádek, který ho ovládá.",
          "Start from the result and trace back to the line that controls it."),
        t("int bonus = 0;\nPřepsal jsi první řádek, který vypadal nebezpečně, a v zasah pořád zůstala sila. Než něco změníš, dopočítej, co z toho vyjde.",
          "int bonus = 0;\nYou rewrote the first line that looked dangerous, yet zasah still contains sila. Work out the result before you change anything.")),
    "ub": L(
        t("Některé chyby překladač nezastaví a norma C++ u nich neříká, co se má stát. Říká se tomu nedefinované chování. "
          "Patří sem čtení proměnné, která nedostala hodnotu, nebo int, který přeteče přes svou mez. "
          "Program může vypsat správné číslo, nesmysl, nebo spadnout, a na jiném počítači jinak. Hra ti takovou chybu ohlásí, skutečný program často mlčí.",
          "Some mistakes slip past the compiler and the C++ standard does not say what happens. This is called undefined behaviour. "
          "Examples are reading a variable that never got a value, or an int growing past its limit. "
          "The program may print the right number, nonsense, or crash, and act differently on another computer. The game reports such a mistake, a real program often stays silent."),
        """int hlidka() {
    int vojaci = 0;
    vojaci += {v};
    return vojaci;
}
""", "hlidka", 3,
        t("Díky = 0 je začátek jasný a výsledek pokaždé stejný.", "Thanks to = 0 the start is known and the result is the same every time."),
        t("Program čte proměnnou bez hodnoty a dnes vypsal správné číslo. Je v pořádku?",
          "A program reads a variable with no value and printed the right number today. Is it fine?"),
        [t("Ano, výsledek sedí", "Yes, the result is right"), t("Ne, zítra může vypsat něco jiného", "No, it may print something else tomorrow")], 1,
        t("Správný výsledek byl náhoda. Po jiném překladu nebo na jiném počítači se může změnit.",
          "The right result was luck. Another build or another computer may change it."),
        t("Každé proměnné dej hodnotu hned, když ji vytvoříš.", "Give every variable a value the moment you create it."),
        t("int vojaci; vojaci = vojaci + 3;\nVpravo se čte hodnota, kterou nikdo nenastavil. Začni int vojaci = 0;",
          "int vojaci; vojaci = vojaci + 3;\nThe right side reads a value nobody set. Start with int vojaci = 0;")),
    "enum_class": L(
        t("Stav vlka by šel uložit jako číslo: 0 čeká, 1 útočí, 2 utíká. Za týden už si to nikdo nepamatuje. "
          "enum class ti dovolí vytvořit vlastní typ a jeho možnosti pojmenovat. Proměnná typu Stav pak drží právě jednu z nich. "
          "Hodnoty se píšou s typem, Stav::Utika, a výborně se hodí do switch.",
          "You could store a wolf's state as a number: 0 waits, 1 attacks, 2 flees. A week later nobody remembers. "
          "enum class lets you create your own type and name its options. A variable of type Stav then holds exactly one of them. "
          "Values are written with the type, Stav::Utika, and work nicely in a switch."),
        """enum class Stav { Ceka, Utoci, Utika };

int rychlost() {
    int hp = {v};
    Stav stav = Stav::Utoci;
    if (hp < 5) stav = Stav::Utika;
    switch (stav) {
        case Stav::Utika: return 9;
        case Stav::Utoci: return 4;
        default: return 0;
    }
}
""", "rychlost", 3,
        t("S hp pod 5 vlk utíká rychlostí 9. Zkus 8.", "Below 5 hp the wolf flees at speed 9. Try 8."),
        t("Přeloží se  int x = Stav::Ceka; ?", "Does  int x = Stav::Ceka;  compile?"),
        [t("ano", "yes"), t("ne", "no")], 1,
        t("enum class je samostatný typ a na číslo se sám nepřevede. Tím tě chrání před záměnou.",
          "An enum class is a type of its own and does not turn into a number by itself. That protects you from mix-ups."),
        t("Místo kouzelných čísel pojmenuj možnosti v enum class a piš Typ::Hodnota.",
          "Name the options in an enum class instead of using magic numbers and write Type::Value."),
        t("Stav stav = Utika;\nJméno Utika mimo typ neexistuje. Musí být Stav::Utika.",
          "Stav stav = Utika;\nThe name Utika does not exist outside its type. It has to be Stav::Utika.")),
    "algorithms_basic": L(
        t("Většina cyklů dělá jednu ze tří věcí a každá má svůj začátek. Součet začíná na 0 a v každém kole se přičítá. "
          "Počítání začíná na 0 a přidá jedničku, jen když platí podmínka. Maximum si pamatuje zatím největší hodnotu a přepíše ji, jen když přijde větší. "
          "Proměnná s výsledkem musí vzniknout před cyklem, aby kola přežila.",
          "Most loops do one of three jobs and each has its own start. A sum starts at 0 and adds in every round. "
          "Counting starts at 0 and adds one only when a condition holds. A maximum remembers the largest value so far and replaces it only when a larger one comes. "
          "The result variable must be created before the loop so that it survives the rounds."),
        """int nejvyssiVlna() {
    int nej = 0;
    for (int i = 1; i <= {v}; i++) {
        int vlna = i * 7 % 10;
        if (vlna > nej) nej = vlna;
    }
    return nej;
}
""", "nejvyssiVlna", 3,
        t("Vlny jdou 7, 4, 1, 8, 5 … Při třech kolech je nejvyšší 7, při čtyřech už 8.",
          "The waves go 7, 4, 1, 8, 5 … With three rounds the highest is 7, with four it is 8."),
        t("Hledáš maximum z -5, -2, -9 a začneš s  int nej = 0;  Co vyjde?",
          "You look for the maximum of -5, -2, -9 and start with  int nej = 0;  What do you get?"),
        ["-2", "0", "-9"], 1,
        t("Žádné číslo není větší než 0, tak se nej nikdy nepřepíše. Začni raději prvním číslem.",
          "No number is greater than 0, so nej is never replaced. Start with the first number instead."),
        t("Výsledek vytvoř před cyklem, uvnitř ho uprav a vrať ho až za cyklem.",
          "Create the result before the loop, update it inside and return it after the loop."),
        t("for (int i = 1; i <= 3; i++) { int soucet = 0; soucet += i; }\nProměnná soucet v každém kole vznikne znovu s nulou. Patří před for.",
          "for (int i = 1; i <= 3; i++) { int soucet = 0; soucet += i; }\nsoucet is created again with zero in every round. It belongs before the for.")),
    "default_params": L(
        t("Skoro každý zákazník platí bez slevy, a přesto bys musel pokaždé psát cena(3, 0). "
          "Parametr může mít výchozí hodnotu: int cena(int kusy, int sleva = 0). Když při volání druhý argument vynecháš, překladač doplní 0. "
          "Když ho napíšeš, platí tvůj. Argumenty se vynechávají odzadu, proto výchozí hodnoty stojí v seznamu poslední.",
          "Almost every customer pays without a discount, yet you would have to write cena(3, 0) every time. "
          "A parameter can have a default value: int cena(int kusy, int sleva = 0). If you leave the second argument out, the compiler fills in 0. "
          "If you write it, yours counts. Arguments are left out from the end, so defaults come last in the list."),
        """int cena(int kusy, int sleva = 0) {
    return kusy * 10 - sleva;
}

int nakup() {
    return cena({v}) + cena(1, 3);
}
""", "nakup", 2,
        t("První volání má slevu 0 a dá 20, druhé má slevu 3 a dá 7.",
          "The first call has discount 0 and gives 20, the second has discount 3 and gives 7."),
        t("int f(int a, int b = 5) { return a + b; }  Kolik je f(2)?", "int f(int a, int b = 5) { return a + b; }  What is f(2)?"),
        ["2", "7", t("chyba překladu", "compile error")], 1,
        t("Za b se doplnilo 5, takže 2 + 5.", "b was filled in with 5, so 2 + 5."),
        t("Nejčastější hodnotu dej parametru jako výchozí a drž ho na konci seznamu.",
          "Make the most common value the default and keep that parameter at the end of the list."),
        t("int cena(int sleva = 0, int kusy)\nPři volání cena(3) by nešlo poznat, že 3 jsou kusy. Parametr s výchozí hodnotou patří až za ty povinné.",
          "int cena(int sleva = 0, int kusy)\nWith cena(3) nobody could tell that 3 means kusy (pieces). A parameter with a default goes after the required ones.")),
    "overloading": L(
        t("Plochu čtverce i obdélníku chceš počítat slovem plocha, ne vymýšlet plochaCtverce a plochaObdelniku. "
          "C++ dovolí víc funkcí se stejným jménem, když se liší počtem nebo typy parametrů. "
          "Překladač se podívá na argumenty volání a vybere verzi, která sedí nejlépe. Rozhodne se už při překladu, za běhu to nic nestojí.",
          "You want to use the word plocha (area) for both a square and a rectangle instead of inventing two names. "
          "C++ allows several functions with the same name if their parameters differ in number or type. "
          "The compiler looks at the arguments of the call and picks the best match. It decides during compilation, so it costs nothing at run time."),
        """int plocha(int strana) {
    return strana * strana;
}

int plocha(int sirka, int vyska) {
    return sirka * vyska;
}

int zkus() {
    return plocha({v}) + plocha(2, 5);
}
""", "zkus", 3,
        t("Jeden argument volá první verzi (9), dva argumenty druhou (10).",
          "One argument calls the first version (9), two arguments the second (10)."),
        t("Máš f(int) a f(double). Kterou zavolá f(2.0)?", "You have f(int) and f(double). Which one does f(2.0) call?"),
        ["f(int)", "f(double)", t("obě", "both")], 1,
        t("2.0 je double a přesná shoda vyhrává nad převodem.", "2.0 is a double and an exact match beats a conversion."),
        t("Verze se rozlišují podle parametrů. Podívej se, kolik argumentů voláš a jakých typů.",
          "Versions differ by parameters. Check how many arguments you pass and of which types."),
        t("int cti(int x) a vedle něj double cti(int x). Liší se jen typem výsledku a z volání cti(5) nejde poznat, který chceš. Musí se lišit parametry.",
          "int cti(int x) next to double cti(int x). They differ only in the result type, and the call cti(5) does not reveal which you want. The parameters must differ.")),
    "namespace": L(
        t("Dva autoři ve velkém programu snadno pojmenují funkci stejně, třeba straze. Jmenný prostor jim dá příjmení: "
          "namespace hrad { … } a namespace les { … }. Zvenku pak voláš hrad::straze() nebo les::straze(). "
          "Uvnitř stejného prostoru příjmení psát nemusíš. Standardní knihovna žije v prostoru std, odtud std::cout.",
          "Two authors of a large program easily pick the same function name, say straze (guards). A namespace gives names a surname: "
          "namespace hrad { … } and namespace les { … }. From outside you call hrad::straze() or les::straze(). "
          "Inside the same namespace you may leave the surname out. The standard library lives in the namespace std, hence std::cout."),
        """namespace hrad {
    int straze() { return 4; }
}
namespace les {
    int straze() { return {v}; }
}

int zkus() {
    return hrad::straze() + les::straze();
}
""", "zkus", 2,
        t("Dvě funkce se stejným jménem si nepřekážejí, každá bydlí jinde.",
          "Two functions with the same name do not clash, each lives elsewhere."),
        t("Co znamená std v zápisu std::cout?", "What does std mean in std::cout?"),
        [t("jmenný prostor standardní knihovny", "the namespace of the standard library"), t("typ proměnné", "a variable type"),
         t("jméno souboru", "a file name")], 0,
        t("cout patří do prostoru std, proto je std před dvojtečkami.", "cout belongs to the namespace std, so std comes before the colons."),
        t("Ke jménu z jiného prostoru patří předpona: prostor::jmeno.", "A name from another namespace needs its prefix: space::name."),
        t("int n = straze();\nMimo prostor hrad překladač samotné straze nezná. Napiš hrad::straze().",
          "int n = straze();\nOutside the namespace hrad the compiler does not know plain straze. Write hrad::straze().")),
    "main_cout": L(
        t("Funkce svitku volala hra. Samostatný program nikdo takhle nevolá, proto má pevný začátek: funkci int main(). "
          "Řádek #include <iostream> zpřístupní vstup a výstup. std::cin >> radky přečte číslo, které někdo napsal, a uloží ho do proměnné. "
          "std::cout << hodnota ji vypíše. Výpisů můžeš za sebe zřetězit víc a \"\\n\" nebo std::endl ukončí řádek.",
          "The game called the scroll's functions. A standalone program has no such caller, so it has a fixed start: the function int main(). "
          "The line #include <iostream> gives you input and output. std::cin >> radky reads a number someone typed and stores it in the variable. "
          "std::cout << value prints it. You can chain several outputs, and \"\\n\" or std::endl ends the line."),
        """#include <iostream>

int main() {
    int radky = 0;
    std::cin >> radky;
    std::cout << "Kroku: " << radky + 1 << "\\n";
    return 0;
}
""", "main", 3,
        t("Tohle číslo program dostane na vstupu. Text v uvozovkách se vypíše doslova, výraz se nejdřív spočítá.",
          "The program receives this number as its input. Quoted text is printed as is, an expression is computed first."),
        t("Co vypíše  std::cout << \"2 + 3\"; ?", "What does  std::cout << \"2 + 3\";  print?"),
        ["5", "2 + 3"], 1,
        t("V uvozovkách je text a ten se nepočítá.", "Text in quotes is never calculated."),
        t("Načti přes std::cin >> x, spočítej a vypiš přes std::cout << vysledek.",
          "Read with std::cin >> x, compute, and print with std::cout << result."),
        t("std::cin << radky;\nŠipky ukazují, kam hodnota teče. Ze vstupu teče do proměnné, takže std::cin >> radky;",
          "std::cin << radky;\nThe arrows show where the value flows. It flows from the input into the variable, so std::cin >> radky;"),
        stdin="{v}\n"),
    "iterators": L(
        t("Pole a vector čísluješ indexem, ale jiné kontejnery indexy nemají. Iterátor je ukazovátko do kontejneru, které funguje všude stejně. "
          "v.begin() míří na první prvek, v.end() až za poslední. *it přečte prvek pod ukazovátkem a ++it ho posune dál. "
          "Dvojici begin a end chtějí i hotové algoritmy, třeba řazení.",
          "You number arrays and vectors with an index, but other containers have none. An iterator is a marker into a container that works the same everywhere. "
          "v.begin() marks the first element, v.end() the place just after the last. *it reads the marked element and ++it moves on. "
          "Ready-made algorithms such as sorting also ask for a begin and end pair."),
        """int nalov() {
    std::vector<int> ryby = {3, 8, {v}};
    int soucet = 0;
    for (auto it = ryby.begin(); it != ryby.end(); ++it) {
        soucet += *it;
    }
    return soucet;
}
""", "nalov", 5,
        t("Cyklus skončí, jakmile it dojde na end(). Tam už žádná ryba není.", "The loop stops when it reaches end(). There is no fish there."),
        t("Na co míří  v.end() ?", "What does  v.end()  mark?"),
        [t("na poslední prvek", "the last element"), t("za poslední prvek", "the place after the last element")], 1,
        t("Je to zarážka. Prázdný vector má begin() rovné end(), a cyklus proto neproběhne ani jednou.",
          "It is a stop mark. An empty vector has begin() equal to end(), so the loop never runs."),
        t("Procházej od begin() k end(), prvek čti přes *it.", "Walk from begin() to end() and read the element with *it."),
        t("int posledni = *ryby.end(); end() míří za poslední prvek, takže čteš mimo data. Poslední prvek vrátí ryby.back().",
          "int posledni = *ryby.end(); end() is past the last element, so you read outside the data. ryby.back() returns the last element.")),
    "arrays_2d": L(
        t("Mapa bažiny má řádky a sloupce a v obyčejném poli bys musel pozici přepočítávat. Dvourozměrné pole int mapa[2][3] má 2 řádky po 3 sloupcích. "
          "mapa[r][s] nejdřív vybere řádek, potom v něm sloupec, obojí od nuly. Celou mapu projdou dva vnořené cykly: vnější jde po řádcích, vnitřní po sloupcích.",
          "A map of the swamp has rows and columns, and with a plain array you would have to convert every position. The 2D array int mapa[2][3] has 2 rows of 3 columns. "
          "mapa[r][s] first picks the row, then the column in it, both from zero. Two nested loops visit the whole map: the outer walks rows, the inner columns."),
        """int hloubka() {
    int mapa[2][3] = {{1, 2, 3}, {4, 5, {v}}};
    int soucet = 0;
    for (int r = 0; r < 2; r++) {
        for (int s = 0; s < 3; s++) {
            soucet += mapa[r][s];
        }
    }
    return soucet;
}
""", "hloubka", 6,
        t("Tvoje číslo leží na mapa[1][2], ve druhém řádku a třetím sloupci.", "Your number sits at mapa[1][2], second row, third column."),
        t("int m[2][3] = {{1, 2, 3}, {4, 5, 6}};  Kolik je m[1][0]?", "int m[2][3] = {{1, 2, 3}, {4, 5, 6}};  What is m[1][0]?"),
        ["2", "4", "5"], 1,
        t("Řádek 1 je {4, 5, 6} a jeho sloupec 0 je 4.", "Row 1 is {4, 5, 6} and its column 0 is 4."),
        t("První index je řádek, druhý sloupec. Každý má vlastní mez cyklu.",
          "The first index is the row, the second the column. Each has its own loop limit."),
        t("soucet += mapa[s][r];\nIndexy jsou prohozené. Sloupec s dojde až na 2, ale řádky jsou jen 0 a 1, takže čteš mimo pole.",
          "soucet += mapa[s][r];\nThe indices are swapped. The column s reaches 2 but the only rows are 0 and 1, so you read outside the array.")),
    "nullptr": L(
        t("Funkce hledá lampu a žádnou nenajde. Jakou adresu má vrátit? Pro „nikam“ má C++ hodnotu nullptr. "
          "Ukazatel s nullptr smíš porovnat, předat i přepsat, ale nesmíš z něj číst přes *. Ve skutečném programu to obvykle skončí pádem. "
          "Funkce, která dostane ukazatel, se proto nejdřív zeptá, jestli není prázdný.",
          "A function looks for a lamp and finds none. Which address should it return? For “nowhere” C++ has the value nullptr. "
          "You may compare, pass or overwrite a pointer holding nullptr, but you must not read through it with *. A real program usually crashes if you do. "
          "A function that receives a pointer therefore asks first whether it is empty."),
        """int jas(int* lampa) {
    if (lampa == nullptr) return 0;
    return *lampa;
}

int chodba() {
    int svetlo = {v};
    return jas(&svetlo) + jas(nullptr);
}
""", "chodba", 7,
        t("Druhé volání nedostalo žádnou lampu a bezpečně vrátilo 0.", "The second call got no lamp and safely returned 0."),
        t("int* p = nullptr;  Co z toho je bezpečné?", "int* p = nullptr;  Which of these is safe?"),
        ["*p = 5;", "if (p != nullptr) *p = 5;", "return *p;"], 1,
        t("Zápis proběhne, jen když ukazatel někam míří.", "The write happens only if the pointer points somewhere."),
        t("Nejdřív se zeptej p == nullptr, teprve potom použij *p.", "Ask p == nullptr first, only then use *p."),
        t("if (*lampa > 0 && lampa != nullptr)\nPodmínka běží zleva, takže *lampa se přečte dřív, než se zeptáš. Kontrolu dej jako první.",
          "if (*lampa > 0 && lampa != nullptr)\nThe condition runs from the left, so *lampa is read before you ask. Put the check first.")),
    "heap": L(
        t("Obyčejná proměnná zanikne s koncem svého bloku. Když má hodnota žít déle nebo velikost pole znáš až za běhu, vytvoříš ji na haldě. "
          "new int(5) si vyhradí paměť a vrátí její adresu. Od té chvíle je paměť tvoje, dokud neřekneš delete. "
          "Každé new potřebuje právě jedno delete, pole z new int[n] se uvolní přes delete[].",
          "An ordinary variable dies at the end of its block. When a value must live longer, or you learn an array's size only at run time, you create it on the heap. "
          "new int(5) reserves memory and returns its address. From then on the memory is yours until you say delete. "
          "Every new needs exactly one delete, and an array from new int[n] is freed with delete[]."),
        """int truhla() {
    int* zlato = new int({v});
    *zlato += 5;
    int vysledek = *zlato;
    delete zlato;
    return vysledek;
}
""", "truhla", 10,
        t("Hodnotu si nejdřív opíšeme do vysledek, potom teprve paměť vrátíme.",
          "We copy the value into vysledek first and only then give the memory back."),
        t("Co se stane, když na delete zapomeneš?", "What happens if you forget delete?"),
        [t("Paměť zůstane zabraná do konce programu", "The memory stays taken until the program ends"),
         t("Uvolní se na konci funkce", "It is freed at the end of the function"),
         t("Kód se nepřeloží", "The code does not compile")], 0,
        t("Na konci funkce zanikne jen ukazatel, ne to, na co míří. Tomu se říká únik paměti.",
          "The end of the function destroys only the pointer, not what it points to. This is called a memory leak."),
        t("Ke každému new najdi jedno delete na každé cestě ven z funkce.", "Match every new with one delete on every path out of the function."),
        t("delete zlato; return *zlato;\nPo delete už paměť není tvoje a čtení je nedefinované chování. Hodnotu si ulož předem.",
          "delete zlato; return *zlato;\nAfter delete the memory is no longer yours and reading it is undefined behaviour. Save the value beforehand.")),
    "raii": L(
        t("Kdo ručně něco otevře, musí to na každé cestě ven zase zavřít. Stačí jeden return nebo výjimka navíc a zapomene se. "
          "C++ to řeší objektem: konstruktor zdroj získá, destruktor ho vrátí. Destruktor lokálního objektu proběhne sám, jakmile jeho blok skončí, i když ho ukončí return nebo výjimka. "
          "Tomuto zvyku se říká RAII a stojí na něm vector, string i chytré ukazatele.",
          "If you open something by hand, you must close it on every way out. One extra return or exception and it is forgotten. "
          "C++ solves this with an object: the constructor acquires the resource, the destructor gives it back. A local object's destructor runs by itself when its block ends, even through return or an exception. "
          "This habit is called RAII, and vector, string and smart pointers are built on it."),
        """class Svice {
public:
    Svice(int cislo) : cislo_(cislo) { print(cislo_); }
    ~Svice() { print(-cislo_); }
private:
    int cislo_;
};

void obrad() {
    Svice svice({v});
    print(0);
}
""", "obrad", 3,
        t("Zapálení, obřad, zhasnutí. O zhasnutí nikdo nežádal, udělal ho destruktor na konci funkce.",
          "Light, ritual, out. Nobody asked for the candle to go out, the destructor did it at the end of the function."),
        t("Funkce skončí předčasně přes return. Uvolní se její lokální vector?", "A function leaves early through return. Is its local vector freed?"),
        [t("ano", "yes"), t("ne", "no")], 0,
        t("Destruktor se volá při každém odchodu z bloku, i přes return nebo výjimku.",
          "The destructor runs on every exit from the block, including return and exceptions."),
        t("Zdroj svěř objektu. Uklidí ho jeho destruktor.", "Hand the resource to an object. Its destructor cleans up."),
        t("int* p = new int(5); if (chyba) return; delete p;\nPředčasný return delete přeskočí a paměť unikne. Objekt jako std::unique_ptr by se uklidil sám.",
          "int* p = new int(5); if (chyba) return; delete p;\nThe early return skips delete and the memory leaks. An object such as std::unique_ptr would clean itself up.")),
    "smart_pointers": L(
        t("U syrového ukazatele z new musíš hlídat, kdo zavolá delete. std::unique_ptr je majitel, který to udělá sám, když zanikne. "
          "Vytvoříš ho přes std::make_unique<int>(7) a čteš z něj jako dřív přes *. Majitel smí být jen jeden, proto nejde zkopírovat. "
          "Předat ho můžeš: std::move(poklad) přesune vlastnictví a z poklad zbude nullptr. Když majitelů opravdu potřebuješ víc, je tu std::shared_ptr.",
          "With a raw pointer from new you must track who calls delete. std::unique_ptr is an owner that does it by itself when it is destroyed. "
          "You create it with std::make_unique<int>(7) and read it with * as before. There may be only one owner, so it cannot be copied. "
          "You can hand it over: std::move(poklad) moves the ownership and leaves poklad as nullptr. If you truly need several owners, there is std::shared_ptr."),
        """int predani() {
    std::unique_ptr<int> poklad = std::make_unique<int>({v});
    std::unique_ptr<int> truhla = std::move(poklad);
    if (poklad == nullptr) return *truhla;
    return 0;
}
""", "predani", 7,
        t("Hodnotu teď vlastní truhla. Žádné delete tu není, a přesto nic neunikne.",
          "truhla owns the value now. There is no delete, yet nothing leaks."),
        t("Kdo uvolní paměť, kterou drží unique_ptr?", "Who frees the memory held by a unique_ptr?"),
        [t("ty přes delete", "you, with delete"), t("jeho destruktor", "its destructor"), t("nikdo", "nobody")], 1,
        t("Zanikne ukazatel, zanikne i hodnota. Ruční delete by ji smazal podruhé.",
          "When the pointer dies, so does the value. A manual delete would free it twice."),
        t("Místo new použij std::make_unique a delete nepiš vůbec.", "Use std::make_unique instead of new and write no delete at all."),
        t("std::unique_ptr<int> kopie = poklad;\nVznikli by dva majitelé, proto se to nepřeloží. Buď předej vlastnictví přes std::move(poklad), nebo jen čti *poklad.",
          "std::unique_ptr<int> kopie = poklad;\nThat would make two owners, so it does not compile. Either hand over ownership with std::move(poklad) or just read *poklad.")),
    "constructors": L(
        t("Nový objekt by neměl ani chvíli existovat rozbitý, třeba golem bez síly. Konstruktor je funkce se jménem třídy a bez návratového typu, "
          "která proběhne při vzniku objektu. Za dvojtečkou je seznam, který členům dá první hodnoty ještě před tělem. "
          "Protějšek ~Golem() je destruktor, ten proběhne při zániku.",
          "A new object should never exist half-made, say a golem without strength. A constructor is a function with the class's name and no return type "
          "that runs when the object is created. After the colon comes a list that gives members their first values before the body runs. "
          "Its counterpart ~Golem() is the destructor, which runs when the object is destroyed."),
        """class Golem {
public:
    Golem(int sila) : sila_(sila), hp_(sila * 10) {}
    int hp() const { return hp_; }
    int utok() const { return sila_ + 1; }
private:
    int sila_;
    int hp_;
};

int zkus() {
    Golem g({v});
    return g.hp() + g.utok();
}
""", "zkus", 3,
        t("Golem g(3) zavolá konstruktor: síla 3, životy 30. K nim se přičte útok 4.",
          "Golem g(3) calls the constructor: strength 3, health 30. The attack of 4 is added."),
        t("Kdy proběhne konstruktor?", "When does the constructor run?"),
        [t("Při vytvoření objektu", "When the object is created"), t("Při prvním volání metody", "At the first method call"),
         t("Na konci programu", "At the end of the program")], 0,
        t("Než můžeš objekt použít, konstruktor už doběhl.", "By the time you can use the object, the constructor has finished."),
        t("Každý člen nastav v seznamu za dvojtečkou, ať objekt vznikne hotový.",
          "Set every member in the list after the colon so that the object starts complete."),
        t("Golem g;\nTřída má jen konstruktor s parametrem, takže bez síly golem vzniknout neumí a kód se nepřeloží. Napiš Golem g(3);",
          "Golem g;\nThe class only has a constructor with a parameter, so a golem without strength cannot be created and the code does not compile. Write Golem g(3);")),
    "encapsulation": L(
        t("Kdyby do měšce mohl sahat kdokoli, jednou by v něm bylo -500 a ty bys hledal viníka po celém programu. "
          "Část private: je přístupná jen metodám třídy. Zbytek programu používá metody v public: a ty hlídají pravidla na jediném místě. "
          "Slovo const za závorkami metody slibuje, že objekt jen čte.",
          "If anyone could reach into the purse, one day it would hold -500 and you would search the whole program for the culprit. "
          "The private: part is open only to the class's own methods. The rest of the program uses the methods in public:, which enforce the rules in one place. "
          "The word const after a method's parentheses promises that it only reads the object."),
        """class Mesec {
public:
    void pridej(int kolik) {
        if (kolik > 0) zlato_ += kolik;
    }
    int zlato() const { return zlato_; }
private:
    int zlato_ = 10;
};

int zkus() {
    Mesec m;
    m.pridej({v});
    return m.zlato();
}
""", "zkus", 5,
        t("Zkus záporné číslo. Metoda ho odmítne a v měšci zůstane 10.", "Try a negative number. The method rejects it and the purse keeps 10."),
        t("Kdo smí měnit člen v části private?", "Who may change a member in the private part?"),
        [t("kdokoli", "anyone"), t("metody té třídy", "methods of that class"), t("jen main", "only main")], 1,
        t("Když je hodnota špatně, stačí projít metody třídy.", "If the value is wrong, you only need to check the class's methods."),
        t("Data dej do private a nabídni metody, které pravidla dodrží.", "Put data in private and offer methods that keep the rules."),
        t("m.zlato_ = 1000;\nPřímý zápis do soukromého členu zvenku se nepřeloží. Použij veřejnou metodu m.pridej(990);",
          "m.zlato_ = 1000;\nWriting to a private member from outside does not compile. Use the public method m.pridej(990);")),
    "inheritance": L(
        t("Rytíř i mág mají životy a psát totéž dvakrát znamená dvakrát to opravovat. class Rytir : public Postava řekne, že rytíř je postava: "
          "zdědí její členy a metody a přidá své. Nejdřív se postaví předek, proto konstruktor potomka v seznamu volá Postava(…). "
          "Co je v předkovi protected, vidí i potomci. Co je private, vidí jen předek.",
          "A knight and a mage both have health, and writing it twice means fixing it twice. class Rytir : public Postava says a knight is a character: "
          "it inherits the members and methods and adds its own. The base is built first, so the derived constructor calls Postava(…) in its list. "
          "Derived classes can see what is protected in the base. What is private only the base can see."),
        """class Postava {
public:
    Postava(int hp) : hp_(hp) {}
    int hp() const { return hp_; }
protected:
    int hp_;
};

class Rytir : public Postava {
public:
    Rytir(int hp) : Postava(hp + 20) {}
    void odpocin() { hp_ += 5; }
};

int zkus() {
    Rytir r({v});
    r.odpocin();
    return r.hp();
}
""", "zkus", 50,
        t("Metodu hp() třída Rytir nenapsala, zdědila ji. Brnění přidalo 20 a odpočinek 5.",
          "The class Rytir did not write hp(), it inherited it. Armour added 20 and rest 5."),
        t("Který konstruktor doběhne první, když vzniká Rytir?", "Which constructor finishes first when a Rytir is created?"),
        ["Rytir", "Postava"], 1,
        t("Potomek stojí na předkovi, proto se předek postaví dřív.", "The derived part stands on the base, so the base is built first."),
        t("Společné věci dej do předka a potomkovi přidej jen to, čím se liší.",
          "Put what is shared in the base and give the derived class only what differs."),
        t("class Rytir : Postava\nBez slova public je u class dědičnost soukromá a r.hp() zvenku nepůjde zavolat. Napiš : public Postava.",
          "class Rytir : Postava\nWithout the word public, inheritance in a class is private and r.hp() cannot be called from outside. Write : public Postava.")),
    "virtual": L(
        t("Hra chce říct každému zvířeti „zaútoč“ a nechce řešit, jestli je to drak, nebo myš. Když metodu v předkovi označíš virtual, "
          "volání přes referenci nebo ukazatel na předka najde verzi skutečného objektu. Potomek svou verzi označí override. "
          "Zápis = 0 místo těla znamená „tohle musí dodat potomek“ a předek je pak abstraktní. Předek má mít i virtual destruktor.",
          "The game wants to tell every beast “attack” without caring whether it is a dragon or a mouse. If you mark a base method virtual, "
          "a call through a reference or pointer to the base finds the version of the actual object. The derived class marks its version override. "
          "Writing = 0 instead of a body means “the derived class must supply this”, and the base becomes abstract. The base should have a virtual destructor too."),
        """class Zvire {
public:
    virtual ~Zvire() = default;
    virtual int utok() const { return 1; }
};

class Drak : public Zvire {
public:
    int utok() const override { return {v}; }
};

int zmer(const Zvire& z) { return z.utok(); }

int zkus() {
    Drak d;
    Zvire mys;
    return zmer(d) + zmer(mys);
}
""", "zkus", 9,
        t("zmer zná jen typ Zvire, a přesto u draka zavolala dračí útok. Myš přidala 1.",
          "zmer only knows the type Zvire, yet for the dragon it called the dragon's attack. The mouse (mys) added 1."),
        t("K čemu je dobré override?", "What is override good for?"),
        [t("Zrychlí volání", "It speeds up the call"),
         t("Překladač ohlídá, že něco opravdu přepisuješ", "The compiler checks that you really override something"),
         t("Zavolá i verzi předka", "It also calls the base version")], 1,
        t("Překlep ve jménu nebo chybějící const pak skončí chybou překladu místo tichou novou metodou.",
          "A typo in the name or a missing const then becomes a compile error instead of a silent new method."),
        t("Metoda předka je virtual, potomkova override a volá se přes & nebo *.",
          "The base method is virtual, the derived one override, and you call it through & or *."),
        t("int zmer(Zvire z)\nBez & se z draka zkopíruje jen část Zvire a útok je zase 1. Parametr má být const Zvire& z.",
          "int zmer(Zvire z)\nWithout & only the Zvire part of the dragon is copied and the attack is 1 again. The parameter should be const Zvire& z.")),
    "rule_of_five": L(
        t("Co se má stát, když objekt zkopíruješ? C++ zkopíruje každý člen. U čísla nebo vectoru vznikne samostatná kopie, u ukazatele z new jen druhá stejná adresa. "
          "Kdo píše vlastní destruktor s delete, musí proto napsat i kopírovací konstruktor, kopírovací přiřazení a přesouvací dvojici, dohromady pět. "
          "Pravidlo nuly je pohodlnější: drž data ve vectoru, stringu nebo unique_ptr a nepiš z té pětice nic.",
          "What should happen when you copy an object? C++ copies every member. A number or a vector gives an independent copy, a pointer from new only a second copy of the same address. "
          "So if you write your own destructor with delete, you must also write the copy constructor, the copy assignment and the two move versions, five in total. "
          "The rule of zero is easier: keep data in a vector, string or unique_ptr and write none of the five."),
        """class Batoh {
public:
    void pridej(int vec) { veci_.push_back(vec); }
    int pocet() const { return veci_.size(); }
private:
    std::vector<int> veci_;
};

void zkus() {
    Batoh muj;
    muj.pridej({v});
    Batoh kopie = muj;
    kopie.pridej(8);
    print(muj.pocet());
    print(kopie.pocet());
}
""", "zkus", 5,
        t("Kopie má dvě věci, tvůj batoh pořád jednu. Vector se zkopíroval celý a třída k tomu nepotřebovala nic navíc.",
          "The copy holds two items, your backpack still one. The vector was copied whole and the class needed nothing extra."),
        t("Třída má jediný člen std::string. Kolik z pěti speciálních metod musíš napsat?",
          "A class has a single member std::string. How many of the five special methods must you write?"),
        ["0", "3", "5"], 0,
        t("string se umí zkopírovat, přesunout i uklidit sám.", "A string can copy, move and clean up by itself."),
        t("Nejlepší je pravidlo nuly: vlastnictví nech na vectoru, stringu a chytrých ukazatelích.",
          "Prefer the rule of zero: leave ownership to vector, string and smart pointers."),
        t("~Batoh() { delete vec_; } a žádné vlastní kopírování. Po Batoh b = a; mají oba stejný ukazatel a smažou ho dvakrát.",
          "~Batoh() { delete vec_; } with no copy operations of its own. After Batoh b = a; both hold the same pointer and delete it twice.")),
    "operator_overloading": L(
        t("Mince ve vlastní struktuře nejde sečíst zápisem a + b, protože C++ neví, co u nich plus znamená. Můžeš mu to říct. "
          "Operátor je obyčejná funkce se jménem operator+, která dostane levou a pravou stranu a vrátí výsledek. "
          "Když pak napíšeš a + b, překladač zavolá operator+(a, b). Přetěžuj jen tam, kde je význam každému jasný.",
          "Coins in your own struct cannot be added with a + b, because C++ does not know what plus means for them. You can tell it. "
          "An operator is an ordinary function named operator+ that receives the left and right side and returns the result. "
          "When you then write a + b, the compiler calls operator+(a, b). Overload only where the meaning is obvious to everyone."),
        """struct Mince {
    int zlato;
};

Mince operator+(Mince a, Mince b) {
    return Mince{a.zlato + b.zlato};
}

int zkus() {
    Mince moje{{v}};
    Mince nalez{8};
    Mince celkem = moje + nalez;
    return celkem.zlato;
}
""", "zkus", 5,
        t("moje + nalez zavolalo tvou funkci a vznikla nová Mince.", "moje + nalez called your function and created a new Mince."),
        t("Co zavolá překladač pro  a == b  u tvé struktury?", "What does the compiler call for  a == b  on your struct?"),
        ["operator==(a, b)", "a.equals(b)", "operator=(a, b)"], 0,
        t("Jméno funkce je slovo operator a za ním přesně ten znak, který píšeš.",
          "The function's name is the word operator followed by exactly the symbol you write."),
        t("Operátor je funkce: vezme obě strany a vrátí nový výsledek.", "An operator is a function: it takes both sides and returns a new result."),
        t("Mince operator+(Mince& a, Mince b) { a.zlato += b.zlato; return a; }\nSčítání tu potají změní levou minci. Od + každý čeká, že a i b zůstanou stejné.",
          "Mince operator+(Mince& a, Mince b) { a.zlato += b.zlato; return a; }\nHere addition secretly changes the left coin. Everyone expects + to leave a and b alone.")),
    "lambdas": L(
        t("Někdy potřebuješ malou funkci jen na jednom místě, třeba pravidlo pro řazení. Lambda je funkce napsaná rovnou tam, kde ji použiješ. "
          "[bonus] říká, co si bere z okolí, (int sila) jsou parametry a v { } je tělo. [bonus] si uloží kopii v okamžiku vzniku, [&bonus] pracuje s původní proměnnou. "
          "Uložíš ji do auto a voláš jako každou funkci.",
          "Sometimes you need a small function in one place only, such as a sorting rule. A lambda is a function written right where you use it. "
          "[bonus] says what it takes from its surroundings, (int sila) are the parameters and { } holds the body. [bonus] stores a copy at creation, [&bonus] works with the original variable. "
          "Store it in an auto and call it like any function."),
        """int zkus() {
    int bonus = {v};
    auto zesil = [bonus](int sila) { return sila + bonus; };
    bonus = 100;
    return zesil(10);
}
""", "zkus", 5,
        t("Změna na 100 už výsledek neovlivnila, lambda má vlastní kopii. S [&bonus] by vyšlo 110.",
          "Changing it to 100 had no effect, the lambda has its own copy. With [&bonus] you would get 110."),
        t("int n = 1;  auto f = [&n]() { n++; };  f(); f();  Kolik je n?", "int n = 1;  auto f = [&n]() { n++; };  f(); f();  What is n?"),
        ["1", "2", "3"], 2,
        t("Přes & mění lambda původní n a zavolala se dvakrát.", "With & the lambda changes the original n, and it was called twice."),
        t("Do [ ] napiš proměnné z okolí, které tělo lambdy potřebuje.", "List in [ ] the surrounding variables the lambda's body needs."),
        t("[](int sila) { return sila + bonus; }\nPrázdné [ ] znamená, že si lambda nebere nic, takže bonus nezná a kód se nepřeloží. Napiš [bonus].",
          "[](int sila) { return sila + bonus; }\nAn empty [ ] means the lambda takes nothing, so it does not know bonus and does not compile. Write [bonus].")),
    "containers": L(
        t("Ve skladu chceš najít počet mečů podle jména, ne procházet celý seznam. std::map<std::string, int> spojuje klíč s hodnotou: sklad[\"mec\"] = 2. "
          "Klíč je v mapě jen jednou a mapa je drží seřazené. std::set si pamatuje jen klíče a hodí se na otázku „už jsem to viděl?“. "
          "unordered_map a unordered_set jsou obvykle rychlejší, ale pořadí neurčují.",
          "In a warehouse you want to look up swords by name, not walk the whole list. std::map<std::string, int> links a key to a value: sklad[\"mec\"] = 2. "
          "Each key is there only once and the map keeps them sorted. std::set stores only keys and suits the question “have I seen this?”. "
          "unordered_map and unordered_set are usually faster but give no order."),
        """int zkus() {
    std::map<std::string, int> sklad;
    sklad["mec"] = 2;
    sklad["luk"] = 1;
    sklad["mec"] += {v};
    return sklad["mec"];
}
""", "zkus", 3,
        t("Druhý zápis pod klíčem mec změnil stejnou hodnotu. V mapě jsou pořád dva klíče.",
          "The second write under the key mec (sword) changed the same value. The map still has two keys."),
        t("std::set<int> s = {3, 1, 3};  Kolik prvků má s?", "std::set<int> s = {3, 1, 3};  How many elements does s have?"),
        ["2", "3"], 0,
        t("Množina drží každou hodnotu jen jednou.", "A set keeps each value only once."),
        t("Hledáš podle jména? Mapa. Zajímá tě jen, jestli už to tam je? Množina.",
          "Looking up by name? Use a map. Only care whether it is there? Use a set."),
        t("if (sklad[\"stit\"] > 0)\nHranaté závorky chybějící klíč rovnou vytvoří s nulou. Na otázku, jestli tam je, použij sklad.count(\"stit\") > 0.",
          "if (sklad[\"stit\"] > 0)\nSquare brackets create a missing key with zero. To ask whether it is there, use sklad.count(\"stit\") > 0.")),
    "stl_algorithms": L(
        t("Řazení, hledání nebo součet už někdo napsal, odladil a dal do knihovny. <algorithm> má std::sort, std::find_if, std::count_if a std::transform, "
          "<numeric> má std::accumulate. Každý algoritmus dostane začátek a konec rozsahu, tedy v.begin() a v.end(). "
          "Pravidlo mu předáš lambdou, třeba podle čeho řadit nebo co počítat.",
          "Sorting, searching and summing have already been written, tested and put in a library. <algorithm> has std::sort, std::find_if, std::count_if and std::transform, "
          "<numeric> has std::accumulate. Each algorithm takes the start and end of a range, v.begin() and v.end(). "
          "You pass the rule as a lambda, for example what to sort by or what to count."),
        """void zkus() {
    std::vector<int> sily = {5, {v}, 9};
    std::sort(sily.begin(), sily.end());
    print(sily[0]);
    print(std::accumulate(sily.begin(), sily.end(), 0));
    auto silna = [](int s) { return s > 4; };
    print(std::count_if(sily.begin(), sily.end(), silna));
}
""", "zkus", 2,
        t("Nejmenší síla, součet a počet sil větších než 4. Ani jeden vlastní cyklus.",
          "The smallest strength, the sum and how many are above 4. Not a single hand-written loop."),
        t("Co vrátí std::find, když hodnotu nenajde?", "What does std::find return when the value is missing?"),
        ["-1", "v.end()", "nullptr"], 1,
        t("Vrací iterátor. Konec rozsahu znamená „nikde není“, proto ho před čtením porovnej s v.end().",
          "It returns an iterator. The end of the range means “not found”, so compare it with v.end() before reading."),
        t("Než napíšeš cyklus, zkus najít hotový algoritmus a dej mu begin() a end().",
          "Before writing a loop, look for a ready-made algorithm and give it begin() and end()."),
        t("std::accumulate(vahy.begin(), vahy.end(), 0)\nU vectoru desetinných čísel určí celá nula typ int a desetiny se ztratí. Začni 0.0.",
          "std::accumulate(vahy.begin(), vahy.end(), 0)\nFor a vector of decimals the whole zero sets the type to int and the decimals are lost. Start with 0.0.")),
    "optional": L(
        t("Co má vrátit funkce, která nemá co vrátit? Hodnota -1 může být i platný výsledek a volající si jí nevšimne. "
          "std::optional<int> v sobě má buď číslo, nebo nic. Výsledek vrátíš normálně přes return, prázdno přes return std::nullopt. "
          "Volající se nejdřív zeptá if (podil), pak čte *podil. Kratší cesta je podil.value_or(0) s náhradní hodnotou.",
          "What should a function return when it has nothing to return? The value -1 may be a valid result and the caller will not notice. "
          "std::optional<int> holds either a number or nothing. You return a result as usual, and emptiness with return std::nullopt. "
          "The caller asks if (podil) first, then reads *podil. A shorter way is podil.value_or(0) with a fallback."),
        """std::optional<int> rozdel(int zlato, int lidi) {
    if (lidi == 0) return std::nullopt;
    return zlato / lidi;
}

int zkus() {
    std::optional<int> podil = rozdel(20, {v});
    if (!podil) return -1;
    return *podil;
}
""", "zkus", 4,
        t("Zkus 0 lidí. Funkce nespadne, vrátí prázdno a zkus na to zareaguje.",
          "Try 0 people. The function does not crash, it returns nothing and zkus reacts to it."),
        t("std::optional<int> o;  Kolik je o.value_or(7)?", "std::optional<int> o;  What is o.value_or(7)?"),
        ["0", "7", t("chyba překladu", "compile error")], 1,
        t("Nic v něm není, použije se náhradní hodnota.", "It holds nothing, so the fallback is used."),
        t("Když výsledek nemusí existovat, vrať std::optional a prázdno zapiš jako std::nullopt.",
          "If a result may not exist, return std::optional and write emptiness as std::nullopt."),
        t("int podil = *rozdel(20, 0);\nHvězdička u prázdného optional je nedefinované chování a nikdo tě nevaruje. Nejdřív se zeptej, nebo použij value_or.",
          "int podil = *rozdel(20, 0);\nUsing * on an empty optional is undefined behaviour and nobody warns you. Ask first or use value_or.")),
    "exceptions": L(
        t("Funkce hluboko v programu zjistí, že nemá dost many, ale neví, co s tím. Příkaz throw ji ukončí a pošle zprávu o chybě nahoru. "
          "Cestou zaniknou lokální objekty a hledá se nejbližší try, jehož catch tu chybu umí přijmout. Zbytek bloku try se přeskočí a pokračuje se v catch. "
          "Když výjimku nechytí nikdo, program skončí.",
          "A function deep in the program finds there is not enough mana but does not know what to do about it. throw ends it and sends the error upwards. "
          "Local objects are destroyed on the way and the nearest try whose catch accepts the error is found. The rest of the try block is skipped and execution continues in catch. "
          "If nobody catches the exception, the program ends."),
        """int sesli(int mana) {
    if (mana < 10) throw std::runtime_error("malo many");
    return mana * 2;
}

void zkus() {
    try {
        print(sesli({v}));
        print("hotovo");
    } catch (const std::exception& e) {
        print(e.what());
    }
}
""", "zkus", 3,
        t("Se třemi body many se hotovo vůbec nevypíše. Zkus 12.", "With three mana, hotovo (done) is never printed. Try 12."),
        t("V try jsou tři příkazy a druhý vyhodí výjimku. Provede se třetí?", "A try block has three statements and the second one throws. Does the third run?"),
        [t("ano", "yes"), t("ne", "no")], 1,
        t("Od throw se skáče rovnou do catch, zpátky se nevrací.", "From throw it jumps straight to catch and never comes back."),
        t("Chybu vyhoď tam, kde ji zjistíš, a chyť ji tam, kde víš, co s ní.",
          "Throw an error where you detect it and catch it where you know what to do."),
        t("catch (std::exception e)\nBez & se zkopíruje jen část předka a what() může místo malo many vrátit obecný text. Piš const std::exception& e.",
          "catch (std::exception e)\nWithout & only the base part is copied, and what() may return a generic text instead of malo many. Write const std::exception& e.")),
}
