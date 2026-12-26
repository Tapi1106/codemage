"""Minilekce C++ pro 2. dějství. Programy patří do skutečného kompilátoru, lekce je ukáže i s výstupem."""
from __future__ import annotations

from lessons_kit import P, t


def files(**parts: str) -> str:
    """Soubory projektu v jednom textu, stejně jako CompilerBackend.join_files. Jméno main_cpp znamená main.cpp."""
    names = {"CMakeLists": "CMakeLists.txt"}
    return "".join("// ===== soubor: %s =====\n%s" % (names.get(k, k.replace("_", ".")), v) for k, v in parts.items())


LESSONS = {
    "compiler": P(
        t("Svitky spouštěla hra. Vlastní program si vyrobíš sám. Kompilátor přečte main.cpp a příkaz g++ -std=c++20 main.cpp -o hra z něj udělá spustitelný soubor. "
          "Teprve ten spustíš: ./hra, na Windows hra.exe. Začíná se vždy ve funkci main a return 0 řekne systému, že vše dopadlo dobře. "
          "Po každé změně kódu musíš přeložit znovu, jinak běží stará verze.",
          "The game ran your scrolls. A program of your own you build yourself. The compiler reads main.cpp and the command g++ -std=c++20 main.cpp -o hra turns it into an executable file. "
          "Only then do you run it: ./hra, or hra.exe on Windows. Execution always starts in the function main, and return 0 tells the system that all went well. "
          "After every change you must compile again, otherwise the old version runs."),
        """#include <iostream>

int main() {
    int uhli = 7;
    std::cout << "Uhli: " << uhli << "\\n";
    std::cout << "Zitra: " << uhli * 2 << "\\n";
    return 0;
}
""", "Uhli: 7\nZitra: 14",
        t("Herní print tu není. Vypisuje std::cout a každý řádek ukončíš sám přes \"\\n\".",
          "The game's print does not exist here. std::cout prints, and you end each line yourself with \"\\n\"."),
        t("Opravíš main.cpp a hned spustíš ./hra. Co poběží?", "You fix main.cpp and run ./hra right away. What runs?"),
        [t("Opravený program", "The fixed program"), t("Stará verze", "The old version"), t("Nic", "Nothing")], 1,
        t("Spustitelný soubor se změní až novým překladem.", "The executable only changes when you compile again."),
        t("Program se dělá ve dvou krocích: nejdřív přelož, potom spusť. Začíná v main.",
          "A program takes two steps: compile first, then run. It starts in main."),
        t("std::cout << uhli; bez řádku #include <iostream> nahoře. Kompilátor pak hlásí, že cout není členem std, protože jeho deklaraci nikdy neviděl.",
          "std::cout << uhli; without #include <iostream> at the top. The compiler then says that cout is not a member of std, because it has never seen its declaration.")),
    "compiler_errors": P(
        t("Hláška main.cpp:5:18: error: … není trest, ale adresa: soubor, řádek, sloupec a důvod. Oprav vždy první chybu a přelož znovu, další bývají jen její ozvěna. "
          "Druhý druh chyby přijde až po překladu. Linker spojuje hotové kusy a undefined reference to sila(int) znamená, že jsi funkci slíbil, ale nikde není její tělo. "
          "U té řádek nehledej, hledej chybějící definici nebo soubor.",
          "The message main.cpp:5:18: error: … is an address, not a punishment: file, line, column and reason. Always fix the first error and compile again, the rest are often just its echo. "
          "The second kind of error comes after compiling. The linker joins finished pieces, and undefined reference to sila(int) means you promised a function but its body is nowhere. "
          "Do not look for a line there, look for the missing definition or file."),
        """#include <iostream>

int sila(int uroven);    // slib: takova funkce existuje

int main() {
    std::cout << sila(4) << "\\n";
}

int sila(int uroven) {   // splneny slib: jeji telo
    return uroven * 3;
}
""", "12",
        t("Vyzkoušej si oba druhy. Bez středníku v main ohlásí chybu kompilátor, bez celé dolní funkce linker.",
          "Try both kinds. Remove the semicolon in main and the compiler complains, remove the whole lower function and the linker does."),
        t("Překlad vypsal 14 chyb. Kterou opravíš jako první?", "The build printed 14 errors. Which one do you fix first?"),
        [t("první", "the first"), t("poslední", "the last"), t("tu nejdelší", "the longest")], 0,
        t("Po první chybě je kompilátor zmatený a hlásí i místa, která jsou v pořádku.",
          "After the first error the compiler is confused and also reports places that are fine."),
        t("Je v hlášce soubor:řádek a error? Chyba je v zápisu. Je tam undefined reference? Chybí tělo funkce nebo soubor.",
          "Does the message have file:line and error? The code is written wrong. Does it say undefined reference? A function body or a file is missing."),
        t("int sila(int uroven); v programu a dole int sila(double uroven) { … }. Kvůli jinému typu je to jiná funkce, slib zůstal nesplněný a linker hlásí undefined reference.",
          "int sila(int uroven); in the program and int sila(double uroven) { … } below. The different type makes it another function, the promise stays unfulfilled and the linker reports undefined reference.")),
    "cin": P(
        t("Program má počítat s čísly, která při psaní kódu neznáš. std::cin >> x vezme ze vstupu další hodnotu, mezery a konce řádků přeskočí. "
          "Celý výraz navíc řekne, jestli se čtení povedlo. Proto while (std::cin >> x) čte, dokud vstup neskončí nebo nenarazí na něco, co není číslo. "
          "Celý řádek i s mezerami přečte std::getline(std::cin, radek).",
          "Your program should work with numbers you do not know while writing it. std::cin >> x takes the next value from the input and skips spaces and line ends. "
          "The whole expression also tells you whether the reading worked. That is why while (std::cin >> x) reads until the input ends or something is not a number. "
          "A whole line including spaces is read by std::getline(std::cin, radek)."),
        """#include <iostream>

int main() {
    int teplota = 0;
    int horkych = 0;
    while (std::cin >> teplota) {
        if (teplota > 100) horkych++;
    }
    std::cout << "Horkych peci: " << horkych << "\\n";
}
""", "Horkych peci: 2",
        t("Tři čísla, tři kola cyklu. Čtvrté čtení se nepovede a cyklus skončí.",
          "Three numbers, three rounds. The fourth read fails and the loop ends."),
        t("Na vstupu je  Jan Novy  a program udělá std::cin >> jmeno; Co bude v jmeno?",
          "The input is  Jan Novy  and the program does std::cin >> jmeno; What is in jmeno?"),
        ["Jan Novy", "Jan", "Novy"], 1,
        t(">> čte jen po první mezeru. Zbytek čeká na další čtení.", ">> reads only up to the first space. The rest waits for the next read."),
        t("Neznáš počet hodnot? Čti v podmínce: while (std::cin >> x).", "Do not know how many values there are? Read in the condition: while (std::cin >> x)."),
        t("while (!std::cin.eof()) { std::cin >> x; soucet += x; }\nKonec vstupu se pozná až po nepovedeném čtení, takže poslední kolo přičte předchozí číslo podruhé. Čti přímo v podmínce.",
          "while (!std::cin.eof()) { std::cin >> x; soucet += x; }\nThe end of input is noticed only after a failed read, so the last round adds the previous number a second time. Read in the condition itself."),
        stdin="80 120 150\n"),
    "multi_file": P(
        t("V jednom souboru se za chvíli nevyznáš a každá drobnost překládá všechno znovu. Program se proto dělí. Hlavička mesto.h říká, co existuje: podpisy funkcí a třídy. "
          "Soubor mesto.cpp říká, jak to funguje: těla funkcí. Kdo chce funkci použít, napíše #include \"mesto.h\". "
          "Každý .cpp se přeloží zvlášť a pak se spojí: g++ main.cpp mesto.cpp -o hra.",
          "You soon get lost in a single file, and every small change recompiles everything. So programs are split. The header mesto.h says what exists: function signatures and classes. "
          "The file mesto.cpp says how it works: the function bodies. Whoever wants to use a function writes #include \"mesto.h\". "
          "Each .cpp is compiled on its own and then joined: g++ main.cpp mesto.cpp -o hra."),
        files(main_cpp="""#include <iostream>
#include "mesto.h"

int main() {
    std::cout << myto(3) << "\\n";
}
""", mesto_h="""#pragma once

int myto(int vozy);
""", mesto_cpp="""#include "mesto.h"

int myto(int vozy) {
    return vozy * 5;
}
"""), "15",
        t("main.cpp zná z hlavičky jen podpis funkce myto. Tělo k němu připojí až linker.",
          "From the header, main.cpp only knows the signature of myto. The linker attaches the body later."),
        t("Kam patří tělo funkce myto?", "Where does the body of myto belong?"),
        ["mesto.h", "mesto.cpp", "main.cpp"], 1,
        t("Do hlavičky jde podpis se středníkem, tělo je v jediném .cpp.", "The header gets the signature with a semicolon, the body lives in a single .cpp."),
        t("Podpis do .h, tělo do .cpp a hlavičku vlož všude, kde funkci používáš.",
          "Signature in the .h, body in the .cpp, and include the header wherever you use the function."),
        t("#include \"mesto.cpp\"\nTělo funkce se vloží do main.cpp a podruhé se přeloží v mesto.cpp. Linker pak hlásí multiple definition. Vkládej jen mesto.h.",
          "#include \"mesto.cpp\"\nThe function body is pasted into main.cpp and compiled a second time in mesto.cpp. The linker then reports multiple definition. Include only mesto.h.")),
    "include_guards": P(
        t("#include dělá prostou věc: na své místo zkopíruje text celého souboru. Když main.cpp vloží brana.h i hrad.h a hrad.h si brana.h vkládá taky, "
          "ocitne se struktura Brana v jednom .cpp dvakrát a kompilátor hlásí redefinition. "
          "Řádek #pragma once na začátku hlavičky řekne: podruhé už mě nevkládej. Stejně slouží starší trojice #ifndef, #define a #endif.",
          "#include does a simple thing: it copies the text of the whole file into its place. If main.cpp includes both brana.h and hrad.h, and hrad.h includes brana.h too, "
          "the struct Brana ends up in one .cpp twice and the compiler reports a redefinition. "
          "The line #pragma once at the top of a header says: do not include me a second time. The older trio #ifndef, #define and #endif does the same."),
        files(main_cpp="""#include <iostream>
#include "brana.h"
#include "hrad.h"

int main() {
    Hrad h{Brana{4}, 2};
    std::cout << h.brana.sirka * h.veze << "\\n";
}
""", brana_h="""#pragma once

struct Brana { int sirka; };
""", hrad_h="""#pragma once
#include "brana.h"

struct Hrad { Brana brana; int veze; };
"""), "8",
        t("brana.h přišla do main.cpp dvěma cestami, ale vložila se jen jednou.",
          "brana.h reached main.cpp by two paths but was included only once."),
        t("Kam patří #pragma once?", "Where does #pragma once belong?"),
        [t("na začátek každé hlavičky", "at the top of every header"), t("na začátek main.cpp", "at the top of main.cpp"),
         t("před každý #include", "before every #include")], 0,
        t("Chrání soubor, ve kterém stojí. Soubory .cpp se nevkládají, tak ho nepotřebují.",
          "It protects the file it stands in. A .cpp file is never included, so it does not need it."),
        t("Každou hlavičku začni řádkem #pragma once.", "Start every header with #pragma once."),
        t("#ifndef BRANA_H v souboru hrad.h, zkopírované z brana.h. Jméno už je obsazené, takže se obsah hrad.h celý přeskočí a typ Hrad neexistuje. Každá hlavička potřebuje vlastní jméno.",
          "#ifndef BRANA_H in hrad.h, copied over from brana.h. The name is already taken, so all of hrad.h is skipped and the type Hrad does not exist. Every header needs its own name.")),
    "linking": P(
        t("Deklarace je slib: int dan(int cena); říká, že funkce někde je. Definice má tělo a slib plní. Slibovat můžeš v kolika souborech chceš, tělo smí být v celém programu jen jedno. "
          "Linker ke každému volání hledá právě to jedno tělo. Když chybí, hlásí undefined reference, když jsou dvě, multiple definition. "
          "Pomocnou funkci, kterou jiné soubory vidět nemají, označ static.",
          "A declaration is a promise: int dan(int cena); says the function is somewhere. A definition has the body and keeps the promise. You may promise in as many files as you like, but the whole program may have only one body. "
          "For every call the linker looks for that one body. If it is missing, you get undefined reference, if there are two, multiple definition. "
          "Mark a helper function that other files should not see as static."),
        files(main_cpp="""#include <iostream>

int dan(int cena);   // deklarace, bez tela

int main() {
    std::cout << dan(43) << "\\n";
}
""", dan_cpp="""static int naDesitky(int x) {   // vidi ji jen dan.cpp
    return x / 10 * 10;
}

int dan(int cena) {             // jedina definice
    return naDesitky(cena) / 2;
}
"""), "20",
        t("43 se srovná na 40 a polovina je 20. Funkci naDesitky by z main.cpp zavolat nešlo.",
          "43 becomes 40 and half of it is 20. main.cpp could not call naDesitky."),
        t("Linker hlásí multiple definition of dan. Co se stalo?", "The linker reports multiple definition of dan. What happened?"),
        [t("Tělo funkce dan chybí", "The body of dan is missing"), t("Tělo funkce dan je v programu dvakrát", "The body of dan is in the program twice"),
         t("Funkce dan má špatné parametry", "dan has the wrong parameters")], 1,
        t("Nech jedno tělo a ostatním souborům dej jen deklaraci.", "Keep one body and give the other files only the declaration."),
        t("Undefined reference: přidej tělo nebo zapomenutý .cpp. Multiple definition: jedno tělo odstraň.",
          "Undefined reference: add the body or the forgotten .cpp. Multiple definition: remove one body."),
        t("int dan(int cena) { return cena / 2; } přímo v hlavičce. Každý .cpp, který ji vloží, dostane vlastní tělo a linker najde víc definic. Přesuň tělo do .cpp, nebo před něj napiš inline.",
          "int dan(int cena) { return cena / 2; } right in a header. Every .cpp that includes it gets its own body and the linker finds several definitions. Move the body to a .cpp or put inline before it.")),
    "complexity": P(
        t("Na deseti položkách je rychlé všechno. Důležité je, co se stane, když jich bude milion. Zápis O(…) říká, jak roste počet kroků s velikostí vstupu n. "
          "Jeden průchod je O(n). Dva vnořené průchody jsou O(n²): desetkrát víc dat znamená stokrát víc práce. "
          "Půlení seřazených dat je O(log n) a i u milionu položek stačí asi 20 kroků. Hledej nejdřív průchod schovaný v jiném průchodu.",
          "Everything is fast on ten items. What matters is what happens with a million. The notation O(…) says how the number of steps grows with the input size n. "
          "One pass is O(n). Two nested passes are O(n²): ten times more data means a hundred times more work. "
          "Halving sorted data is O(log n), and about 20 steps are enough even for a million items. Look first for a pass hidden inside another pass."),
        """#include <iostream>

int main() {
    const int n = 1000;
    int pruchod = 0;
    int vnorene = 0;
    int puleni = 0;
    for (int i = 0; i < n; i++) pruchod++;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) vnorene++;
    for (int zbyva = n; zbyva > 1; zbyva /= 2) puleni++;
    std::cout << pruchod << " " << vnorene << " " << puleni << "\\n";
}
""", "1000 1000000 9",
        t("Stejných 1000 položek a 9, tisíc, nebo milion kroků. Rozdíl dělá postup, ne počítač.",
          "The same 1000 items and 9, a thousand or a million steps. The method makes the difference, not the computer."),
        t("Program O(n²) zpracuje 1000 položek za 1 sekundu. Jak dlouho mu asi potrvá 10 000?",
          "An O(n²) program handles 1000 items in 1 second. Roughly how long will 10,000 take?"),
        [t("10 sekund", "10 seconds"), t("100 sekund", "100 seconds"), t("1 sekundu", "1 second")], 1,
        t("Dat je desetkrát víc, kroků 10 · 10 = 100krát víc.", "Ten times more data, 10 · 10 = 100 times more steps."),
        t("Spočítej, kolikrát se pro n položek provede nejvnitřnější řádek.", "Count how many times the innermost line runs for n items."),
        t("for (int x : zbozi) if (std::find(videne.begin(), videne.end(), x) != videne.end()) …\nVidíš jeden cyklus, ale std::find prochází vector znovu pro každé x. Je to schované O(n²).",
          "for (int x : zbozi) if (std::find(videne.begin(), videne.end(), x) != videne.end()) …\nYou see one loop, but std::find walks the vector again for every x. It is a hidden O(n²).")),
    "container_choice": P(
        t("Kontejner vybírej podle toho, co s daty děláš nejčastěji. Začni vectorem: rychle čte podle indexu a přidává na konec. "
          "Odebíráš zepředu jako ve frontě? std::deque. Hledáš podle klíče? std::unordered_map najde hodnotu v průměru hned, std::map o něco pomaleji, zato drží klíče seřazené. "
          "Ptáš se jen, jestli tam něco je? std::unordered_set. Potřebuješ pořád největší prvek? std::priority_queue.",
          "Pick a container by what you do with the data most often. Start with vector: it reads by index and appends at the end quickly. "
          "Taking from the front like a queue? std::deque. Looking up by key? std::unordered_map finds a value almost at once on average, std::map a little slower but with keys sorted. "
          "Only asking whether something is there? std::unordered_set. Always need the largest element? std::priority_queue."),
        """#include <deque>
#include <iostream>
#include <string>
#include <unordered_map>

int main() {
    std::deque<std::string> fronta = {"pekar", "kovar"};
    fronta.push_back("mlynar");
    fronta.pop_front();
    std::unordered_map<std::string, int> dluhy = {{"kovar", 12}, {"mlynar", 5}};
    std::cout << fronta.front() << " dluzi " << dluhy.at(fronta.front()) << "\\n";
}
""", "kovar dluzi 12",
        t("Fronta hlídá pořadí, mapa najde dluh podle jména. Každý kontejner dělá to, co umí nejlépe.",
          "The deque keeps the order, the map finds the debt by name. Each container does what it is best at."),
        t("Potřebuješ vypsat ceny seřazené podle jména zboží a hledat v nich. Co zvolíš?",
          "You need to print prices sorted by item name and also look them up. What do you choose?"),
        ["std::map", "std::unordered_map", "std::deque"], 0,
        t("map drží klíče seřazené a najde je v O(log n). unordered_map pořadí nezaručuje.",
          "map keeps the keys sorted and finds them in O(log n). unordered_map guarantees no order."),
        t("Napiš si nejčastější operaci a vyber kontejner, který ji má levnou.",
          "Write down the most frequent operation and pick the container where it is cheap."),
        t("fronta.erase(fronta.begin()); u vectoru. Po každém odebrání se všechny zbylé prvky posunou o místo dopředu, u dlouhé fronty je to pomalé. deque má pop_front().",
          "fronta.erase(fronta.begin()); on a vector. After each removal all remaining elements shift one place forward, which is slow for a long queue. deque has pop_front().")),
    "move": P(
        t("Kopie vectoru s milionem prvků znamená vyhradit novou paměť a všechno přepsat. Když původní proměnnou už nepotřebuješ, je to zbytečné. "
          "Přesun jen předá ukazatel na data novému majiteli. std::move(a) sám nic nestěhuje, pouze řekne „z a si smíš brát“. Práci pak udělá přesouvací konstruktor. "
          "Dočasné hodnoty, třeba výsledek funkce, se přesouvají samy.",
          "Copying a vector with a million elements means reserving new memory and writing everything again. If you no longer need the original variable, that is wasted work. "
          "A move just hands the pointer to the data to a new owner. std::move(a) moves nothing by itself, it only says “you may take from a”. The move constructor then does the work. "
          "Temporary values, such as a function's result, are moved automatically."),
        """#include <iostream>
#include <utility>
#include <vector>

int main() {
    std::vector<int> kovarna = {4, 8, 15};
    std::vector<int> kopie = kovarna;
    std::vector<int> hrad = std::move(kovarna);
    std::cout << kopie.size() << " " << hrad.size() << "\\n";
    kovarna = {1};   // nova hodnota, zase ji smis pouzivat
    std::cout << kovarna.size() << "\\n";
}
""", "3 3\n1",
        t("Kopie nechala kovarna na pokoji. Přesun jí data vzal, proto dostala nová, než jsme z ní zase četli.",
          "The copy left kovarna alone. The move took its data, so it got new data before we read it again."),
        t("Co udělá samotný řádek  std::move(mec);  bez přiřazení?", "What does the line  std::move(mec);  do on its own, without an assignment?"),
        [t("Vyprázdní mec", "It empties mec"), t("Nic", "Nothing"), t("Smaže mec", "It deletes mec")], 1,
        t("Je to jen svolení. Data odveze až konstruktor nebo přiřazení, které ho využije.",
          "It is only a permission. The data leaves when a constructor or assignment uses it."),
        t("std::move použij u proměnné, kterou už nebudeš číst.", "Use std::move on a variable you will not read any more."),
        t("archiv.push_back(std::move(zprava)); std::cout << zprava;\nPo přesunu je zprava platný string, ale s neurčeným obsahem, většinou prázdný. Nejdřív vypiš, potom přesuň.",
          "archiv.push_back(std::move(zprava)); std::cout << zprava;\nAfter the move zprava is a valid string with unspecified contents, usually empty. Print first, then move.")),
    "sanitizers": P(
        t("Chyba v paměti často mlčí: program sáhne za konec pole a vypíše skoro správné číslo. Sanitizer do programu přidá kontroly. "
          "Přelož ho s -g -fsanitize=address,undefined a spusť jako obvykle. Při prvním špatném přístupu se zastaví a napíše druh chyby, soubor a řádek. "
          "Na Linuxu navíc na konci vypíše paměť, kterou nikdo neuvolnil. MSVC má /fsanitize=address, g++ z MinGW sanitizery nemá.",
          "Memory bugs often stay silent: the program reads past the end of an array and prints an almost right number. A sanitizer adds checks to the program. "
          "Compile with -g -fsanitize=address,undefined and run as usual. At the first bad access it stops and prints the kind of error, the file and the line. "
          "On Linux it also lists memory nobody freed at the end. MSVC has /fsanitize=address, the MinGW g++ has no sanitizers."),
        """#include <iostream>

int main() {
    int* ingoty = new int[3]{4, 7, 9};
    int vaha = 0;
    for (int i = 0; i < 3; i++) vaha += ingoty[i];
    delete[] ingoty;
    std::cout << vaha << "\\n";
}
""", "20",
        t("Tenhle program je čistý. S i <= 3 by nejspíš také něco vypsal, ale sanitizer by ohlásil heap-buffer-overflow na řádku 6.",
          "This program is clean. With i <= 3 it would probably print something too, but the sanitizer would report heap-buffer-overflow on line 6."),
        t("Hláška zní heap-use-after-free. Co program udělal?", "The message says heap-use-after-free. What did the program do?"),
        [t("Četl paměť po delete", "It read memory after delete"), t("Zapomněl na delete", "It forgot delete"), t("Dělil nulou", "It divided by zero")], 0,
        t("Use after free znamená použití po uvolnění. Zapomenuté delete se hlásí jako leak.",
          "Use after free means exactly that. A forgotten delete is reported as a leak."),
        t("Čti první řádek hlášky s druhem chyby a pak první řádek výpisu, který patří tvému souboru.",
          "Read the first line of the report with the kind of error, then the first listed line that belongs to your file."),
        t("int* p = new int(5); return 0;\nProgram doběhne, vypíše správný výsledek a paměť přesto unikla. Že nespadl, neznamená, že je v pořádku.",
          "int* p = new int(5); return 0;\nThe program finishes with the right result, yet the memory leaked. Not crashing does not mean it is correct.")),
    "error_handling": P(
        t("Vstup od lidí je občas nesmysl a program s tím musí počítat. Zeptej se, kdo má chybu řešit. Chybějící výsledek je běžná věc? Vrať std::optional a volající si vybere náhradu. "
          "Nedá se pokračovat a řešení zná až někdo výš? Vyhoď výjimku. Cizí výjimku můžeš chytit na hranici a změnit ji na prázdný optional, jako tady. "
          "Slovo noexcept u funkce slibuje, že z ní výjimka nikdy neodejde.",
          "Input from people is sometimes nonsense and your program must expect it. Ask who should handle the problem. Is a missing result an ordinary thing? Return std::optional and let the caller pick a fallback. "
          "Is it impossible to go on, and only someone higher up knows what to do? Throw an exception. You can catch a foreign exception at the border and turn it into an empty optional, as here. "
          "The word noexcept on a function promises that no exception ever leaves it."),
        """#include <iostream>
#include <optional>
#include <stdexcept>
#include <string>

std::optional<int> precti(const std::string& text) {
    try {
        return std::stoi(text);
    } catch (const std::exception&) {
        return std::nullopt;
    }
}

int main() {
    std::cout << precti("42").value_or(0) << "\\n";
    std::cout << precti("sova").value_or(0) << "\\n";
}
""", "42\n0",
        t("std::stoi vyhodí na slově sova výjimku. Z funkce precti ven už ale jde jen prázdný optional.",
          "std::stoi throws on the word sova (owl). Outside precti, however, there is only an empty optional."),
        t("Funkce hledá hráče podle jména a často ho nenajde. Co má vrátit?", "A function looks up a player by name and often finds none. What should it return?"),
        [t("Vyhodit výjimku", "Throw an exception"), "std::optional", t("Číslo -1", "The number -1")], 1,
        t("Nenalezení je tu běžný výsledek a optional volajícího upozorní, že má prázdno ošetřit.",
          "Not finding anyone is a normal result here, and optional reminds the caller to handle emptiness."),
        t("Běžné „nic tu není“ vrať jako optional, skutečný problém vyhoď jako výjimku.",
          "Return an ordinary “nothing here” as an optional, throw a real problem as an exception."),
        t("catch (...) { }\nPrázdný catch chybu spolkne a program jede dál se špatnými daty. V catch chybu ohlas, vrať náhradu nebo ji pošli dál přes throw;",
          "catch (...) { }\nAn empty catch swallows the error and the program goes on with bad data. In a catch, report the error, return a fallback or pass it on with throw;")),
    "debugger": P(
        t("Výsledek je špatně a z kódu nevidíš proč. Debugger program zastaví uprostřed běhu a ukáže, co je v proměnných. Přelož s -g -O0 a otevři gdb ./hra. "
          "break 6 dá zarážku na řádek 6, run spustí, print kod ukáže hodnotu, next udělá jeden řádek a continue běží k další zarážce. "
          "bt vypíše, kdo funkci zavolal. Ve VS Code a Visual Studiu je totéž pod klávesami F9, F5 a F10.",
          "The result is wrong and the code does not show why. A debugger stops the program mid-run and shows what the variables hold. Compile with -g -O0 and open gdb ./hra. "
          "break 6 sets a breakpoint on line 6, run starts, print kod shows a value, next does one line and continue runs to the next breakpoint. "
          "bt lists who called the function. VS Code and Visual Studio offer the same under F9, F5 and F10."),
        """#include <iostream>

int zamek() {
    int kod = 7;
    for (int i = 1; i <= 3; i++) {
        kod = kod * 2 + i;   // sem dej zarazku
    }
    return kod;
}

int main() {
    std::cout << zamek() << "\\n";
}
""", "67",
        t("Na zarážce uvidíš kod postupně 7, 15 a 32. Po posledním kole je v něm 67.",
          "At the breakpoint you see kod as 7, 15 and then 32. After the last round it holds 67."),
        t("Program stojí na zarážce na řádku 6. Už se tento řádek provedl?", "The program is stopped at a breakpoint on line 6. Has that line run yet?"),
        [t("ano", "yes"), t("ne", "no")], 1,
        t("Zastaví se těsně před ním. Novou hodnotu uvidíš až po next.", "It stops just before it. You see the new value after next."),
        t("Dej zarážku před podezřelé místo a hledej první řádek, po kterém je hodnota špatně.",
          "Put a breakpoint before the suspicious spot and look for the first line after which a value is wrong."),
        t("g++ -O2 main.cpp -o hra\nBez -g debugger nezná řádky ani jména proměnných a po -O2 kód skáče, protože ho kompilátor přeskládal. Na ladění patří -g -O0.",
          "g++ -O2 main.cpp -o hra\nWithout -g the debugger knows neither lines nor variable names, and after -O2 the code jumps around because the compiler rearranged it. Debugging needs -g -O0.")),
    "cmake": P(
        t("Příkaz g++ s deseti soubory a přepínači nikdo psát nechce a na jiném počítači vypadá jinak. Do CMakeLists.txt napíšeš, z čeho se program skládá, a CMake připraví stavbu pro tvůj systém. "
          "add_library dá dohromady společný kód, add_executable program a target_link_libraries je propojí. "
          "Stavíš dvěma příkazy: cmake -S . -B build připraví složku build, cmake --build build program přeloží.",
          "Nobody wants to type a g++ command with ten files and flags, and on another computer it looks different. In CMakeLists.txt you write what the program is made of, and CMake prepares a build for your system. "
          "add_library collects shared code, add_executable makes a program and target_link_libraries connects them. "
          "You build with two commands: cmake -S . -B build prepares the folder build, cmake --build build compiles the program."),
        files(CMakeLists="""cmake_minimum_required(VERSION 3.20)
project(Hodiny CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(jadro cas.cpp)
add_executable(hodiny main.cpp)
target_link_libraries(hodiny PRIVATE jadro)
""", main_cpp="""#include <iostream>
#include "cas.h"

int main() {
    std::cout << minuty(2, 30) << "\\n";
}
""", cas_h="""#pragma once
int minuty(int hodiny, int zbytek);
""", cas_cpp="""#include "cas.h"
int minuty(int hodiny, int zbytek) { return hodiny * 60 + zbytek; }
"""), "150",
        t("Knihovnu jadro může použít i druhý program, třeba testy. Hlavičky se do receptu psát nemusí.",
          "A second program, such as the tests, can use the library jadro too. Headers need not be listed."),
        t("Přidal jsi soubor budik.cpp a linker hlásí undefined reference. Co chybí?", "You added budik.cpp and the linker reports undefined reference. What is missing?"),
        [t("budik.cpp v CMakeLists.txt", "budik.cpp in CMakeLists.txt"), t("#include \"budik.cpp\"", "#include \"budik.cpp\""), t("nová složka build", "a new build folder")], 0,
        t("CMake překládá jen soubory, které jsou v receptu vyjmenované.", "CMake only compiles the files listed in the recipe."),
        t("Každý .cpp patří do add_library nebo add_executable a knihovnu k programu připoj.",
          "Every .cpp belongs in an add_library or add_executable, and the library must be linked to the program."),
        t("cmake -S . -B build a hned hledat hotový program. Tento příkaz jen připraví stavbu a nic nepřeloží. Program vznikne až po cmake --build build.",
          "cmake -S . -B build and then looking for the finished program. This command only prepares the build and compiles nothing. The program appears after cmake --build build.")),
    "unit_tests": P(
        t("Opravíš jednu věc a jiná se potichu rozbije. Unit test je malý program, který zavolá tvou funkci a porovná výsledek s tím, co čekáš. Spustíš ho po každé změně. "
          "V knihovně doctest napíšeš TEST_CASE(\"jméno\") a do něj řádky CHECK(cena(3) == 30). Neúspěšný CHECK vypíše obě hodnoty a test pokračuje dál. "
          "Zkoušej hlavně hranice: nulu, prázdno a místo, kde se pravidlo mění.",
          "You fix one thing and another silently breaks. A unit test is a small program that calls your function and compares the result with what you expect. You run it after every change. "
          "In the doctest library you write TEST_CASE(\"name\") with lines such as CHECK(cena(3) == 30). A failed CHECK prints both values and the test goes on. "
          "Test the boundaries above all: zero, empty input and the point where the rule changes."),
        """#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include "doctest.h"

int cena(int kusy) {   // od 10 kusu sleva 5
    int celkem = kusy * 3;
    if (kusy >= 10) celkem -= 5;
    return celkem;
}

TEST_CASE("sleva zacina na deseti") {
    CHECK(cena(0) == 0);
    CHECK(cena(9) == 27);
    CHECK(cena(10) == 25);
}
""", "[doctest] Status: SUCCESS!",
        t("Poslední řádek výpisu. Funkci main dodal doctest díky prvnímu řádku, sám ji nepíšeš.",
          "The last line of the output. doctest supplied main thanks to the first line, you do not write it."),
        t("Někdo omylem napíše kusy > 10. Který CHECK to odhalí?", "Someone writes kusy > 10 by mistake. Which CHECK reveals it?"),
        ["CHECK(cena(9) == 27)", "CHECK(cena(10) == 25)"], 1,
        t("Obě verze se liší jen přesně na hranici, tedy pro 10 kusů.", "The two versions differ only exactly at the boundary, for 10 pieces."),
        t("Očekávaný výsledek spočítej ručně ze zadání a přidej test pro každou hranici.",
          "Work out the expected result by hand from the task and add a test for every boundary."),
        t("CHECK(0.1 + 0.2 == 0.3);\nDesetinná čísla se v počítači ukládají přibližně, takže test selže. Porovnávej s doctest::Approx(0.3).",
          "CHECK(0.1 + 0.2 == 0.3);\nDecimals are stored approximately, so the test fails. Compare with doctest::Approx(0.3)."),
        bundled=("doctest.h",)),
    "warnings": P(
        t("Kompilátor vidí i kód, který je dovolený, ale nejspíš špatně: přiřazení v podmínce, nepoužitou proměnnou, srovnání čísla se znaménkem a bez něj. Řekne ti to jen tehdy, když si o to řekneš. "
          "U g++ a clang++ zapni -Wall -Wextra, u MSVC /W4. S -Werror (u MSVC /WX) se z varování stane chyba a nikdo ho nepřehlédne. "
          "Varování oprav v kódu, nevypínej ho.",
          "The compiler also sees code that is allowed but probably wrong: an assignment in a condition, an unused variable, comparing a signed number with an unsigned one. It tells you only if you ask. "
          "With g++ and clang++ turn on -Wall -Wextra, with MSVC /W4. With -Werror (MSVC /WX) a warning becomes an error and nobody overlooks it. "
          "Fix a warning in the code instead of switching it off."),
        """#include <cstddef>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> kola = {3, 5, 8};
    int zubu = 0;
    for (std::size_t i = 0; i < kola.size(); i++) {
        zubu += kola[i];
    }
    std::cout << zubu << "\\n";
}
""", "16",
        t("size() vrací číslo bez znaménka. S int i by -Wextra varovalo, se std::size_t je ticho.",
          "size() returns an unsigned number. With int i, -Wextra would warn, with std::size_t it is quiet."),
        t("Program se přeložil s jedním varováním. Spustí se?", "The program compiled with one warning. Will it run?"),
        [t("ano, ale může být špatně", "yes, but it may be wrong"), t("ne, varování překlad zastaví", "no, a warning stops the build")], 0,
        t("Bez -Werror varování jen upozorní. Přečti ho dřív, než začneš hledat chybu jinde.",
          "Without -Werror a warning only informs. Read it before you hunt for the bug elsewhere."),
        t("Překládej vždy s -Wall -Wextra a varování čti od prvního.", "Always compile with -Wall -Wextra and read warnings from the first one."),
        t("if (mana = 0)\nJedno rovnítko do mana uloží nulu a podmínka nikdy neplatí. Přeloží se to, ale -Wall upozorní na přiřazení v podmínce. Mělo být mana == 0.",
          "if (mana = 0)\nA single equals sign stores zero in mana and the condition never holds. It compiles, but -Wall points out the assignment in a condition. It should be mana == 0.")),
    "constexpr": P(
        t("Některé hodnoty jde spočítat ještě před spuštěním, třeba velikost tabulky. constexpr u proměnné znamená, že její hodnotu zná už kompilátor. "
          "U funkce znamená, že ji kompilátor smí spočítat, když dostane konstanty. Se vstupem od hráče poběží stejná funkce normálně za běhu. "
          "static_assert(podmínka) pak ověří výsledek při překladu a špatný program vůbec nevznikne.",
          "Some values can be computed before the program runs, such as the size of a table. constexpr on a variable means that the compiler already knows its value. "
          "On a function it means the compiler may compute it when given constants. With input from the player the same function runs normally at run time. "
          "static_assert(condition) then checks the result during compilation, and a wrong program is never built."),
        """#include <array>
#include <iostream>

constexpr int mocnina(int zaklad, int krat) {
    int v = 1;
    for (int i = 0; i < krat; i++) v *= zaklad;
    return v;
}

static_assert(mocnina(2, 5) == 32);

int main() {
    constexpr int VELIKOST = mocnina(2, 3);
    std::array<int, VELIKOST> runy{};
    std::cout << runy.size() << "\\n";
}
""", "8",
        t("Velikost std::array musí být známá při překladu. Obyčejná proměnná by tu neprošla.",
          "The size of a std::array must be known at compile time. An ordinary variable would not work here."),
        t("Kdy selže  static_assert(mocnina(2, 5) == 30); ?", "When does  static_assert(mocnina(2, 5) == 30);  fail?"),
        [t("při překladu", "during compilation"), t("po spuštění", "after the program starts"), t("nikdy", "never")], 0,
        t("Kompilátor si mocninu spočítá sám, vyjde mu 32 a překlad zastaví.", "The compiler computes the power itself, gets 32 and stops the build."),
        t("Co znáš už při psaní kódu, označ constexpr a ověř přes static_assert.",
          "Mark what you know while writing the code as constexpr and check it with static_assert."),
        t("int n; std::cin >> n; constexpr int v = mocnina(2, n);\nHodnotu n zná až běžící program, takže konstanta vzniknout nemůže a kód se nepřeloží. Tady stačí const int v.",
          "int n; std::cin >> n; constexpr int v = mocnina(2, n);\nOnly the running program knows n, so the constant cannot be made and the code does not compile. const int v is enough here.")),
    "structured_bindings": P(
        t("Při procházení mapy dostaneš dvojici a zápis p.first a p.second nic neřekne o tom, co v ní je. auto [jmeno, body] = dvojice; ji rozbalí do dvou pojmenovaných proměnných. "
          "Funguje to na std::pair, std::tuple, pole i struct s veřejnými členy a jména jdou v pořadí členů. "
          "V cyklu piš const auto& [jmeno, body], ať se nic nekopíruje. Když chceš hodnoty měnit, vynech const.",
          "Walking a map gives you a pair, and p.first and p.second say nothing about what is inside. auto [jmeno, body] = pair; unpacks it into two named variables. "
          "It works for std::pair, std::tuple, arrays and structs with public members, and the names follow the order of the members. "
          "In a loop write const auto& [jmeno, body] so that nothing is copied. Leave const out if you want to change the values."),
        """#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> body = {{"Ola", 7}, {"Ema", 9}};
    for (auto& [jmeno, pocet] : body) pocet += 1;
    for (const auto& [jmeno, pocet] : body) {
        std::cout << jmeno << " " << pocet << "\\n";
    }
}
""", "Ema 10\nOla 8",
        t("První cyklus hodnoty v mapě změnil, protože má &. Druhý je jen čte, seřazené podle jména.",
          "The first loop changed the values in the map because it has &. The second only reads them, sorted by name."),
        t("struct Bod { int x; int y; };  auto [a, b] = Bod{4, 9};  Kolik je b?", "struct Bod { int x; int y; };  auto [a, b] = Bod{4, 9};  What is b?"),
        ["4", "9"], 1,
        t("Rozhoduje pořadí členů, ne jméno: a je x, b je y.", "The order of the members decides, not the name: a is x, b is y."),
        t("Dvojici rozbal do jmen: for (const auto& [klic, hodnota] : mapa).", "Unpack the pair into names: for (const auto& [key, value] : map)."),
        t("for (auto [jmeno, pocet] : body) pocet += 1;\nBez & měníš kopii dvojice a mapa zůstane stejná. Napiš auto& [jmeno, pocet].",
          "for (auto [jmeno, pocet] : body) pocet += 1;\nWithout & you change a copy of the pair and the map stays the same. Write auto& [jmeno, pocet].")),
    "string_view_span": P(
        t("Funkce, která text jen čte, si ho nemusí brát ani kopírovat. std::string_view je pohled: pamatuje si, kde text začíná a jak je dlouhý. Přijme string, text v uvozovkách i jejich kousek. "
          "std::span<const int> je totéž pro čísla vedle sebe, ať leží v poli, ve vectoru nebo v std::array. "
          "Pohled nic nevlastní. Text nebo pole pod ním proto musí žít aspoň tak dlouho jako on.",
          "A function that only reads text need not take or copy it. std::string_view is a view: it remembers where the text starts and how long it is. It accepts a string, quoted text and pieces of either. "
          "std::span<const int> is the same for numbers stored side by side, be it in an array, a vector or a std::array. "
          "A view owns nothing. The text or array below it must therefore live at least as long as the view."),
        """#include <iostream>
#include <span>
#include <string_view>
#include <vector>

bool jeKouzlo(std::string_view radek) { return radek.starts_with("kouzlo"); }

int soucet(std::span<const int> cisla) {
    int s = 0;
    for (int c : cisla) s += c;
    return s;
}

int main() {
    std::vector<int> v = {2, 3, 4};
    int pole[] = {10, 20};
    std::cout << jeKouzlo("kouzlo: led") << " " << soucet(v) << " " << soucet(pole) << "\\n";
}
""", "1 9 30",
        t("Jedna funkce soucet stačí pro vector i pole a žádná data se nekopírují. true se vypíše jako 1.",
          "One function soucet serves both the vector and the array, and no data is copied. true prints as 1."),
        t("Kolik znaků zkopíruje předání textu o 5000 znacích jako string_view?", "How many characters are copied when a 5000-character text is passed as a string_view?"),
        ["5000", "0", "1"], 1,
        t("Předá se jen adresa a délka.", "Only an address and a length are passed."),
        t("Na čtení ber parametr jako std::string_view nebo std::span<const T>. Do členů třídy si raději ulož vlastní kopii.",
          "For reading, take a std::string_view or std::span<const T> parameter. For class members, better store your own copy."),
        t("std::string_view v = std::string(\"led\") + \"ovec\";\nVpravo vznikne dočasný string a na konci řádku zanikne. Pohled v pak míří na uvolněnou paměť. Ulož výsledek do std::string.",
          "std::string_view v = std::string(\"led\") + \"ovec\";\nThe right side makes a temporary string that is gone at the end of the line. The view v then points to freed memory. Store the result in a std::string.")),
    "ranges": P(
        t("Algoritmy s begin() a end() se píšou dlouze a neumí se řetězit. Knihovna <ranges> z C++20 bere celý kontejner: std::ranges::sort(v). "
          "Pohledy spojíš svislou čarou jako kroky u pásu: v | std::views::filter(…) | std::views::transform(…). Nic se přitom nekopíruje a každý prvek se spočítá, až když ho cyklus chce. "
          "Řadit můžeš i podle členu: std::ranges::sort(kniha, {}, &Kouzlo::sila).",
          "Algorithms with begin() and end() are long to write and cannot be chained. The C++20 library <ranges> takes the whole container: std::ranges::sort(v). "
          "Views are joined with a vertical bar like steps on a belt: v | std::views::filter(…) | std::views::transform(…). Nothing is copied and each element is computed only when the loop asks for it. "
          "You can also sort by a member: std::ranges::sort(kniha, {}, &Kouzlo::sila)."),
        """#include <algorithm>
#include <iostream>
#include <ranges>
#include <vector>

int main() {
    std::vector<int> sily = {9, 2, 7, 4};
    std::ranges::sort(sily);
    auto silne = [](int s) { return s > 3; };
    auto zesil = [](int s) { return s + 100; };
    for (int s : sily | std::views::filter(silne) | std::views::transform(zesil)) {
        std::cout << s << " ";
    }
    std::cout << "\\n";
}
""", "104 107 109",
        t("Seřadit, vybrat silnější než 3, přidat 100. Vector sily drží pořád původní čísla, jen seřazená.",
          "Sort, keep those above 3, add 100. The vector sily still holds the original numbers, just sorted."),
        t("Kdy se zavolá lambda zesil?", "When is the lambda zesil called?"),
        [t("hned při složení pohledu", "as soon as the view is built"), t("když cyklus čte prvek", "when the loop reads an element"), t("při překladu", "during compilation")], 1,
        t("Pohledy jsou líné. Dokud výsledek nikdo nečte, nic se nepočítá.", "Views are lazy. Until someone reads the result, nothing is computed."),
        t("Rozlož úlohu na kroky vyber, uprav, vezmi a spoj je přes |.", "Split the task into steps such as filter, transform, take and join them with |."),
        t("std::ranges::sort(v | std::views::filter(silne));\nVyfiltrovaný pohled neumí skákat na libovolné místo, takže se řadit nedá a kód se nepřeloží. Seřaď vector dřív, než ho filtruješ.",
          "std::ranges::sort(v | std::views::filter(silne));\nA filtered view cannot jump to any position, so it cannot be sorted and the code does not compile. Sort the vector before you filter it.")),
    "masterwork": P(
        t("Velký program nevznikne najednou. Začni příklady vstupu a výstupu, z nich poznáš, jaké věci v programu jsou a co umějí. "
          "Pak rozhodni tři otázky: co mají společného (předek s virtuálními metodami), kdo je vlastní (vector s unique_ptr) a co se může pokazit (optional nebo výjimka). "
          "Napiš nejmenší kousek, který jde spustit, přelož ho, přidej test a teprve pak další. Nakonec rozděl kód do souborů.",
          "A large program is not built in one go. Start with examples of input and output, they show which things the program holds and what those things do. "
          "Then answer three questions: what do they share (a base with virtual methods), who owns them (a vector of unique_ptr) and what can go wrong (optional or an exception). "
          "Write the smallest piece that runs, compile it, add a test and only then go on. Finally split the code into files."),
        """#include <iostream>
#include <memory>
#include <vector>

class Budova {
public:
    virtual ~Budova() = default;
    virtual int vynos() const = 0;
};

class Mlyn : public Budova {
public:
    explicit Mlyn(int kameny) : kameny_(kameny) {}
    int vynos() const override { return kameny_ * 4; }
private:
    int kameny_;
};

class Trh : public Budova {
public:
    int vynos() const override { return 15; }
};

int main() {
    std::vector<std::unique_ptr<Budova>> mesto;
    mesto.push_back(std::make_unique<Mlyn>(3));
    mesto.push_back(std::make_unique<Trh>());
    int celkem = 0;
    for (const auto& b : mesto) celkem += b->vynos();
    std::cout << celkem << "\\n";
}
""", "27",
        t("Mlýn dá 12, trh 15. Novou budovu přidáš jako další třídu a cyklus v main se nezmění.",
          "The mill gives 12, the market 15. A new building is just another class, the loop in main stays the same."),
        t("Čím začneš velký program?", "How do you start a large program?"),
        [t("Napíšu všechny třídy a pak přeložím", "I write all the classes, then compile"), t("Nejmenší částí, která jde spustit", "With the smallest part that runs"),
         t("Rozdělením do dvaceti souborů", "By splitting it into twenty files")], 1,
        t("Od běžícího kousku víš po každém kroku, která změna něco rozbila.", "With a running piece you know after every step which change broke something."),
        t("Rozhodni, co mají věci společného, kdo je vlastní a co se může pokazit. Pak stav po malých kouscích.",
          "Decide what the things share, who owns them and what can go wrong. Then build in small pieces."),
        t("std::vector<Budova> mesto;\nBudova je abstraktní, její objekt vzniknout nemůže a vector by navíc potomky ořezal na předka. Drž je přes std::unique_ptr<Budova>.",
          "std::vector<Budova> mesto;\nBudova is abstract, so no object of it can exist, and the vector would slice derived objects down to the base. Hold them with std::unique_ptr<Budova>.")),
}
