"""JavaScript, oblast 6: Propast Odkazů. Sdílené objekty, kopie ..., null, undefined, ?. a ??."""
from kit import changed, code, hide, show


def fill(js):
    js.demo("r6_d1", "warden", ("Ukázka: jedna mapa, dvě jména", "Demo: one map, two names"),
        ("Vesna ti ukáže, že proměnná s objektem drží jen odkaz na něj. Kopie s ... je nový objekt. Spusť ukázku a sleduj, která mapa se změnila.",
         "Vesna shows that a variable holding an object only holds a reference to it. A copy made with ... is a new object. Run the demo and watch which map changed."),
        code("""
            const mapa = { nazev: "Propast", mosty: 3 };
            const odkaz = mapa;
            odkaz.mosty = 5;
            console.log(mapa.mosty);

            const opis = { ...mapa };
            opis.mosty = 9;
            console.log(mapa.mosty);
            console.log(mapa.lana);
        """))

    js.predict("r6_q01", "cartographer", ("Předpověz: dvě cesty přes propast", "Predict: two routes over the abyss"),
        ("Kartograf si trasu nejdřív jen ukáže jiným jménem a pak opíše. push mění samo pole, takže ho vidí všichni, kdo na něj ukazují. Co se vypíše?",
         "The cartographer first points at the route with another name, then copies it. push changes the array itself, so everyone pointing at it sees it. What gets printed?"),
        code("""
            const trasa = ["brána"];
            const druha = trasa;
            druha.push("most");

            function prodluz(kroky) {
                kroky.push("věž");
            }
            prodluz(trasa);

            const opis = [...trasa];
            opis.push("dno");

            console.log(druha.length);
            console.log(trasa.join(" > "));
            console.log(opis.length);
            console.log(trasa === druha);
            console.log(trasa === opis);
        """), "3\nbrána > most > věž\n4\ntrue\nfalse",
        hints=[("Které z těchhle jmen ukazují na stejné pole a které na nové?", "Which of these names point to the same array and which to a new one?"),
               ("=== u polí se ptá, jestli je to jedno a to samé pole.", "=== on arrays asks whether it is one and the same array.")])

    js.write("r6_q02", "collector", ("Napiš: vyměň exponáty", "Write: swap the exhibits"),
        ("Sběratel chce prohodit dva exponáty v řadě na policích. Funkce dostane pole a dva indexy a má pole změnit na místě. Nic nevrací.",
         "The collector wants to swap two exhibits on his shelf. The function gets the array and two indexes and must change the array in place. It returns nothing."),
        entry="prohod",
        starter=code("""
            function prohod(police, i, j) {

            }
        """),
        solution=code("""
            function prohod(police, i, j) {
                const docasny = police[i];
                police[i] = police[j];
                police[j] = docasny;
            }
        """),
        tests=[changed([["a", "b", "c"], 0, 2], [["c", "b", "a"], 0, 2]), changed([[1, 2], 0, 1], [[2, 1], 0, 1]), changed([["x", "y"], 1, 1], [["x", "y"], 1, 1], False), changed([[5, 6, 7, 8], 3, 0], [[8, 6, 7, 5], 3, 0], False)],
        hints=[("Kdybys přepsal první místo druhým, co by se ztratilo?", "If you overwrote the first spot with the second, what would be lost?"),
               ("Jednu hodnotu si nejdřív schovej do pomocné proměnné.", "Keep one value in a helper variable first.")])

    js.blanks("r6_q03", "lamplighter", ("Doplň: nová lampa z staré", "Fill in: a new lamp from an old one"),
        ("Lampář opisuje záznam o lampě a u opisu nastaví, že svítí. Původní záznam se nesmí změnit. Doplň znaky kopie a hodnotu.",
         "The lamplighter copies a lamp record and sets the copy to lit. The original record must not change. Fill in the copy signs and the value."),
        entry="rozsvit",
        starter=code("""
            function rozsvit(lampa) {
                return { ____lampa, sviti: ____ };
            }
        """),
        solution=code("""
            function rozsvit(lampa) {
                return { ...lampa, sviti: true };
            }
        """),
        tests=[show([{"id": 1, "olej": 3, "sviti": False}], {"id": 1, "olej": 3, "sviti": True}), show([{"id": 2, "olej": 0, "sviti": True}], {"id": 2, "olej": 0, "sviti": True}), hide([{"id": 7, "sviti": False}], {"id": 7, "sviti": True}, "bez oleje")],
        hints=[("Tři tečky rozbalí všechny vlastnosti starého objektu do nového.", "Three dots spread all properties of the old object into the new one."),
               ("Vlastnost napsaná za kopií přepíše tu zkopírovanou.", "A property written after the copy overrides the copied one.")])

    js.fix("r6_q04", "forger", ("Oprav: vzor se nesmí otupit", "Fix: the pattern must stay sharp"),
        ("Kovářka ková dva meče podle jednoho vzoru a každému přidá jedno ostří. Jenže při kování prvního meče přidá ostří i do vzoru a druhý meč vyjde o jedno lepší. Vzor se má zachovat.",
         "The smith forges two swords after one pattern and adds one edge to each. The first forging changes the pattern too, so the second sword comes out one better. The pattern must stay as it was."),
        entry="dvaMece",
        starter=code("""
            function ukuj(vzor) {
                const mec = vzor;
                mec.ostri += 1;
                return mec;
            }

            function dvaMece(vzor) {
                const prvni = ukuj(vzor);
                const druhy = ukuj(vzor);
                return [prvni.ostri, druhy.ostri, vzor.ostri];
            }
        """),
        solution=code("""
            function ukuj(vzor) {
                const mec = { ...vzor };
                mec.ostri += 1;
                return mec;
            }

            function dvaMece(vzor) {
                const prvni = ukuj(vzor);
                const druhy = ukuj(vzor);
                return [prvni.ostri, druhy.ostri, vzor.ostri];
            }
        """),
        tests=[show([{"ostri": 3}], [4, 4, 3]), show([{"ostri": 1}], [2, 2, 1]), hide([{"ostri": 0}], [1, 1, 0], "tupý vzor")],
        hints=[("Kolik objektů v programu je doopravdy: jeden, nebo dva?", "How many objects does the program really have, one or two?"),
               ("Přiřazení = objekt nekopíruje. Kopii udělá { ...objekt }.", "Assigning with = does not copy an object. { ...object } does.")])

    js.write("r6_q05", "warden", ("Napiš: hloubka u římsy", "Write: the depth at a ledge"),
        ("Vesna se ptá, jak hluboko je pod římsou. Funkce dostane záznam o římse, ale ten může chybět (null) a nemusí mít hloubku. V obou případech vrať -1. Hloubka 0 je platná. Zápis a?.b dá undefined, když a chybí, a x ?? y sáhne po y jen místo null a undefined.",
         "Vesna asks how deep it is below a ledge. The function gets the ledge record, which may be missing (null) and may lack a depth. In both cases return -1. A depth of 0 is valid. a?.b gives undefined when a is missing, and x ?? y takes y only instead of null or undefined."),
        entry="hloubka",
        starter=code("""
            function hloubka(rimsa) {
                return 0;
            }
        """),
        solution=code("""
            function hloubka(rimsa) {
                return rimsa?.hloubka ?? -1;
            }
        """),
        tests=[show([{"hloubka": 5}], 5), show([None], -1), show([{}], -1), hide([{"hloubka": 0}], 0, "u samého dna"), hide([{"jmeno": "Orel"}], -1, "jen jméno")],
        hints=[("?. se zeptá na vlastnost, jen když objekt existuje.", "?. asks for a property only when the object exists."),
               ("?? sáhne po náhradě jen pro null a undefined, nulu nechá.", "?? takes the fallback only for null and undefined, it keeps zero.")],
        statements=2)

    js.predict("r6_q06", "lamplighter", ("Předpověz: zhasnuto, nebo nic", "Predict: unlit or nothing"),
        ("Na undefined narazíš třeba při čtení chybějící vlastnosti. Hodnotou null často výslovně označíš, že něco chybí. || a ?? se liší u nuly. Co se vypíše?",
         "You may get undefined when reading a missing property. Use null to mark deliberately absent values. || and ?? differ for zero. What gets printed?"),
        code("""
            let lampa;
            console.log(lampa);
            lampa = null;
            console.log(lampa == undefined);
            console.log(lampa === undefined);

            const kahan = {};
            console.log(kahan.plamen ?? "zhasnuto");
            console.log(0 || "zhasnuto");
            console.log(0 ?? "zhasnuto");
        """), "undefined\ntrue\nfalse\nzhasnuto\nzhasnuto\n0",
        hints=[("Pro nulu se || a ?? zachovají každý jinak.", "For zero, || and ?? behave differently."),
               ("null == undefined platí, ale === mezi nimi rozliší.", "null == undefined holds, but === tells them apart.")])

    js.fix("r6_q07", "collector", ("Oprav: dar zdarma", "Fix: the free gift"),
        ("Sběratel odhaduje cenu vitríny: bez uvedené ceny je to 100 zlatých. Funkce ale udělá 100 i z předmětu, který má cenu nula. Oprav jedinou věc.",
         "The collector prices a display case: without a stated price it is 100 gold. The function also turns an item priced at zero into 100. Fix one thing."),
        entry="cena",
        starter=code("""
            function cena(vec) {
                return vec.cena || 100;
            }
        """),
        solution=code("""
            function cena(vec) {
                return vec.cena ?? 100;
            }
        """),
        tests=[show([{"cena": 0}], 0), show([{}], 100), hide([{"cena": 5}], 5), hide([{"cena": None}], 100, "cena je null")],
        hints=[("Které hodnoty operátor || považuje za prázdné?", "Which values does || consider empty?"),
               ("?? nahradí jen null a undefined, číslo nula nechá být.", "?? replaces only null and undefined and leaves zero alone.")])

    js.write("r6_q08", "cartographer", ("Napiš: jméno brodu", "Write: the name of the ford"),
        ("Kartograf má záznam o kraji, v něm řeku a v ní brod. Cokoli z toho může chybět nebo být null a ?. jde řetězit, třeba a?.b?.c. Vrať jméno brodu, jinak text neznámý.",
         "The cartographer has a region record, with a river inside it and a ford inside that. Any of them may be missing or null and ?. can be chained, such as a?.b?.c. Return the ford's name, otherwise the text neznámý."),
        entry="jmenoBrodu",
        starter=code("""
            function jmenoBrodu(kraj) {
                return "";
            }
        """),
        solution=code("""
            function jmenoBrodu(kraj) {
                return kraj?.reka?.brod?.jmeno ?? "neznámý";
            }
        """),
        tests=[show([{"reka": {"brod": {"jmeno": "Kamenný"}}}], "Kamenný"), show([{"reka": None}], "neznámý"), show([None], "neznámý"), hide([{}], "neznámý", "prázdný záznam"), hide([{"reka": {"brod": {}}}], "neznámý", "brod beze jména")],
        hints=[("Každý krok do hloubky může narazit na prázdno.", "Every step deeper can hit nothing."),
               ("?. se dá řetězit, jeden za druhým.", "?. can be chained, one after another.")],
        statements=2)

    js.modify("r6_q09", "forger", ("Uprav: fronta zakázek", "Modify: the order queue"),
        ("Kovářka přidává zakázku na konec fronty. Uprav funkci, ať spěšná zakázka (spech je true) jde na začátek. A nesmí měnit frontu, kterou dostala. Vrať novou.",
         "The smith adds an order to the end of her queue. Change it so an urgent order (spech is true) goes to the front. It must also leave the queue it was given untouched and return a new one."),
        entry="pridej",
        starter=code("""
            function pridej(fronta, zakazka) {
                fronta.push(zakazka.co);
                return fronta;
            }
        """),
        solution=code("""
            function pridej(fronta, zakazka) {
                if (zakazka.spech) {
                    return [zakazka.co, ...fronta];
                }
                return [...fronta, zakazka.co];
            }
        """),
        tests=[show([["meč"], {"co": "štít", "spech": False}], ["meč", "štít"]), show([["meč", "štít"], {"co": "podkova", "spech": True}], ["podkova", "meč", "štít"]),
               changed([["meč"], {"co": "hrot", "spech": False}], [["meč"], {"co": "hrot", "spech": False}]), hide([[], {"co": "klín", "spech": True}], ["klín"], "prázdná fronta")],
        hints=[("Kdo jiný má na frontu pořád odkaz?", "Who else still holds a reference to the queue?"),
               ("Nové pole složíš ze starého pomocí ... a nový prvek vložíš před, nebo za něj.", "Build a new array from the old one with ... and put the new item before or after it.")])

    js.predict("r6_q10", "warden", ("Předpověz: truhla a její kopie", "Predict: the chest and its copy"),
        ("Funkce může přes odkaz měnit obsah objektu, ale přiřazení do parametru na volajícího nedosáhne. Co se vypíše?",
         "A function can change an object's contents through the reference, but assigning to the parameter does not reach the caller. What gets printed?"),
        code("""
            function prehrab(truhla) {
                truhla.zlato = 0;
                truhla = { zlato: 99 };
                return truhla;
            }

            const moje = { zlato: 50 };
            const nova = prehrab(moje);
            console.log(moje.zlato);
            console.log(nova.zlato);

            const dalsi = { ...moje, zlato: 7 };
            console.log(moje.zlato);
            console.log(dalsi.zlato);
        """), "0\n99\n0\n7",
        hints=[("První řádek funkce mění objekt, na který moje ukazuje.", "The first line of the function changes the object moje points at."),
               ("Druhý řádek jen přesměruje parametr na nový objekt, moje zůstává.", "The second line only repoints the parameter at a new object, moje stays.")])

    js.blanks("r6_q11", "forger", ("Doplň: kopie celé dílny", "Fill in: a copy of the whole workshop"),
        ("{ ...dilna } zkopíruje jen první patro, pole nástrojů zůstane sdílené. Doplň obě kopie tak, aby přidání do kopie nezasáhlo původní dílnu.",
         "{ ...dilna } copies only the first level, the tool array stays shared. Fill in both copies so that adding to the copy does not affect the original workshop."),
        entry="zkouska",
        starter=code("""
            function kopiruj(dilna) {
                return { ____dilna, nastroje: [____dilna.nastroje] };
            }

            function zkouska(dilna) {
                const kopie = kopiruj(dilna);
                kopie.nastroje.push("kleště");
                return [dilna.nastroje.length, kopie.nastroje.length];
            }
        """),
        solution=code("""
            function kopiruj(dilna) {
                return { ...dilna, nastroje: [...dilna.nastroje] };
            }

            function zkouska(dilna) {
                const kopie = kopiruj(dilna);
                kopie.nastroje.push("kleště");
                return [dilna.nastroje.length, kopie.nastroje.length];
            }
        """),
        tests=[show([{"jmeno": "Kovárna", "nastroje": ["kladivo"]}], [1, 2]), show([{"jmeno": "Kovárna", "nastroje": []}], [0, 1]), hide([{"jmeno": "Huť", "nastroje": ["a", "b", "c"]}], [3, 4])],
        hints=[("Kopírovat je potřeba i to, co je uvnitř.", "What is inside needs copying too."),
               ("Pole se kopíruje stejnými třemi tečkami jako objekt.", "An array is copied with the same three dots as an object.")])

    js.hack("r6_q12", "warden", ("Cvičný hack: propad", "Practice hack: the sinkhole"),
        ("Vesna pod tebou otevře propad, který zraní tolik, kolik je hluboký. Změň jen řádek s [EDIT], ať kouzlo měří ten druhý, mělký propad.",
         "Vesna opens a sinkhole under you that hurts as much as it is deep. Change only the [EDIT] line so the spell measures the other, shallow one."),
        "propad",
        code("""
            function propad(t, vesna) {
                const hluboky = { hloubka: 15 };
                const melky = { hloubka: 0 };
                const cil = hluboky;   // [EDIT]
                return { hit: true, damage: cil.hloubka, element: Element.EARTH, target: t };
            }
        """),
        code("""
            function propad(t, vesna) {
                const hluboky = { hloubka: 15 };
                const melky = { hloubka: 0 };
                const cil = melky;   // [EDIT]
                return { hit: true, damage: cil.hloubka, element: Element.EARTH, target: t };
            }
        """), points=2,
        hints=[("Na co ukazuje jméno cil?", "What does the name cil point at?"),
               ("Jméno může ukazovat na kterýkoli objekt, i na ten druhý.", "A name can point at any object, including the other one.")])

    # ---- malé úlohy polních úkolů

    js.field(6, ("Vrať jméno hráče, a když chybí, text host.", "Return the player's name, or host when it is missing."),
        entry="jmeno",
        starter='function jmeno(hrac) {\n    return hrac.jmeno;\n}\n',
        solution='function jmeno(hrac) {\n    return hrac?.jmeno ?? "host";\n}\n',
        tests=[show([{"jmeno": "Ada"}], "Ada"), show([None], "host"), hide([{}], "host")])
    js.field(6, ("Vrať nový objekt se všemi vlastnostmi a body zvýšenými o 1.", "Return a new object with all properties and body raised by 1."),
        entry="pridejBod",
        starter="function pridejBod(hrac) {\n    return { body: hrac.body + 1 };\n}\n",
        solution="function pridejBod(hrac) {\n    return { ...hrac, body: hrac.body + 1 };\n}\n",
        tests=[show([{"jmeno": "Ada", "body": 2}], {"jmeno": "Ada", "body": 3}), show([{"jmeno": "Orm", "body": 0}], {"jmeno": "Orm", "body": 1}), hide([{"body": 9, "tym": "A"}], {"body": 10, "tym": "A"})])
    js.field(6, ("Vrať množství, a když není uvedeno, jedna. Nula platí.", "Return the amount, or one when not stated. Zero is valid."),
        entry="mnozstvi",
        starter="function mnozstvi(polozka) {\n    return polozka.pocet || 1;\n}\n",
        solution="function mnozstvi(polozka) {\n    return polozka.pocet ?? 1;\n}\n",
        tests=[show([{"pocet": 3}], 3), show([{"pocet": 0}], 0), hide([{}], 1)])
    js.field(6, ("Vrať nové pole s přidaným prvkem, původní neměň.", "Return a new array with the item added, keep the original unchanged."),
        entry="pridat",
        starter="function pridat(seznam, prvek) {\n    seznam.push(prvek);\n    return seznam;\n}\n",
        solution="function pridat(seznam, prvek) {\n    return [...seznam, prvek];\n}\n",
        tests=[show([["a"], "b"], ["a", "b"]), changed([["a"], "b"], [["a"], "b"]), hide([[], 1], [1])])
    js.field(6, ("Přičti k zásobám množství přímo do objektu.", "Add the amount directly into the store object."),
        entry="dopln",
        starter="function dopln(sklad, kolik) {\n    let zasoba = sklad.zasoba;\n    zasoba += kolik;\n}\n",
        solution="function dopln(sklad, kolik) {\n    sklad.zasoba += kolik;\n}\n",
        tests=[changed([{"zasoba": 2}, 3], [{"zasoba": 5}, 3]), changed([{"zasoba": 0}, 1], [{"zasoba": 1}, 1]), changed([{"zasoba": 4}, 0], [{"zasoba": 4}, 0], False)])
    js.field(6, ("Vrať true, jen když hodnota je null nebo undefined.", "Return true only when the value is null or undefined."),
        entry="jePrazdna",
        starter="function jePrazdna(x) {\n    return !x;\n}\n",
        solution="function jePrazdna(x) {\n    return x == null;\n}\n",
        tests=[show([None], True), show([0], False), hide([""], False)])
