"""JavaScript, oblast 7: Citadela Tříd. Objekty, class, this, extends a metody."""
from kit import code, hide, show


def fill(js):
    js.demo("r7_d1", "castellan", ("Ukázka: erb jako třída", "Demo: a coat of arms as a class"),
        ("Ilsa ti ukáže třídu. constructor připraví nový objekt, this je ten objekt, se kterým se právě pracuje. new vytváří další. Spusť ukázku a zkus přidat třetí erb.",
         "Ilsa shows you a class. The constructor sets up a new object and this is the object being worked with. new makes another one. Run the demo and try adding a third crest."),
        code("""
            class Erb {
                constructor(barva) {
                    this.barva = barva;
                    this.vyveseno = 0;
                }

                vyves() {
                    this.vyveseno++;
                    return `${this.barva} erb visí ${this.vyveseno}x`;
                }
            }

            const modry = new Erb("modrý");
            const rudy = new Erb("rudý");
            console.log(modry.vyves());
            console.log(modry.vyves());
            console.log(rudy.vyves());
        """))

    js.predict("r7_q01", "herald", ("Předpověz: dva hřebci", "Predict: two stallions"),
        ("Hlasatel zapisuje koně. b je jen druhé jméno téhož koně, c je nový kůň stejného jména. Co se vypíše?",
         "The herald records horses. b is just another name for the same horse, c is a new horse with the same name. What gets printed?"),
        code("""
            class Kun {
                constructor(jmeno) {
                    this.jmeno = jmeno;
                    this.skoky = 0;
                }

                skoc() {
                    this.skoky++;
                }
            }

            const a = new Kun("Blesk");
            const b = a;
            const c = new Kun("Blesk");
            a.skoc();
            b.skoc();

            console.log(a.skoky);
            console.log(c.skoky);
            console.log(a === b);
            console.log(a === c);
        """), "2\n0\ntrue\nfalse",
        hints=[("Kolik koní vzniklo slovem new?", "How many horses were made with new?"),
               ("Jeden objekt může mít dvě jména. Stejný obsah z něj jiný objekt neudělá.", "One object can have two names. Equal contents do not make two objects the same.")])

    js.write("r7_q02", "castellan", ("Napiš: hradní spíž", "Write: the castle pantry"),
        ("Kastelánka rozdává porce ze spíže. Metoda vydej dostane požadovaný počet a vydá nejvýš tolik, kolik v zásobě je. Zásobu sníží a vrátí, kolik vydala.",
         "The castellan hands out portions from the pantry. The method vydej gets the requested number and gives at most as many as are in stock. It lowers the stock and returns how many it gave."),
        entry="den",
        starter=code("""
            class Spiz {
                constructor(zasoby) {
                    this.zasoby = zasoby;
                }

                vydej(porce) {
                    return 0;
                }
            }

            function den(zasoby, porce) {
                const spiz = new Spiz(zasoby);
                const vydano = spiz.vydej(porce);
                return [vydano, spiz.zasoby];
            }
        """),
        solution=code("""
            class Spiz {
                constructor(zasoby) {
                    this.zasoby = zasoby;
                }

                vydej(porce) {
                    const vydano = porce > this.zasoby ? this.zasoby : porce;
                    this.zasoby -= vydano;
                    return vydano;
                }
            }

            function den(zasoby, porce) {
                const spiz = new Spiz(zasoby);
                const vydano = spiz.vydej(porce);
                return [vydano, spiz.zasoby];
            }
        """),
        tests=[show([10, 4], [4, 6]), show([3, 5], [3, 0]), hide([0, 2], [0, 0], "prázdná spíž"), hide([7, 7], [7, 0], "přesně všechno"), hide([5, 0], [0, 5])],
        hints=[("Nejdřív rozhodni, kolik se opravdu vydá, teprve pak odečítej.", "First decide how much really goes out, only then subtract."),
               ("Uvnitř metody se k zásobě dostaneš přes this.", "Inside a method you reach the stock through this.")])

    js.fix("r7_q03", "scholar", ("Oprav: svitek bez stran", "Fix: a scroll with no pages"),
        ("Učenec zakládá svitky a počítá listy: dvě strany na list. Funkce ale vrací NaN, jako by svitek žádné strany neměl. Oprav konstruktor.",
         "The scholar files scrolls and counts leaves: two pages per leaf. The function returns NaN as though the scroll had no pages. Fix the constructor."),
        entry="listy",
        starter=code("""
            class Svitek {
                constructor(strany) {
                    strany = strany;
                }

                listu() {
                    return this.strany / 2;
                }
            }

            function listy(strany) {
                return new Svitek(strany).listu();
            }
        """),
        solution=code("""
            class Svitek {
                constructor(strany) {
                    this.strany = strany;
                }

                listu() {
                    return this.strany / 2;
                }
            }

            function listy(strany) {
                return new Svitek(strany).listu();
            }
        """),
        tests=[show([10], 5), show([8], 4), hide([0], 0, "prázdný svitek"), hide([7], 3.5)],
        hints=[("Kam konstruktor uložil parametr strany?", "Where did the constructor store the parameter strany?"),
               ("Vlastnost objektu vznikne jen zápisem this.jméno. Bez this je to jen parametr sám pro sebe.", "A property of an object is created only with this.name. Without this it is just the parameter assigned to itself.")])

    js.blanks("r7_q04", "squire", ("Doplň: štít panoše", "Fill in: the squire's shield"),
        ("Panoš testuje štít. Každá rána ubere z odolnosti. Metoda zasah po jedné ráně vrátí, zda odolnost zůstala nad nulou. Funkce vydrzi vrátí jediný výsledek za celou sérii: false, pokud štít některou ránu nevydrží, jinak true. Doplň chybějící místa.",
         "The squire tests a shield. Each blow reduces its durability. The zasah method returns whether durability is still above zero after a blow. The vydrzi function returns one result for the whole series: false if the shield fails on any blow, otherwise true. Fill in the blanks."),
        entry="vydrzi",
        starter=code("""
            class Stit {
                constructor(odolnost) {
                    ____.odolnost = odolnost;
                }

                zasah(rana) {
                    this.odolnost ____ rana;
                    return this.odolnost > 0;
                }
            }

            function vydrzi(odolnost, rany) {
                const stit = new Stit(odolnost);
                for (const rana of rany) {
                    if (!stit.zasah(rana)) {
                        return false;
                    }
                }
                return true;
            }
        """),
        solution=code("""
            class Stit {
                constructor(odolnost) {
                    this.odolnost = odolnost;
                }

                zasah(rana) {
                    this.odolnost -= rana;
                    return this.odolnost > 0;
                }
            }

            function vydrzi(odolnost, rany) {
                const stit = new Stit(odolnost);
                for (const rana of rany) {
                    if (!stit.zasah(rana)) {
                        return false;
                    }
                }
                return true;
            }
        """),
        tests=[show([10, [3, 4]], True), show([5, [5]], False), hide([1, []], True, "žádná rána"), hide([7, [6, 1]], False), hide([8, [3, 4]], True)],
        hints=[("Jak se uvnitř třídy říká vlastnímu objektu?", "What does a class call its own object?"),
               ("Operátor s = za znaménkem mění hodnotu proměnné.", "An operator with = after the sign changes a variable's value.")])

    js.predict("r7_q05", "squire", ("Předpověz: panošův měšec", "Predict: the squire's purse"),
        ("Vlastnost se dá zapsat přímo do třídy, bez konstruktoru. Metoda, která vrací this, jde volat za sebou. Co se vypíše?",
         "A property can be written straight into the class, without a constructor. A method that returns this can be chained. What gets printed?"),
        code("""
            class Mesec {
                zlato = 10;

                utrat(kolik) {
                    this.zlato -= kolik;
                    return this;
                }
            }

            const panos = new Mesec();
            panos.utrat(3).utrat(2);
            console.log(panos.zlato);

            const jiny = new Mesec();
            console.log(jiny.utrat(10).zlato);
            console.log(panos.zlato);
        """), "5\n0\n5",
        hints=[("Kolik měšců vzniklo a komu patří každé utrat?", "How many purses were made and whose is each utrat?"),
               ("Každý objekt má vlastní zlato.", "Every object has its own gold.")])

    js.write("r7_q06", "armorer", ("Napiš: výdejna zbrojnice", "Write: the armoury counter"),
        ("Zbrojnice má daný počet mečů. Povel pujcit jeden vydá, vratit jeden přijme. Počet nikdy nesmí klesnout pod nulu ani přesáhnout začátek. Povel, který nejde splnit, zbrojmistr odmítne a udělá čárku do paměti: pamet je objekt, který přežívá mezi povely. Dopiš metodu povel(co, pamet) a počítej v pamet.odmitnuto. Hotová funkce sklad vrátí [zbylé meče, počet odmítnutí].",
         "The armoury holds a given number of swords. The command pujcit lends one, vratit takes one back. The count must never drop below zero or rise above the start. The armourer refuses a command that cannot be done and makes a mark in memory: pamet is an object that survives between commands. Complete the method povel(co, pamet) and count in pamet.odmitnuto. The supplied function sklad returns [swords left, number of refusals]."),
        entry="sklad",
        starter=code("""
            class Zbrojnice {
                constructor(mecu) {
                    this.mecu = mecu;
                    this.kapacita = mecu;
                }

                povel(co, pamet) {
                }
            }

            function sklad(mecu, povely) {
                const zbrojnice = new Zbrojnice(mecu);
                const pamet = {};
                for (const co of povely) {
                    zbrojnice.povel(co, pamet);
                }
                return [zbrojnice.mecu, pamet.odmitnuto ?? 0];
            }
        """),
        solution=code("""
            class Zbrojnice {
                constructor(mecu) {
                    this.mecu = mecu;
                    this.kapacita = mecu;
                }

                povel(co, pamet) {
                    if (co === "pujcit" && this.mecu > 0) {
                        this.mecu--;
                    } else if (co === "vratit" && this.mecu < this.kapacita) {
                        this.mecu++;
                    } else {
                        pamet.odmitnuto = (pamet.odmitnuto ?? 0) + 1;
                    }
                }
            }

            function sklad(mecu, povely) {
                const zbrojnice = new Zbrojnice(mecu);
                const pamet = {};
                for (const co of povely) {
                    zbrojnice.povel(co, pamet);
                }
                return [zbrojnice.mecu, pamet.odmitnuto ?? 0];
            }
        """),
        tests=[show([3, ["pujcit", "pujcit"]], [1, 0]), show([3, ["vratit"]], [3, 1]), hide([1, ["pujcit", "pujcit", "vratit"]], [1, 1], "došly meče"),
               hide([0, ["pujcit", "pujcit"]], [0, 2], "prázdná zbrojnice"), hide([2, []], [2, 0], "žádné povely")],
        hints=[("Nejdřív rozhodni, kdy povel splnit jde. Všechno ostatní je odmítnutí.", "First decide when the command can be done. Everything else is a refusal."),
               ("Nezaložený klíč je undefined, proto přičítej od (pamet.odmitnuto ?? 0).", "A missing key is undefined, so add to (pamet.odmitnuto ?? 0).")])

    js.predict("r7_q07", "armorer", ("Předpověz: meč a palcát", "Predict: sword and mace"),
        ("Palcat dědí z Zbran (extends), takže umí všechno, co předek. Metodu utok si ale přepsal. instanceof se ptá, jestli objekt vznikl z dané třídy. Konstruktor potomka musí zavolat super(…), než sáhne na this. Co se vypíše?",
         "Palcat extends Zbran, so it can do everything its parent can. But it overrides the utok method. instanceof asks whether an object comes from a class. A subclass constructor must call super(…) before accessing this. What gets printed?"),
        code("""
            class Zbran {
                utok() {
                    return 2;
                }

                popis() {
                    return `síla ${this.utok()}`;
                }
            }

            class Palcat extends Zbran {
                utok() {
                    return 6;
                }
            }

            console.log(new Zbran().popis());
            console.log(new Palcat().popis());
            console.log(new Palcat() instanceof Zbran);
        """), "síla 2\nsíla 6\ntrue",
        hints=[("Kdo volá utok, když popis zdědil Palcat?", "Which utok is called when popis is inherited by Palcat?"),
               ("this.utok() hledá metodu podle skutečného objektu, ne podle třídy, kde stojí popis.", "this.utok() looks up the method on the actual object, not the class where popis is written.")])

    js.fix("r7_q08", "herald", ("Oprav: jezdec bez koně", "Fix: a rider without a horse"),
        ("Hlasatel ohlašuje jezdce turnaje. Jezdec dědí z Bojovnik, ale po přidání koně spadne s chybou. Přečti si ji a doplň, co chybí.",
         "The herald announces riders at the tourney. Jezdec extends Bojovnik, but with the horse added it crashes. Read the error and add what is missing."),
        entry="ohlas",
        starter=code("""
            class Bojovnik {
                constructor(jmeno) {
                    this.jmeno = jmeno;
                }
            }

            class Jezdec extends Bojovnik {
                constructor(jmeno, kun) {
                    this.kun = kun;
                }

                ohlaseni() {
                    return `${this.jmeno} na koni ${this.kun}`;
                }
            }

            function ohlas(jmeno, kun) {
                return new Jezdec(jmeno, kun).ohlaseni();
            }
        """),
        solution=code("""
            class Bojovnik {
                constructor(jmeno) {
                    this.jmeno = jmeno;
                }
            }

            class Jezdec extends Bojovnik {
                constructor(jmeno, kun) {
                    super(jmeno);
                    this.kun = kun;
                }

                ohlaseni() {
                    return `${this.jmeno} na koni ${this.kun}`;
                }
            }

            function ohlas(jmeno, kun) {
                return new Jezdec(jmeno, kun).ohlaseni();
            }
        """),
        tests=[show(["Anna", "Blesk"], "Anna na koni Blesk"), show(["Bořek", "Mrak"], "Bořek na koni Mrak"), hide(["Ctirad", "Hvězda"], "Ctirad na koni Hvězda")],
        hints=[("Co musí potomek udělat dřív, než smí použít this?", "What must a child do before it may use this?"),
               ("Konstruktor předka se v potomkovi volá přes super.", "The parent's constructor is called in the child through super.")])

    js.write("r7_q09", "scholar", ("Napiš: kouzlo Led", "Write: the Ice spell"),
        ("Učenec má třídu Kouzlo s metodou popis, ta se ptá na jmeno() a sila(). Napiš třídu Led, která z ní dědí: jmeno vrátí Led a sila je trojnásobek úrovně a k tomu 1.",
         "The scholar has a class Kouzlo whose method popis asks for jmeno() and sila(). Write a class Led that extends it: jmeno returns Led and sila is three times the level plus 1."),
        entry="zkus",
        starter=code("""
            class Kouzlo {
                constructor(uroven) {
                    this.uroven = uroven;
                }

                popis() {
                    return `${this.jmeno()}: ${this.sila()}`;
                }
            }

            function zkus(uroven) {
                return new Led(uroven).popis();
            }
        """),
        solution=code("""
            class Kouzlo {
                constructor(uroven) {
                    this.uroven = uroven;
                }

                popis() {
                    return `${this.jmeno()}: ${this.sila()}`;
                }
            }

            class Led extends Kouzlo {
                jmeno() {
                    return "Led";
                }

                sila() {
                    return this.uroven * 3 + 1;
                }
            }

            function zkus(uroven) {
                return new Led(uroven).popis();
            }
        """),
        tests=[show([2], "Led: 7"), show([5], "Led: 16"), hide([0], "Led: 1", "nultá úroveň"), hide([10], "Led: 31")],
        hints=[("Potomek nepotřebuje konstruktor, když nic nového nepřidává.", "A child needs no constructor when it adds nothing new."),
               ("Metody jmeno a sila jen doplní to, na co se popis ptá.", "The methods jmeno and sila only supply what popis asks for.")])

    js.parsons("r7_q10", "armorer", ("Seřaď: pokladnička na vklady", "Put in order: the deposit box"),
        ("Zbrojíř ukládá peníze do truhly jen metodou vloz. Sestav třídu a funkci, která do ní vloží všechny vklady a vrátí celkový zůstatek. Dva řádky jsou navíc.",
         "The armorer puts money into the chest only through the method vloz. Build the class and a function that deposits everything and returns the balance. Two lines are extra."),
        entry="usetreno",
        lines=["class Truhla {", "    constructor() {", "        this.zlato = 0;", "    }", "    vloz(kolik) {", "        this.zlato += kolik;", "    }", "}",
               "function usetreno(vklady) {", "    const truhla = new Truhla();", "    for (const vklad of vklady) {", "        truhla.vloz(vklad);", "    }",
               "    return truhla.zlato;", "}"],
        distractors=["        zlato += kolik;", "    const truhla = Truhla();"],
        tests=[show([[1, 2, 3]], 6), show([[10]], 10), hide([[]], 0, "žádný vklad"), hide([[5, 0, 5]], 10)],
        hints=[("Třída se dá postavit jen se slovem new.", "A class is instantiated only with the word new."),
               ("Vlastnost objektu píšeš vždy s this.", "An object's property is always written with this.")])

    js.predict("r7_familiar", "scholar", ("Sova, která si všechno píše", "The owl that writes everything down"),
        ("Sova si pamatuje, co viděla, i mezi voláními. Každý objekt má vlastní paměť. Co se vypíše?",
         "The owl remembers what she has seen between calls. Every object has a memory of its own. What gets printed?"),
        code("""
            class Sova {
                pamet = [];

                uvid(co) {
                    this.pamet.push(co);
                    console.log(`${this.pamet.length}: ${co}`);
                }
            }

            const sova = new Sova();
            const druha = new Sova();
            sova.uvid("vlk");
            sova.uvid("kanec");
            druha.uvid("liška");
            sova.uvid("vlk");
            console.log(sova.pamet.includes("liška"));
        """), "1: vlk\n2: kanec\n1: liška\n3: vlk\nfalse",
        hints=[("Čí paměť roste, když volá druha?", "Whose memory grows when druha is called?"),
               ("Pole v objektu zůstává i po skončení metody.", "An array inside an object stays even after the method ends.")])

    js.modify("r7_q11", "herald", ("Uprav: zlatý lem praporu", "Modify: a gold trim on the banner"),
        ("Funkce vyves vrací popis praporu. Uprav ji: když je zlaty true, použij potomka ZlatyPrapor, jehož popis je ten obyčejný a za ním se zlatým lemem. Popis předka zavolej přes super.",
         "The function vyves returns the banner description. Change it: when zlaty is true, use a child ZlatyPrapor whose description is the ordinary one followed by se zlatým lemem. Call the parent's description through super."),
        entry="vyves",
        starter=code("""
            class Prapor {
                constructor(barva) {
                    this.barva = barva;
                }

                popis() {
                    return `${this.barva} prapor`;
                }
            }

            function vyves(barva, zlaty) {
                return new Prapor(barva).popis();
            }
        """),
        solution=code("""
            class Prapor {
                constructor(barva) {
                    this.barva = barva;
                }

                popis() {
                    return `${this.barva} prapor`;
                }
            }

            class ZlatyPrapor extends Prapor {
                popis() {
                    return `${super.popis()} se zlatým lemem`;
                }
            }

            function vyves(barva, zlaty) {
                const prapor = zlaty ? new ZlatyPrapor(barva) : new Prapor(barva);
                return prapor.popis();
            }
        """),
        uses=[{"pattern": r"super\s*\.\s*popis\s*\(", "text_cs": "Popis předka zavolej přes super.", "text_en": "Call the parent's description through super."}],
        tests=[show(["Rudý", False], "Rudý prapor"), show(["Modrý", True], "Modrý prapor se zlatým lemem"), hide(["Bílý", True], "Bílý prapor se zlatým lemem"), hide(["", False], " prapor", "bez barvy")],
        hints=[("Nová třída zdědí konstruktor i barvu, přepsat stačí popis.", "The new class inherits the constructor and colour, only popis needs overriding."),
               ("super.popis() vrátí text, který by vypsal předek.", "super.popis() returns the text the parent would give.")])

    js.hack("r7_q12", "castellan", ("Cvičný hack: výpad kopím", "Practice hack: the spear lunge"),
        ("Ilsa útočí kopím. Změň jen řádek s [EDIT], aby v ruce držela obyčejný klacek, který nezraní.",
         "Ilsa lunges with a spear. Change only the [EDIT] line so she holds a plain stick that does no harm."),
        "vypad",
        code("""
            class Klacek {
                utok() {
                    return 0;
                }
            }

            class Kopi extends Klacek {
                utok() {
                    return 12;
                }
            }

            function vypad(t, ilsa) {
                const vRuce = new Kopi();   // [EDIT]
                return { hit: true, damage: vRuce.utok(), element: Element.ARCANE, target: t };
            }
        """),
        code("""
            class Klacek {
                utok() {
                    return 0;
                }
            }

            class Kopi extends Klacek {
                utok() {
                    return 12;
                }
            }

            function vypad(t, ilsa) {
                const vRuce = new Klacek();   // [EDIT]
                return { hit: true, damage: vRuce.utok(), element: Element.ARCANE, target: t };
            }
        """), points=1,
        hints=[("Která třída vrací z útoku nulu?", "Which class returns zero from its attack?"),
               ("Rozhoduje, z jaké třídy objekt vznikl přes new.", "What matters is which class the object was made from with new.")])

    # ---- malé úlohy polních úkolů

    js.field(7, ("Kruh si má zapamatovat poloměr, plocha se počítá jako 3 * r * r.", "The circle must remember its radius, the area is 3 * r * r."),
        entry="plochaKruhu",
        starter="class Kruh {\n    constructor(r) {\n        r = r;\n    }\n    plocha() {\n        return 3 * this.r * this.r;\n    }\n}\nfunction plochaKruhu(r) {\n    return new Kruh(r).plocha();\n}\n",
        solution="class Kruh {\n    constructor(r) {\n        this.r = r;\n    }\n    plocha() {\n        return 3 * this.r * this.r;\n    }\n}\nfunction plochaKruhu(r) {\n    return new Kruh(r).plocha();\n}\n",
        tests=[show([2], 12), show([1], 3), hide([0], 0)])
    js.field(7, ("Počítadlo má po třech klepnutích vrátit 3.", "The counter must return 3 after three taps."),
        entry="klepni",
        starter="class Pocitadlo {\n    n = 0;\n    klepni() {\n        this.n + 1;\n        return this.n;\n    }\n}\nfunction klepni(kolikrat) {\n    const p = new Pocitadlo();\n    let posledni = 0;\n    for (let i = 0; i < kolikrat; i++) {\n        posledni = p.klepni();\n    }\n    return posledni;\n}\n",
        solution="class Pocitadlo {\n    n = 0;\n    klepni() {\n        this.n += 1;\n        return this.n;\n    }\n}\nfunction klepni(kolikrat) {\n    const p = new Pocitadlo();\n    let posledni = 0;\n    for (let i = 0; i < kolikrat; i++) {\n        posledni = p.klepni();\n    }\n    return posledni;\n}\n",
        tests=[show([3], 3), show([1], 1), hide([0], 0)])
    js.field(7, ("Vytvoř objekt třídy a vrať jeho součet stran.", "Create an object of the class and return the sum of its sides."),
        entry="obvod",
        starter="class Obdelnik {\n    constructor(a, b) {\n        this.a = a;\n        this.b = b;\n    }\n    obvod() {\n        return 2 * (this.a + this.b);\n    }\n}\nfunction obvod(a, b) {\n    return Obdelnik(a, b).obvod();\n}\n",
        solution="class Obdelnik {\n    constructor(a, b) {\n        this.a = a;\n        this.b = b;\n    }\n    obvod() {\n        return 2 * (this.a + this.b);\n    }\n}\nfunction obvod(a, b) {\n    return new Obdelnik(a, b).obvod();\n}\n",
        tests=[show([2, 3], 10), show([1, 1], 4), hide([0, 5], 10)])
    js.field(7, ("Metoda vrací jméno objektu. Doplň, aby nevrátila chybu.", "The method returns the object's name. Make it work without an error."),
        entry="jmenuj",
        starter="class Pes {\n    constructor(jmeno) {\n        this.jmeno = jmeno;\n    }\n    ozvi() {\n        return `Haf, jsem ${jmeno}.`;\n    }\n}\nfunction jmenuj(j) {\n    return new Pes(j).ozvi();\n}\n",
        solution="class Pes {\n    constructor(jmeno) {\n        this.jmeno = jmeno;\n    }\n    ozvi() {\n        return `Haf, jsem ${this.jmeno}.`;\n    }\n}\nfunction jmenuj(j) {\n    return new Pes(j).ozvi();\n}\n",
        tests=[show(["Rex"], "Haf, jsem Rex."), show(["Azor"], "Haf, jsem Azor."), hide(["Ben"], "Haf, jsem Ben.")])
    js.field(7, ("Potomek má zvuk mňau, ne ten od předka.", "The child's sound should be mňau, not the parent's."),
        entry="zvuk",
        starter='class Zvire {\n    zvuk() {\n        return "...";\n    }\n}\nclass Kocka extends Zvire {\n    hlas() {\n        return "mňau";\n    }\n}\nfunction zvuk(kocka) {\n    return kocka ? new Kocka().zvuk() : new Zvire().zvuk();\n}\n',
        solution='class Zvire {\n    zvuk() {\n        return "...";\n    }\n}\nclass Kocka extends Zvire {\n    zvuk() {\n        return "mňau";\n    }\n}\nfunction zvuk(kocka) {\n    return kocka ? new Kocka().zvuk() : new Zvire().zvuk();\n}\n',
        tests=[show([True], "mňau"), show([False], "..."), hide([True], "mňau")])
    js.field(7, ("Po vložení musí zůstatek zůstat v objektu.", "After depositing, the balance must stay in the object."),
        entry="zustatek",
        starter="class Ucet {\n    saldo = 0;\n    vloz(k) {\n        let saldo = this.saldo + k;\n    }\n}\nfunction zustatek(a, b) {\n    const u = new Ucet();\n    u.vloz(a);\n    u.vloz(b);\n    return u.saldo;\n}\n",
        solution="class Ucet {\n    saldo = 0;\n    vloz(k) {\n        this.saldo += k;\n    }\n}\nfunction zustatek(a, b) {\n    const u = new Ucet();\n    u.vloz(a);\n    u.vloz(b);\n    return u.saldo;\n}\n",
        tests=[show([5, 6], 11), show([1, 0], 1), hide([0, 0], 0)])
