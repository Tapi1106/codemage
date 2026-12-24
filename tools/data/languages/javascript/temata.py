"""JavaScript: kapitoly Kodexu, ukázky, výzvy na nástěnku a jména oblastí."""
from kit import code


def fill(js):
    def tema(key, region, name, text, mistake, example, start, options, correct, why, task, body, helpers="", tests=None):
        """example je program s {v}, který na konci vypíše jednu hodnotu. body je tělo funkce cviceni(n)."""
        def funkce(inner):
            head = code(helpers) + "\n" if helpers else ""
            return head + "function cviceni(n) {\n" + "".join("    %s\n" % line for line in code(inner).splitlines()) + "}\n"

        js.topic(key, region, name, text, mistake, code(example), start, options, why, task,
                 funkce("return -99;"), funkce(body), correct=correct, tests=tests)

    # ---- oblast 1
    tema("variables", 1, ("Proměnné: let a const", "Variables: let and const"),
        ("Použij let, pokud chceš později přiřadit jinou hodnotu. Pomocí const přiřadíš hodnotu jen při založení proměnné. Typ nepíšeš.",
         "Use let if you will assign another value later. With const, you assign a value only when declaring the variable. You do not write a type."),
        ("Do const podruhé nepřiřadíš. Spadne to s TypeError.", "You cannot assign a const a second time. It fails with a TypeError."),
        """
            let vaha = {v};
            vaha += 3;
            console.log(vaha);
        """, 5, ["5", "8", "3"], 1,
        ("Nejdřív se uloží 5, potom se přičtou 3.", "First 5 is stored, then 3 is added."),
        ("Vrať n zvětšené o dva.", "Return n increased by two."), "return n + 2;")

    tema("integer_division", 1, ("Dělení s desetinami", "Division with fractions"),
        ("Znak / vždy dělí přesně, klidně s desetinami. Když chceš celé číslo dolů, obal výsledek do Math.floor.",
         "The / sign always divides exactly, fractions included. When you want a whole number rounded down, wrap the result in Math.floor."),
        ("7 / 2 je 3.5, ne 3. JavaScript desetiny sám neodřízne.", "7 / 2 is 3.5, not 3. JavaScript does not cut the fraction off by itself."),
        """
            console.log(Math.floor({v} / 4));
        """, 11, ["2.75", "3", "2"], 2,
        ("11 děleno 4 je 2.75 a Math.floor zaokrouhlí dolů na 2.", "11 divided by 4 is 2.75 and Math.floor rounds it down to 2."),
        ("Vrať, kolik celých pětic se vejde do n.", "Return how many whole groups of five fit into n."), "return Math.floor(n / 5);")

    tema("modulo", 1, ("Zbytek po dělení", "The remainder"),
        ("a % b dá to, co zbude po rozdělení a na díly po b. Hodí se na sudost i na to, co se nevešlo do beden.",
         "a % b gives what is left after splitting a into parts of b. It is handy for parity and for what did not fit into the crates."),
        ("% není procento. 10 % 3 je jednička.", "% is not a percentage. 10 % 3 is one."),
        """
            console.log({v} % 5);
        """, 13, ["3", "2", "5"], 0,
        ("Dvě pětice vezmou deset a tři zbydou.", "Two fives take ten and three remain."),
        ("Vrať, kolik oblázků zbude, když n rozdělíš po třech.", "Return how many pebbles are left when n is split into threes."), "return n % 3;")

    # ---- oblast 2
    tema("conditions", 2, ("Podmínky a ===", "Conditions and ==="),
        ("if spustí blok jen při pravdivé podmínce. Rovnost porovnávej přes ===, které nic sám nepřevádí.",
         "if runs a block only when the condition is true. Compare equality with ===, which converts nothing by itself."),
        ("Jediné = přiřazuje. V podmínce patří ===.", "A single = assigns. A condition needs ===."),
        """
            let odmena = 4;
            if ({v} > 6) {
                odmena = 9;
            }
            console.log(odmena);
        """, 6, ["9", "6", "4"], 2,
        ("Šest není ostře větší než šest, podmínka neplatí.", "Six is not strictly greater than six, so the condition fails."),
        ("Vrať 1, když je n aspoň 5, jinak 0.", "Return 1 if n is at least 5, otherwise 0."),
        """
            if (n >= 5) {
                return 1;
            }
            return 0;
        """)

    tema("short_circuit", 2, ("Zkrácené vyhodnocení", "Short-circuit evaluation"),
        ("U && se pravá strana spočítá, jen když levá platí. U || jen když levá neplatí. Prázdný text a nula platí jako nepravda.",
         "With && the right side runs only when the left one is true, with || only when the left one is false. An empty text and zero count as false."),
        ("|| nahradí i nulu náhradní hodnotou, protože nula je pravdivostně nepravda.", "|| replaces a zero with the fallback too, because zero counts as false."),
        """
            const zadano = {v};
            console.log(zadano || 7);
        """, 0, ["0", "7", "true"], 1,
        ("Nula je nepravda, a tak || vrátí pravou stranu.", "Zero is false, so || returns the right side."),
        ("Vrať true, když je n od 4 do 8 včetně, jinak false.", "Return true if n is from 4 to 8 inclusive, otherwise false."), "return n >= 4 && n <= 8;")

    # ---- oblast 3
    tema("loops", 3, ("Cyklus for", "The for loop"),
        ("for má start, podmínku a krok. Tělo běží, dokud podmínka platí, a krok přijde po každém průchodu.",
         "for has a start, a condition and a step. The body runs while the condition holds and the step comes after each pass."),
        ("S i = 0 a i < n proběhne n průchodů, ale i nikdy není n.", "With i = 0 and i < n you get n passes, but i is never n."),
        """
            let soucet = 0;
            for (let i = 0; i < {v}; i++) {
                soucet += i;
            }
            console.log(soucet);
        """, 4, ["10", "4", "6"], 2,
        ("Přičtou se 0, 1, 2 a 3.", "The loop adds 0, 1, 2 and 3."),
        ("Sečti čísla od 1 do n včetně.", "Sum the numbers from 1 to n inclusive."),
        """
            let soucet = 0;
            for (let i = 1; i <= n; i++) {
                soucet += i;
            }
            return soucet;
        """)

    # ---- oblast 4
    tema("functions", 4, ("Funkce a výchozí parametry", "Functions and default parameters"),
        ("Funkce dostane hodnoty a přes return vrátí výsledek. Parametr může mít náhradní hodnotu: function f(a, b = 10).",
         "A function takes values and returns a result with return. A parameter may have a fallback: function f(a, b = 10)."),
        ("Bez return funkce vrátí undefined.", "Without return a function gives back undefined."),
        """
            function zaplat(cena, spropitne = 2) {
                return cena + spropitne;
            }
            console.log(zaplat({v}));
        """, 10, ["12", "10", "2"], 0,
        ("Druhý argument chybí, použije se 2.", "The second argument is missing, so 2 is used."),
        ("Vrať trojnásobek n. Spočítej ho pomocnou funkcí.", "Return three times n using a helper function."),
        "return trikrat(n);", helpers="""
            function trikrat(x) {
                return x * 3;
            }
        """)

    tema("recursion", 4, ("Rekurze", "Recursion"),
        ("Rekurzivní funkce volá sama sebe na menší úlohu. Musí mít konec, který už nevolá dál.",
         "A recursive function calls itself on a smaller problem. It needs a case that stops calling."),
        ("Bez konce skončí běh chybou o příliš hlubokém volání.", "Without the stopping case the run ends with a too deep call error."),
        """
            function svisle(n) {
                if (n === 0) {
                    return 0;
                }
                return n + svisle(n - 1);
            }
            console.log(svisle({v}));
        """, 4, ["4", "10", "7"], 1,
        ("4 + 3 + 2 + 1 + 0 je deset.", "4 + 3 + 2 + 1 + 0 makes ten."),
        ("Rekurzí spočítej součin čísel od 1 do n.", "Use recursion to compute the product of the numbers from 1 to n."),
        "return soucin(n);", helpers="""
            function soucin(x) {
                if (x <= 1) {
                    return 1;
                }
                return x * soucin(x - 1);
            }
        """)

    tema("js_closures", 4, ("Uzávěry", "Closures"),
        ("Vnitřní funkce si pamatuje proměnné z místa, kde vznikla, i po návratu vnější funkce.",
         "An inner function remembers the variables from where it was made, even after the outer function returned."),
        ("Každé volání vnější funkce založí nové proměnné, nesdílí je.", "Each call of the outer function makes fresh variables, they are not shared."),
        """
            function pridavac(o) {
                return (x) => x + o;
            }
            const plus = pridavac({v});
            console.log(plus(10));
        """, 3, ["3", "10", "13"], 2,
        ("plus si pamatuje o = 3 a přičte ho k deseti.", "plus remembers o = 3 and adds it to ten."),
        ("Vytvoř uzávěr, který přičítá n, a použij ho na číslo 100.", "Make a closure that adds n and apply it to 100."),
        "return pridavac(n)(100);", helpers="""
            function pridavac(o) {
                return (x) => x + o;
            }
        """)

    # ---- oblast 5
    tema("arrays", 5, ("Pole a metody", "Arrays and their methods"),
        ("Pole drží řadu hodnot, první má index 0. Délku dá length, na konec přidá push a část vyřízne slice.",
         "An array holds a row of values, the first has index 0. length gives its size, push adds at the end and slice cuts out a part."),
        ("Poslední prvek je na indexu length - 1. O jeden dál je undefined.", "The last item sits at index length - 1. One further is undefined."),
        """
            const bedny = [4, 8, {v}];
            bedny.push(1);
            console.log(bedny.length);
        """, 6, ["3", "4", "6"], 1,
        ("Po push má pole čtyři prvky.", "After push the array has four items."),
        ("Vrať součet čísel od 1 do n z pole, které si nejdřív sestavíš přes push.", "Build an array of 1 to n with push and return the sum of its items."),
        """
            const cisla = [];
            for (let i = 1; i <= n; i++) {
                cisla.push(i);
            }
            let soucet = 0;
            for (const x of cisla) {
                soucet += x;
            }
            return soucet;
        """)

    tema("string", 5, ("Texty", "Texts"),
        ("Text má délku length, znaky čteš přes charAt a kusy vyřízneš metodou slice. Text se nemění, vzniká nový.",
         "A text has a length, charAt reads characters and slice cuts out pieces. A text is never changed, a new one is made."),
        ("toUpperCase nemění původní text. Výsledek musíš uložit nebo vrátit.", "toUpperCase does not change the original. Store or return its result."),
        """
            const slovo = "runa";
            console.log(slovo.slice(0, {v}));
        """, 2, ["run", "ru", "na"], 1,
        ("slice(0, 2) vezme znaky na indexech 0 a 1.", "slice(0, 2) takes the characters at 0 and 1."),
        ("Vrať text n hvězdiček.", "Return a text of n stars."),
        """
            let hvezdy = "";
            for (let i = 0; i < n; i++) {
                hvezdy += "*";
            }
            return hvezdy;
        """)

    # ---- oblast 6
    tema("js_references", 6, ("Objekty jsou odkazy", "Objects are references"),
        ("Proměnná s objektem nebo polem drží odkaz. Přiřazením do druhé proměnné nevznikne kopie, obě míří na totéž.",
         "A variable holding an object or array keeps a reference. Assigning it to another variable makes no copy, both point at the same thing."),
        ("Kopii vytvoří až {...objekt} nebo [...pole].", "Only {...object} or [...array] creates a copy."),
        """
            const truhla = { zlato: {v} };
            const druha = truhla;
            druha.zlato += 1;
            console.log(truhla.zlato);
        """, 5, ["5", "1", "6"], 2,
        ("Obě jména míří na stejný objekt.", "Both names refer to the same object."),
        ("Vytvoř objekt s hodnotou n, zkopíruj ho, v kopii ji zdvojnásob a vrať původní plus novou.", "Make an object holding n, copy it, double it in the copy and return the old plus the new."),
        """
            const puvodni = { hodnota: n };
            const kopie = { ...puvodni };
            kopie.hodnota *= 2;
            return puvodni.hodnota + kopie.hodnota;
        """)

    tema("js_undefined", 6, ("undefined, null, ?. a ??", "undefined, null, ?. and ??"),
        ("undefined znamená, že hodnota chybí. null dáváš schválně. ?. čte bez pádu a ?? doplní náhradu jen za ně dva.",
         "undefined means a value is missing, null is set on purpose. ?. reads without crashing and ?? fills in a fallback for only those two."),
        ("?? nenahradí nulu ani prázdný text, || ano.", "?? does not replace zero or an empty text, || does."),
        """
            const host = { pokoj: {v} };
            console.log(host?.pokoj ?? 9);
        """, 0, ["9", "0", "undefined"], 1,
        ("Nula je platná hodnota a ?? ji nechá.", "Zero is a valid value and ?? keeps it."),
        ("Objekt nemá klíč sleva. Vrať n zvětšené o ni, přičemž chybějící sleva je 10.", "The object has no sleva key. Return n plus it, counting a missing one as 10."),
        """
            const nabidka = {};
            return n + (nabidka.sleva ?? 10);
        """)

    # ---- oblast 7
    tema("js_objects", 7, ("Objekty a třídy", "Objects and classes"),
        ("Třída popisuje, co objekty nesou a umí. constructor nastaví vlastnosti a metody je čtou přes this.",
         "A class describes what objects carry and can do. The constructor sets properties and methods read them through this."),
        ("Bez this. metoda hledá obyčejnou proměnnou a nenajde ji.", "Without this. a method looks for a plain variable and finds none."),
        """
            class Vak {
                constructor(kusu) {
                    this.kusu = kusu;
                }
                dvakrat() {
                    return this.kusu * 2;
                }
            }
            console.log(new Vak({v}).dvakrat());
        """, 6, ["12", "6", "8"], 0,
        ("this.kusu je 6, dvojnásobek 12.", "this.kusu is 6, twice that is 12."),
        ("Vytvoř objekt třídy Vak s n kusy a vrať, kolik jich bude po přidání pěti.", "Make a Vak with n pieces and return how many it holds after adding five."),
        """
            const vak = new Vak(n);
            vak.pridej(5);
            return vak.kusu;
        """, helpers="""
            class Vak {
                constructor(kusu) {
                    this.kusu = kusu;
                }
                pridej(kolik) {
                    this.kusu += kolik;
                }
            }
        """)

    tema("familiar", 7, ("Paměť pomocníka", "The familiar's memory"),
        ("Po world.summon() hra volá update(owl, world, state). Objekt state patří jedné sově a přežije mezi voláními.",
         "After world.summon() the game calls update(owl, world, state). The state object belongs to one owl and survives between calls."),
        ("Nezaložený klíč je undefined a undefined + 1 je NaN. Začni přes ?? 0.", "A missing key is undefined and undefined + 1 is NaN. Start with ?? 0."),
        """
            const state = {};
            for (let i = 0; i < {v}; i++) {
                state.volani = (state.volani ?? 0) + 1;
            }
            console.log(state.volani ?? 0);
        """, 3, ["2", "3", "NaN"], 1,
        ("Každý průchod přičte jedničku k uloženému počtu.", "Each pass adds one to the stored count."),
        ("Projdi n volání a vrať, kolikrát sova vystřelila, když střílí při každém čtvrtém.", "Go through n calls and return how often the owl fired when it shoots on every fourth."),
        """
            const state = { volani: 0, strel: 0 };
            for (let i = 0; i < n; i++) {
                state.volani++;
                if (state.volani % 4 === 0) {
                    state.strel++;
                }
            }
            return state.strel;
        """)

    # ---- oblast 8
    tema("js_array_methods", 8, ("map, filter, reduce", "map, filter, reduce"),
        ("map promění každý prvek, filter nechá jen vyhovující a reduce pole poskládá do jedné hodnoty.",
         "map turns each item into another, filter keeps the matching ones and reduce folds an array into one value."),
        ("sort bez porovnávací funkce řadí čísla jako texty.", "sort without a compare function orders numbers as texts."),
        """
            const vahy = [1, 4, {v}];
            console.log(vahy.filter((v) => v > 3).reduce((a, b) => a + b, 0));
        """, 6, ["11", "10", "6"], 1,
        ("Zůstanou 4 a 6, dohromady 10.", "4 and 6 stay, together 10."),
        ("Ze seznamu 1 až n vezmi sudá čísla a vrať součet jejich druhých mocnin.", "From the list 1 to n take the even numbers and return the sum of their squares."),
        """
            return Array.from({ length: n }, (_, i) => i + 1)
                .filter((x) => x % 2 === 0)
                .map((x) => x * x)
                .reduce((a, b) => a + b, 0);
        """)

    # ---- oblast 9
    tema("js_errors", 9, ("throw, try, catch, finally", "throw, try, catch, finally"),
        ("throw vyhodí chybu, catch ji zachytí a finally proběhne v každém případě. Chyba nese zprávu v message.",
         "throw raises an error, catch handles it and finally runs either way. The error carries its text in message."),
        ("Nezachycená chyba ukončí celý program.", "An error nobody catches ends the whole program."),
        """
            let stav = 0;
            try {
                if ({v} > 5) {
                    throw new Error("moc");
                }
                stav = 1;
            } catch (chyba) {
                stav = 2;
            }
            console.log(stav);
        """, 8, ["1", "0", "2"], 2,
        ("Osm je víc než pět, chyba skočí rovnou do catch.", "Eight is more than five, so the error jumps to catch."),
        ("Vrať n. Když je n větší než 10, vyhoď chybu, zachyť ji a vrať -1.", "Return n. If n exceeds 10 throw an error, catch it and return -1."),
        """
            try {
                if (n > 10) {
                    throw new Error("moc");
                }
                return n;
            } catch (chyba) {
                return -1;
            }
        """)

    # ---- oblast 10
    tema("js_input", 10, ("Vstup programu", "Program input"),
        ("Herní funkce readline() vrátí další řádek jako text nebo null, když už žádný není. Na čísla ho převeď přes Number.",
         "The game's readline() function returns the next line as a string, or null when there are no lines left. Convert it to a number with Number."),
        ("Sečtené texty se spojí: \"2\" + \"3\" je \"23\".", "Added texts are glued: \"2\" + \"3\" is \"23\"."),
        """
            const radek = "{v} 4";
            const casti = radek.split(" ");
            console.log(Number(casti[0]) + Number(casti[1]));
        """, 3, ["34", "7", "3"], 1,
        ("Number převede oba texty, a tak se sčítá.", "Number converts both texts, so they are added."),
        ("Z textu, kde je n a číslo 5 oddělené mezerou, vrať jejich součet.", "From a text with n and 5 separated by a space, return their sum."),
        """
            const casti = `${n} 5`.split(" ");
            return Number(casti[0]) + Number(casti[1]);
        """)

    # ---- oblast 11
    tema("js_destructuring", 11, ("Rozklad a tři tečky", "Destructuring and three dots"),
        ("Rozklad vytáhne hodnoty do jmen: const [a, b] = pole nebo const {jmeno} = objekt. Tři tečky posbírají zbytek.",
         "Destructuring pulls values into names: const [a, b] = array or const {jmeno} = object. Three dots collect the rest."),
        ("V zápisu {jmeno} se proměnná jmenuje stejně jako klíč. V zápisu {jmeno: kdo} čteš klíč jmeno do proměnné kdo.", "With {jmeno}, the variable has the same name as the key. With {jmeno: kdo}, you read the jmeno property into a variable called kdo."),
        """
            const [prvni, ...zbytek] = [{v}, 2, 3];
            console.log(prvni + zbytek.length);
        """, 4, ["4", "6", "7"], 1,
        ("prvni je 4 a zbytek má dva prvky.", "prvni is 4 and the rest has two items."),
        ("Z pole [n, 1, 1] vrať první prvek zvětšený o počet zbylých.", "From [n, 1, 1] return the first item plus the number of the others."),
        """
            const [prvni, ...zbytek] = [n, 1, 1];
            return prvni + zbytek.length;
        """)

    # ---- oblast 12
    tema("js_map_set", 12, ("Map a Set", "Map and Set"),
        ("Set drží každou hodnotu jen jednou. Map páruje klíč s hodnotou a čte se přes get, zapisuje přes set.",
         "A Set keeps each value once. A Map pairs a key with a value, read with get and written with set."),
        ("mapa[klic] nečte klíč mapy. Použij mapa.get(klic).", "map[key] does not read a map key. Use map.get(key)."),
        """
            const videne = new Set([1, 2, {v}]);
            console.log(videne.size);
        """, 2, ["3", "2", "1"], 1,
        ("Dvojka už v množině je, znovu se nepřidá.", "Two is already in the set, it is not added again."),
        ("Do množiny vlož zbytky po dělení třemi čísel 1 až n a vrať, kolik jich je.", "Add the remainders modulo three of 1 to n into a set and return its size."),
        """
            const zbytky = new Set();
            for (let i = 1; i <= n; i++) {
                zbytky.add(i % 3);
            }
            return zbytky.size;
        """)

    # ---- oblast 13
    tema("js_copies", 13, ("Kopie do hloubky", "Copies that go deep"),
        ("{...o} zkopíruje jen první patro. Vnořené pole zkopíruj zvlášť, jinak ho obě kopie sdílejí.",
         "{...o} copies only the top level. Copy nested arrays separately, or both copies share them."),
        ("Po mělké kopii změna vnitřku mění i originál.", "After a shallow copy, changing the inside changes the original."),
        """
            const a = { perly: [1] };
            const b = { ...a };
            b.perly.push({v});
            console.log(a.perly.length);
        """, 7, ["1", "7", "2"], 2,
        ("Kopie sdílí pole perly, takže i originál má dva prvky.", "The copy shares the perly array, so the original has two items too."),
        ("Začni s objektem {perly: [1]}. Zkopíruj objekt i jeho pole perly. Do pole v kopii přidej n dalších perel a vrať součet délek obou polí.", "Start with {perly: [1]}. Copy the object and its perly array. Add n pearls to the copied array and return the sum of both array lengths."),
        """
            const a = { perly: [1] };
            const b = { perly: [...a.perly] };
            for (let i = 0; i < n; i++) {
                b.perly.push(1);
            }
            return a.perly.length + b.perly.length;
        """)

    # ---- oblast 14
    tema("js_validation", 14, ("Kontrola vstupu", "Validating input"),
        ("Zkontroluj data dřív, než s nimi počítáš. Number.isInteger pozná celé číslo a vlastní třída chyby řekne, co se stalo.",
         "Check data before you compute with it. Number.isInteger recognises a whole number and your own error class says what happened."),
        ("Number(\"\") je 0. Prázdný vstup zkontroluj zvlášť.", "Number(\"\") is 0. Check for empty input separately."),
        """
            const text = "{v}";
            const hodnota = Number(text);
            console.log(Number.isInteger(hodnota) && hodnota > 0);
        """, 5, ["5", "true", "false"], 1,
        ("Text \"5\" se převede na celé kladné číslo.", "The text \"5\" becomes a whole positive number."),
        ("Vrať n, když je to celé kladné číslo pod 100. Jinak -1.", "Return n if it is a whole positive number below 100. Otherwise -1."),
        """
            if (!Number.isInteger(n) || n <= 0 || n >= 100) {
                return -1;
            }
            return n;
        """)

    # ---- oblast 15
    tema("js_testing", 15, ("Zkoušky kódu", "Testing code"),
        ("Zkouška zavolá funkci a špatný výsledek ohlásí přes throw new Error. Nejvíc chyb bývá na hranicích.",
         "A test calls a function and reports a wrong result with throw new Error. Most bugs live on the boundaries."),
        ("Jeden běžný vstup chybu na hranici neodhalí.", "One ordinary input will not reveal a boundary bug."),
        """
            function dost(x) {
                return x >= 10;
            }
            console.log(dost({v}));
        """, 10, ["false", "true", "10"], 1,
        ("Deset je na hranici a >= ji bere.", "Ten is on the boundary and >= accepts it."),
        ("Vrať 1, když dost(n) platí (hranice je 5), jinak 0.", "Return 1 if dost(n) holds with the limit 5, otherwise 0."),
        "return dost(n) ? 1 : 0;", helpers="""
            function dost(x) {
                return x >= 5;
            }
        """)

    # ---- oblast 16
    tema("js_composition", 16, ("Skládání funkcí", "Composing functions"),
        ("Funkci můžeš poslat jako hodnotu a řetězit: výsledek jedné je vstup další. flatMap a Object.fromEntries skládají kolekce.",
         "A function can be passed as a value and chained: one result is the next one's input. flatMap and Object.fromEntries assemble collections."),
        ("Pořadí záleží: zdvojit a přičíst není přičíst a zdvojit.", "Order matters: double then add differs from add then double."),
        """
            const zdvoj = (x) => x * 2;
            const pridej = (x) => x + 1;
            console.log(pridej(zdvoj({v})));
        """, 4, ["10", "9", "8"], 1,
        ("Nejdřív 4 · 2 = 8, pak 8 + 1 = 9.", "First 4 · 2 = 8, then 8 + 1 = 9."),
        ("Na n použij nejdřív přičtení tří, potom zdvojení.", "Apply adding three to n first and then doubling."),
        "return zdvoj(pridej(n));", helpers="""
            const zdvoj = (x) => x * 2;
            const pridej = (x) => x + 3;
        """)

    tema("js_async", 16, ("Sliby a čekání", "Promises and waiting"),
        ("Promise (slib) představuje výsledek, který může přijít později, nebo chybu. await v async funkci počká na výsledek, než funkce pokračuje, a zbytek programu mezitím běží dál. Časovače ve hře jen určují pořadí, skutečný čas neubíhá.",
         "A Promise represents a result that may arrive later, or an error. Inside an async function, await waits for the result before the function continues, while the rest of the program keeps running. In the game, timers only determine order and no real time passes."),
        ("Když zapomeneš await, pracuješ se slibem místo s jeho výsledkem.",
         "If you forget await, you are working with the promise instead of its result."),
        """
            async function secti(n) {
                const cislo = await Promise.resolve(n);
                console.log(cislo + 2);
            }
            secti({v});
        """, 5, ["5", "7", "[object Promise]2"], 1,
        ("await ze splněného slibu získá pět a pak se přičtou dvě.",
         "await gets five from the fulfilled promise, then two is added."),
        ("Funkce dopln(n) k zadanému číslu přičte jedna. Použij ji a vrať její výsledek, i když n je nula.",
         "The function dopln(n) adds one to the given number. Use it and return its result, even when n is zero."),
        "return dopln(n);", helpers="""
            async function dopln(n) {
                const cislo = await Promise.resolve(n);
                return cislo + 1;
            }
        """)

    # ---- oblast 17
    tema("js_records", 17, ("Evidence: záznamy a přehled", "A register: records and report"),
        ("Záznamy drž v Map podle čísla, před vložením zkontroluj a chyby hlas vlastním druhem. Přehled pak jen projde mapu.",
         "Keep records in a Map by id, check before inserting and report failures with your own error kind. The report then just walks the map."),
        ("Chybný záznam nesmí zůstat napůl uložený.", "A bad record must not be left half saved."),
        """
            const evidence = new Map();
            evidence.set("a", 2);
            evidence.set("b", {v});
            evidence.set("a", 1);
            console.log(evidence.size + evidence.get("a"));
        """, 5, ["4", "8", "3"], 2,
        ("Druhý zápis klíče a jen přepíše hodnotu. Velikost 2 a hodnota 1 dají 3.", "Setting a again only overwrites it. Size 2 plus value 1 makes 3."),
        ("Do mapy zapiš čísla 1 až n pod jejich zbytek po dělení čtyřmi a vrať počet klíčů.", "Record 1 to n in a map under their remainder modulo four and return the number of keys."),
        """
            const podle = new Map();
            for (let i = 1; i <= n; i++) {
                podle.set(i % 4, i);
            }
            return podle.size;
        """)

    for key, name in {
        "6": ("Propast Odkazů", "Abyss of References"),
        "7": ("Citadela Objektů", "Citadel of Objects"),
        "8": ("Věž Funkcí", "Tower of Functions"),
        "10": ("Město Rozkladu", "City of Destructuring"),
        "11": ("Sklady Map a Množin", "Warehouses of Maps and Sets"),
        "12": ("Kovárna Kopií", "Forge of Copies"),
        "13": ("Soud Poctivých Vstupů", "Court of Honest Input"),
        "15": ("Akademie JavaScriptu", "JavaScript Academy"),
        "finale2": ("Evidence Rady", "Council Register"),
    }.items():
        js.region(key, name)
