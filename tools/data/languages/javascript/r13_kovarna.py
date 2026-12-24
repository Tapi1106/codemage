"""JavaScript, oblast 13: Kovárna. Neměnnost, mělká a hluboká kopie, uzávěr jako paměť."""
from kit import code, hide, rule, show


def fill(js):
    recept = {"nazev": "bronz", "prisady": ["měď", "cín"]}
    js.fix("r13_q01", "jeweler", ("Oprav: přepsaný recept", "Fix: the overwritten recipe"),
        ("Klenotnice chce zkusit nový recept jako kopii starého a přidat do něj jednu přísadu. Funkce vrací dvojici [starý, nový], jenže přísada se objeví i ve starém receptu. Starý recept musí zůstat beze změny.",
         "The jeweler wants to try a new recipe as a copy of the old one and add one ingredient to it. The function returns a pair [old, new], but the ingredient turns up in the old recipe too. The old recipe must stay unchanged."),
        entry="zkusebni",
        starter=code("""
            function zkusebni(recept, prisada) {
                const novy = { ...recept };
                novy.prisady.push(prisada);
                return [recept, novy];
            }
        """),
        solution=code("""
            function zkusebni(recept, prisada) {
                const novy = { ...recept, prisady: [...recept.prisady, prisada] };
                return [recept, novy];
            }
        """),
        tests=[show([recept, "olovo"], [recept, {"nazev": "bronz", "prisady": ["měď", "cín", "olovo"]}]),
               show([{"nazev": "sklo", "prisady": ["písek"]}, "soda"], [{"nazev": "sklo", "prisady": ["písek"]}, {"nazev": "sklo", "prisady": ["písek", "soda"]}]),
               hide([{"nazev": "nic", "prisady": []}, "uhlí"], [{"nazev": "nic", "prisady": []}, {"nazev": "nic", "prisady": ["uhlí"]}])],
        hints=[("Rozbalení ... kopíruje jen první patro. Pole uvnitř zůstává jedno.", "Spreading ... copies only the top level. The array inside stays one."),
               ("Novou kopii potřebuje i pole přísad, ne jen recept okolo.", "The ingredient array needs its own new copy, not only the recipe around it.")])

    mrizka = [["a", "b"], ["c", "d"]]
    js.write("r13_q02", "assayer", ("Zkušební odlitek formy", "A test cast of the mould"),
        ("Zkoušeč upravuje formu, což je pole řádků se znaky. Vrať dvojici [původní, nová], kde nová forma má na pozici [radek, sloupec] daný znak. Původní forma se nesmí změnit. Pozice je vždy uvnitř formy.",
         "The assayer alters a mould, an array of rows of characters. Return a pair [original, new] where the new mould has the given character at [row, column]. The original must not change. The position is always inside the mould."),
        entry="odlitek",
        starter=code("""
            function odlitek(forma, radek, sloupec, znak) {
                return [forma, forma];
            }
        """),
        solution=code("""
            function odlitek(forma, radek, sloupec, znak) {
                const nova = forma.map((rada) => [...rada]);
                nova[radek][sloupec] = znak;
                return [forma, nova];
            }
        """),
        tests=[show([mrizka, 0, 1, "X"], [mrizka, [["a", "X"], ["c", "d"]]]), show([[["o", "o", "o"]], 0, 2, "."], [[["o", "o", "o"]], [["o", "o", "."]]]),
               hide([mrizka, 1, 0, "c"], [mrizka, mrizka], "stejný znak"), hide([[["z"]], 0, 0, "w"], [[["z"]], [["w"]]])],
        hints=[("Pole řádků potřebuje dvě kopie: seznam řádků i každý řádek.", "A list of rows needs two copies: the list and each row."),
               ("map projde řádky a z každého udělá nové pole.", "map goes through the rows and makes a new array from each.")])

    js.write("r13_q03", "melter", ("Pec, která si pamatuje", "The furnace that remembers"),
        ("Tavič plní pec. Napiš vyrobPec(kapacita), která vrátí funkci. Ta přidá do pece dávku kilogramů, pokud se tam celá vejde, a vrátí, kolik kilogramů v peci je. Dávka, která se nevejde, se odmítne a obsah se nezmění. Stav si pec pamatuje sama. Funkce zkouska je hotová.",
         "The melter is loading the furnace. Write vyrobPec(capacity) returning a function. That one adds a load of kilograms if all of it fits and returns how many kilograms are in the furnace. A load that does not fit is refused and the content stays. The furnace remembers its state itself. The function zkouska is done."),
        entry="zkouska",
        starter=code("""
            function vyrobPec(kapacita) {
                return (davka) => 0;
            }

            function zkouska(kapacita, davky) {
                return davky.map(vyrobPec(kapacita));
            }
        """),
        solution=code("""
            function vyrobPec(kapacita) {
                let obsah = 0;
                return (davka) => {
                    if (obsah + davka <= kapacita) {
                        obsah += davka;
                    }
                    return obsah;
                };
            }

            function zkouska(kapacita, davky) {
                return davky.map(vyrobPec(kapacita));
            }
        """),
        tests=[show([10, [4, 5, 3, 1]], [4, 9, 9, 10]), show([5, [6, 5, 1]], [0, 5, 5]),
               hide([0, [0, 1]], [0, 0], "pec bez místa"), hide([20, []], []), hide([7, [3, 3, 3, 1]], [3, 6, 6, 7])],
        hints=[("Proměnná s obsahem musí žít mimo vrácenou funkci, ale uvnitř vyrobPec.", "The content variable must live outside the returned function but inside vyrobPec."),
               ("Vrácená funkce si proměnné ze svého okolí nese s sebou a smí je měnit.", "A returned function carries its surrounding variables with it and may change them.")])

    js.predict("r13_q04", "assayer", ("Předpověz: kopie a dvě pece", "Predict: a copy and two furnaces"),
        ("Zkoušeč zkopíruje cechovní truhlu a pak postaví dvě počítadla. Co program vypíše?",
         "The assayer copies the guild chest and then builds two counters. What does the program print?"),
        code("""
            const cech = { zlato: 5, perly: ["a"] };
            const kopie = { ...cech };
            kopie.zlato = 9;
            kopie.perly.push("b");
            console.log(`${cech.zlato} ${cech.perly.length}`);

            function pocitadlo() {
                let n = 0;
                return () => ++n;
            }
            const prvni = pocitadlo();
            const druhe = pocitadlo();
            console.log(`${prvni()} ${prvni()} ${druhe()}`);
        """), "5 2\n1 2 1",
        hints=[("Číslo se při kopii opíše, pole se jen sdílí.", "A number is copied over, an array is only shared."),
               ("Každé volání pocitadlo() založí vlastní proměnnou n.", "Each call of pocitadlo() creates its own n.")])

    kameny = [{"nazev": "opál", "cena": 30}, {"nazev": "rubín", "cena": 90}, {"nazev": "jaspis", "cena": 12}, {"nazev": "safír", "cena": 70}]
    poradi = ["opál", "rubín", "jaspis", "safír"]
    js.modify("r13_q05", "jeweler", ("Uprav: tři nejdražší, bez přehazování", "Modify: the top three, without shuffling"),
        ("Výloha teď vrací všechny kameny od nejdražšího, jenže při tom přehází i regál. Uprav funkci, aby vrátila dvojici: názvy až tří nejdražších kamenů od nejvyšší ceny a názvy v původním pořadí regálu. Při stejné ceně zachovej pořadí z regálu. Vstupní pole se nesmí změnit.",
         "The display now returns all gems from the dearest, but it shuffles the shelf along the way. Modify it to return a pair: the names of up to three gems in descending price order, and all names in the original shelf order. Keep the shelf order when prices are equal. The input array must not change."),
        entry="vyloha",
        starter=code("""
            function vyloha(kameny) {
                kameny.sort((a, b) => b.cena - a.cena);
                return [kameny.map((k) => k.nazev), kameny.map((k) => k.nazev)];
            }
        """),
        solution=code("""
            function vyloha(kameny) {
                const nejdrazsi = [...kameny].sort((a, b) => b.cena - a.cena).slice(0, 3);
                return [nejdrazsi.map((k) => k.nazev), kameny.map((k) => k.nazev)];
            }
        """),
        tests=[show([kameny], [["rubín", "safír", "opál"], poradi]),
               show([[{"nazev": "a", "cena": 1}, {"nazev": "b", "cena": 2}]], [["b", "a"], ["a", "b"]]),
               hide([[]], [[], []], "prázdný regál"), hide([[{"nazev": "x", "cena": 5}]], [["x"], ["x"]])],
        hints=[("sort přeskládá přesně to pole, na kterém ho zavoláš.", "sort rearranges exactly the array it is called on."),
               ("Řaď kopii a teprve z ní ukroj začátek.", "Sort a copy and cut the beginning from it.")])

    js.write("r13_boss", "memsmith", ("Zkouška: dílna s návratem", "Trial: the workshop with undo"),
        ("Brok povede dílnu, ve které jde vrátit krok. Dostaneš sklad {id: síla} a příkazy. [\"kuj\", id, síla] přidá nebo přepíše zbraň, [\"vyrad\", id] ji odstraní (neexistující je chyba) a [\"zpet\"] vrátí poslední platnou změnu (bez ní je to chyba). Vrať { konec, kroku, chyb, puvodni }: konečný sklad, počet změn, které ještě jdou vrátit, počet chybných příkazů a nedotčený původní sklad.",
         "Brok will run a workshop where you can undo a step. You get a stock {id: power} and commands. [\"kuj\", id, power] adds or rewrites a weapon, [\"vyrad\", id] removes it (a missing one is an error) and [\"zpet\"] undoes the last valid change (without one it is an error). Return { konec, kroku, chyb, puvodni }: the final stock, the number of changes still undoable, the number of bad commands and the untouched original stock."),
        entry="dilna",
        starter=code("""
            function dilna(pocatek, prikazy) {
                return { konec: pocatek, kroku: 0, chyb: 0, puvodni: pocatek };
            }
        """),
        solution=code("""
            function dilna(pocatek, prikazy) {
                let sklad = { ...pocatek };
                const historie = [];
                let chyb = 0;
                for (const [druh, id, sila] of prikazy) {
                    if (druh === "kuj") {
                        historie.push(sklad);
                        sklad = { ...sklad, [id]: sila };
                    } else if (druh === "vyrad" && id in sklad) {
                        historie.push(sklad);
                        const dalsi = { ...sklad };
                        delete dalsi[id];
                        sklad = dalsi;
                    } else if (druh === "zpet" && historie.length > 0) {
                        sklad = historie.pop();
                    } else {
                        chyb++;
                    }
                }
                return { konec: sklad, kroku: historie.length, chyb, puvodni: pocatek };
            }
        """),
        tests=[show([{"mec": 5}, [["kuj", "stit", 3], ["vyrad", "mec"], ["zpet"]]], {"konec": {"mec": 5, "stit": 3}, "kroku": 1, "chyb": 0, "puvodni": {"mec": 5}}),
               show([{}, [["vyrad", "luk"], ["zpet"], ["kuj", "luk", 2]]], {"konec": {"luk": 2}, "kroku": 1, "chyb": 2, "puvodni": {}}),
               hide([{"a": 1}, []], {"konec": {"a": 1}, "kroku": 0, "chyb": 0, "puvodni": {"a": 1}}, "žádné příkazy"),
               hide([{"a": 1}, [["kuj", "a", 9], ["kuj", "a", 4], ["zpet"], ["zpet"], ["zpet"]]], {"konec": {"a": 1}, "kroku": 0, "chyb": 1, "puvodni": {"a": 1}}, "návrat až na začátek"),
               hide([{"x": 2}, [["vyrad", "x"], ["vyrad", "x"], ["kuj", "y", 0], ["neco"]]], {"konec": {"y": 0}, "kroku": 2, "chyb": 2, "puvodni": {"x": 2}})],
        hints=[("Aby šlo vrátit krok, ulož si před změnou celý stav a nikdy ho už neupravuj.", "To undo a step, save the whole state before a change and never alter it afterwards."),
               ("Změna znamená nový objekt. Do historie dej ten starý a pracuj s novým.", "A change means a new object. Put the old one in the history and work with the new.")])

    # ---- malé úlohy polních úkolů

    js.field(13, ("Vrať [původní, nové], kde nové pole má prvek na konci a původní se nezměnil.", "Return [original, new] where the new array has the item at the end and the original is unchanged."),
        entry="pridej",
        starter="function pridej(pole, x) {\n    const nove = pole;\n    nove.push(x);\n    return [pole, nove];\n}\n",
        solution="function pridej(pole, x) {\n    const nove = [...pole, x];\n    return [pole, nove];\n}\n",
        tests=[show([[1, 2], 3], [[1, 2], [1, 2, 3]]), show([["a"], "b"], [["a"], ["a", "b"]]), hide([[], 0], [[], [0]])])
    js.field(13, ("Vrať [starou cenu, novou cenu]. Nová je o 5 nižší a stará se nesmí změnit.", "Return [old price, new price]. The new one is 5 lower and the old one must not change."),
        entry="zlevni",
        starter="function zlevni(zbozi) {\n    const nove = zbozi;\n    nove.cena -= 5;\n    return [zbozi.cena, nove.cena];\n}\n",
        solution="function zlevni(zbozi) {\n    const nove = { ...zbozi };\n    nove.cena -= 5;\n    return [zbozi.cena, nove.cena];\n}\n",
        tests=[show([{"cena": 40}], [40, 35]), show([{"cena": 5}], [5, 0]), hide([{"cena": 100}], [100, 95])])
    js.field(13, ("Počítadlo má při každém zavolání vrátit o jednu víc. Vrať pole prvních n hodnot.", "The counter must return one more on every call. Return an array of the first n values."),
        entry="prvnich",
        starter="function prvnich(n) {\n    const citac = () => {\n        let i = 0;\n        return ++i;\n    };\n    return Array.from({ length: n }, citac);\n}\n",
        solution="function prvnich(n) {\n    let i = 0;\n    const citac = () => ++i;\n    return Array.from({ length: n }, citac);\n}\n",
        tests=[show([3], [1, 2, 3]), show([1], [1]), hide([0], []), hide([4], [1, 2, 3, 4])])
    js.field(13, ("Vrať [původní, seřazené] od nejmenšího. Vstup se nesmí přeřadit.", "Return [original, sorted] ascending. The input must not be reordered."),
        entry="serad",
        starter="function serad(cisla) {\n    const serazene = cisla.sort((a, b) => a - b);\n    return [cisla, serazene];\n}\n",
        solution="function serad(cisla) {\n    const serazene = [...cisla].sort((a, b) => a - b);\n    return [cisla, serazene];\n}\n",
        tests=[show([[3, 1, 2]], [[3, 1, 2], [1, 2, 3]]), show([[10, 9]], [[10, 9], [9, 10]]), hide([[]], [[], []]), hide([[5]], [[5], [5]])])
    js.field(13, ("Vrať [původní, kopie], kde v kopii má první řádek na začátku nulu. Původní mřížka se nesmí změnit.", "Return [original, copy] where the copy has zero at the start of the first row. The original grid must not change."),
        entry="vynuluj",
        starter="function vynuluj(mrizka) {\n    const kopie = [...mrizka];\n    kopie[0][0] = 0;\n    return [mrizka, kopie];\n}\n",
        solution="function vynuluj(mrizka) {\n    const kopie = mrizka.map((r) => [...r]);\n    kopie[0][0] = 0;\n    return [mrizka, kopie];\n}\n",
        tests=[show([[[5, 6], [7]]], [[[5, 6], [7]], [[0, 6], [7]]]), show([[[1]]], [[[1]], [[0]]]), hide([[[9, 9], [9, 9]]], [[[9, 9], [9, 9]], [[0, 9], [9, 9]]])])
