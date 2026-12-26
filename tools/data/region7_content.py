"""Region 7 – Citadela Tříd (M8): questy, Kodex, dialogy a kouzla bosse Rytíře Dědičnosti.

Volá ho tools/data/region1_content.py. Pojmy: struct a class, konstruktory a destruktory, zapouzdření (private, const
metody), dědičnost, virtual/override/abstraktní třídy, pravidlo 0/3/5, přetěžování operátorů. DESIGN_QUESTS_SPELLS §7.
Testy volají obyčejné funkce s čísly; třídy se vytvářejí uvnitř obalové funkce.
"""
from __future__ import annotations


def build(quest, tr) -> dict:
    p7 = {"phase": 7, "region": 7}

    def q7(d: dict, *rest):
        return quest({**p7, **d}, *rest)

    sova = """class Sova : public Familiar {
    int volani = 0;
public:
    void update(World& world) override {
        ++volani;
        if (volani % 4 != 0) return;
        Enemy* cil = world.nearestEnemy();
        if (cil != nullptr)
            shoot(Element::Arcane, cil->pos() - pos(), 5);
    }
};

void cast(Mage& me, World& world) {
    world.summon(new Sova());
}
"""

    demo = ("class Rytir {\npublic:\n    Rytir(std::string jmeno, int sila) : jmeno(jmeno), sila(sila) {}   // konstruktor\n"
            "    int utok() const {          // metoda; const = nemění rytíře\n        return sila * 2;\n    }\nprivate:                        // zvenku nepřístupné\n"
            "    std::string jmeno;\n    int sila;\n};\n\nvoid ukazka() {\n    Rytir bors(\"Bors\", 7);     // objekt třídy Rytir\n    Rytir gawain(\"Gawain\", 4);\n"
            "    print(bors.utok());\n    print(gawain.utok());\n}\n")

    stit_starter = ("class Stit {\npublic:\n    Stit(int odolnost) : odolnost(odolnost) {}\n    int pohlt(int uder) const {\n"
                    "        // vrať, kolik úderu projde štítem (nikdy méně než 0)\n        return uder;\n    }\nprivate:\n    int odolnost;\n};\n\n"
                    "int zasah(int odolnost, int uder) {\n    Stit s(odolnost);\n    return s.pohlt(uder);\n}\n")
    stit_solution = stit_starter.replace("        // vrať, kolik úderu projde štítem (nikdy méně než 0)\n        return uder;\n",
                                         "        // vrať, kolik úderu projde štítem (nikdy méně než 0)\n        if (uder < odolnost) return 0;\n        return uder - odolnost;\n")
    mesec_starter = ("class Mesec {\npublic:\n    Mesec(int zlato) : zlato(zlato) {}\n    bool zaplat(int cena) {\n"
                     "        // když je zlata dost, odečti cenu a vrať true; jinak nic neměň a vrať false\n        return false;\n    }\n"
                     "    int zbyva() const {\n        return zlato;\n    }\nprivate:\n    int zlato;\n};\n\n"
                     "int nakup(int zlato, int cena1, int cena2) {\n    Mesec m(zlato);\n    m.zaplat(cena1);\n    m.zaplat(cena2);\n    return m.zbyva();\n}\n")
    mesec_solution = mesec_starter.replace("        return false;\n    }\n    int zbyva",
                                           "        if (cena > zlato) return false;\n        zlato -= cena;\n        return true;\n    }\n    int zbyva")
    kouzla_starter = ("class Kouzlo {\npublic:\n    virtual int sila() const = 0;     // čistě virtuální – Kouzlo je abstraktní\n    virtual ~Kouzlo() = default;\n};\n\n"
                      "class Ohen : public Kouzlo {\npublic:\n    Ohen(int uroven) : uroven(uroven) {}\n    int sila() const override { return uroven * 3; }\nprivate:\n    int uroven;\n};\n\n"
                      "// sem napiš třídu Led: dědí z Kouzlo, konstruktor dostane úroveň, sila() vrací uroven + 5\n\n"
                      "int souboj(int uroven) {\n    Ohen o(uroven);\n    Led l(uroven);\n    const Kouzlo& a = o;\n    const Kouzlo& b = l;\n    return a.sila() * 10 + b.sila();\n}\n")
    kouzla_solution = kouzla_starter.replace("// sem napiš třídu Led: dědí z Kouzlo, konstruktor dostane úroveň, sila() vrací uroven + 5\n",
                                             "class Led : public Kouzlo {\npublic:\n    Led(int uroven) : uroven(uroven) {}\n    int sila() const override { return uroven + 5; }\nprivate:\n    int uroven;\n};\n")
    prapor_starter = ("class Prapor {\npublic:\n    Prapor(int barva) : barva(new int(barva)) {}\n    ~Prapor() { delete barva; }\n"
                      "    int odstin() const { return *barva; }\nprivate:\n    int* barva;\n};\n\n"
                      "int vlajky(int barva) {\n    Prapor p(barva);\n    Prapor kopie = p;      // kopie praporu pro druhou věž\n    return p.odstin() + kopie.odstin();\n}\n")
    prapor_solution = ("class Prapor {\npublic:\n    Prapor(int barva) : barva(barva) {}\n"
                       "    int odstin() const { return barva; }\nprivate:\n    int barva;\n};\n\n"
                       "int vlajky(int barva) {\n    Prapor p(barva);\n    Prapor kopie = p;      // kopie praporu pro druhou věž\n    return p.odstin() + kopie.odstin();\n}\n")

    quests = [
        q7({
            "id": "r7_main", "type": "talk", "giver": "castellan", "main": True,
            "requires": ["r7_q01", "r7_q02", "r7_q03", "r7_q04", "r7_q05", "r7_q06", "r7_q07", "r7_q08", "r7_q09", "r7_q10", "r7_q11"],
            "rewards": {"xp": 180, "gold": 90, "unlocks": ["codex:rule_of_five"]},
        }, ("Turnaj v Citadele", "The Citadel Tournament"),
            ("Kastelánka Ilsa vede Citadelu Tříd, kde si každý rytíř staví svůj vlastní typ. V trůnním sále čeká Rytíř Dědičnosti – zdědil všechna kouzla svých předků a každé po svém přepsal. Nauč se stavět třídy a pomoz obyvatelům hradu.",
             "Castellan Ilsa runs the Citadel of Classes, where every knight builds a type of their own. In the throne hall waits the Knight of Inheritance – he inherited all his ancestors' spells and overrode each one. Learn to build classes and help the castle folk."),
            []),
        # ---------------------------------------------------------------- Kastelánka: třídy
        q7({
            "id": "r7_d1", "type": "demo", "giver": "castellan", "concepts": ["classes"],
            "entry": "ukazka", "starter_code": demo,
            "tests": [], "rewards": {"xp": 15, "unlocks": ["codex:classes"]}, "stars": {}, "solution": demo,
        }, ("Ukázka: třída Rytíř", "Demo: the Knight class"),
            ("Ilsa ti ukáže třídu – vlastní typ, který spojí data (jméno, síla) a chování (útok). Spusť ukázku a sleduj dva různé objekty téže třídy.",
             "Ilsa shows a class – your own type joining data (name, strength) and behaviour (attack). Run the demo and watch two objects of one class."),
            []),
        q7({
            "id": "r7_q01", "type": "predict_output", "giver": "castellan", "concepts": ["classes"],
            "code": "struct Kun {\n    int rychlost;\n    int vytrvalost;\n};\n\nvoid hadej() {\n    Kun hneda{5, 3};\n    Kun vranik = hneda;\n    vranik.rychlost = 9;\n    print(hneda.rychlost);\n    print(vranik.rychlost + vranik.vytrvalost);\n}\n",
            "entry": "hadej", "choices": ["5\n12", "9\n12", "5\n8", "9\n8"],
            "tests": [{"args": [], "expect_output": "5\n12\n", "visible": True}],
            "rewards": {"xp": 30, "gold": 10},
            "prerequisites": ["r7_d1"], "solution": "5\n12",
        }, ("Předpověz: dva koně", "Predict: two horses"),
            ("Ve stájích stojí hnědka. Vraník je její kopie – a pak mu podkovář zrychlí krok. Co se vypíše?",
             "The bay mare stands in the stable. The black horse is her copy – then the farrier speeds him up. What is printed?"),
            [("Kodex: Třídy a objekty.", "Codex: Classes and objects."),
             ("Kun vranik = hneda; vytvoří samostatnou kopii.", "Kun vranik = hneda; makes an independent copy."),
             ("Změna vranika hnědku nezmění.", "Changing the black horse doesn't change the mare.")]),
        # ---------------------------------------------------------------- Panoš: metody a konstruktory
        q7({
            "id": "r7_q02", "type": "write_function", "giver": "squire", "concepts": ["classes"],
            "signature": "int zasah(int odolnost, int uder)", "entry": "zasah",
            "starter_code": stit_starter,
            "constraints": {"max_steps": 300},
            "tests": [
                {"args": [3, 10], "expect": 7, "visible": True},
                {"args": [5, 2], "expect": 0, "visible": True},
                {"args": [0, 4], "expect": 4, "visible": False, "category": "štít bez odolnosti"},
                {"args": [6, 6], "expect": 0, "visible": False, "category": "úder stejně silný jako štít"},
            ],
            "rewards": {"xp": 45, "gold": 20},
            "stars": {"statements_le": 6, "no_hints": True, "first_try": True},
            "prerequisites": ["r7_q01"],
            "solution": stit_solution,
        }, ("Napiš: metoda štítu", "Write: the shield's method"),
            ("Panoš leští štít. Dopiš metodu pohlt: štít pohltí tolik úderu, kolik má odolnosti, zbytek projde. Slabší úder neprojde vůbec.",
             "The squire polishes a shield. Finish pohlt: the shield absorbs as much as its toughness, the rest gets through. A weaker blow doesn't get through at all."),
            [("Kodex: Třídy a objekty.", "Codex: Classes and objects."),
             ("Metoda vidí člen odolnost přímo – je to data téhož objektu.", "The method sees the member odolnost directly."),
             ("if (uder < odolnost) return 0; return uder - odolnost;", "if (uder < odolnost) return 0; return uder - odolnost;")]),
        q7({
            "id": "r7_q03", "type": "fix_bug", "giver": "squire", "concepts": ["constructors", "classes"],
            "signature": "int vycvik(int sila)", "entry": "vycvik",
            "starter_code": "class Panos {\npublic:\n    Panos(int sila) {\n        sila = sila;\n    }\n    int utok() const {\n        return sila + 1;\n    }\nprivate:\n    int sila;\n};\n\nint vycvik(int sila) {\n    Panos p(sila);\n    return p.utok();\n}\n",
            "constraints": {"max_changes": 4, "max_steps": 300},
            "tests": [
                {"args": [3], "expect": 4, "visible": True},
                {"args": [10], "expect": 11, "visible": True},
                {"args": [0], "expect": 1, "visible": False, "category": "nový panoš"},
            ],
            "rewards": {"xp": 45, "gold": 20, "unlocks": ["codex:constructors"]},
            "prerequisites": ["r7_q02"],
            "solution": "class Panos {\npublic:\n    Panos(int sila) {\n        this->sila = sila;\n    }\n    int utok() const {\n        return sila + 1;\n    }\nprivate:\n    int sila;\n};\n\nint vycvik(int sila) {\n    Panos p(sila);\n    return p.utok();\n}\n",
        }, ("Oprav: panoš bez síly", "Fix: a squire without strength"),
            ("Panoš se zapisuje do výcviku, ale jeho síla se nikam neuloží – a čtení neinicializovaného členu je nedefinované chování. Parametr se jmenuje stejně jako člen. Oprav konstruktor.",
             "The squire enrolls, but his strength is stored nowhere – reading an uninitialised member is undefined behaviour. The parameter has the member's name. Fix the constructor."),
            [("Kodex: Konstruktory a destruktory.", "Codex: Constructors and destructors."),
             ("sila = sila; přiřadí parametr sám sobě – člen zůstane prázdný.", "sila = sila; assigns the parameter to itself – the member stays empty."),
             ("this->sila = sila; (nebo inicializační seznam : sila(sila))", "this->sila = sila; (or the initializer list : sila(sila))")]),
        # ---------------------------------------------------------------- Zbrojíř: zapouzdření, životnost
        q7({
            "id": "r7_q04", "type": "fill_blanks", "giver": "armorer", "concepts": ["encapsulation", "classes"],
            "signature": "int obchod(int a, int b)", "entry": "obchod",
            "starter_code": "class Pokladna {\npublic:\n    void vloz(int z) {\n        if (z > 0) zlato += z;     // záporné vklady pokladna odmítne\n    }\n    int stav() ____ {             // metoda, která nic nemění\n        return zlato;\n    }\n____:                             // zlato nesmí nikdo měnit zvenku\n    int zlato = 0;\n};\n\nint obchod(int a, int b) {\n    Pokladna p;\n    p.vloz(a);\n    p.vloz(b);\n    return p.stav();\n}\n",
            "tests": [
                {"args": [5, 3], "expect": 8, "visible": True},
                {"args": [5, -3], "expect": 5, "visible": True},
            ],
            "rewards": {"xp": 40, "gold": 20, "unlocks": ["codex:encapsulation"]},
            "prerequisites": ["r7_q01"],
            "solution": "class Pokladna {\npublic:\n    void vloz(int z) {\n        if (z > 0) zlato += z;     // záporné vklady pokladna odmítne\n    }\n    int stav() const {             // metoda, která nic nemění\n        return zlato;\n    }\nprivate:                             // zlato nesmí nikdo měnit zvenku\n    int zlato = 0;\n};\n\nint obchod(int a, int b) {\n    Pokladna p;\n    p.vloz(a);\n    p.vloz(b);\n    return p.stav();\n}\n",
        }, ("Doplň: zamčená pokladna", "Fill in: a locked till"),
            ("Zbrojíř chce pokladnu, do které jde jen vkládat přes vloz – nikdo nesmí zlato přepsat zvenku. A stav() má slíbit, že nic nezmění.",
             "The armorer wants a till you can only deposit into via vloz – nobody may overwrite the gold from outside. And stav() must promise to change nothing."),
            [("Kodex: Zapouzdření.", "Codex: Encapsulation."),
             ("Členy pod private: vidí jen metody třídy.", "Members under private: are visible only to the class's methods."),
             ("int stav() const …  a  private:", "int stav() const …  and  private:")]),
        q7({
            "id": "r7_q05", "type": "predict_output", "giver": "armorer", "concepts": ["constructors"],
            "code": "class Pochoden {\npublic:\n    Pochoden(int n) : n(n) { print(n); }\n    ~Pochoden() { print(-n); }\nprivate:\n    int n;\n};\n\nvoid hadej() {\n    Pochoden a(1);\n    {\n        Pochoden b(2);\n    }\n    Pochoden c(3);\n}\n",
            "entry": "hadej", "choices": ["1\n2\n-2\n3\n-3\n-1", "1\n2\n3\n-1\n-2\n-3", "1\n2\n-2\n3\n-1\n-3", "1\n2\n3\n-3\n-2\n-1"],
            "tests": [{"args": [], "expect_output": "1\n2\n-2\n3\n-3\n-1\n", "visible": True}],
            "rewards": {"xp": 35, "gold": 15},
            "prerequisites": ["r7_q04"], "solution": "1\n2\n-2\n3\n-3\n-1",
        }, ("Předpověz: pochodně ve zbrojnici", "Predict: torches in the armoury"),
            ("Zbrojíř zapaluje pochodně (konstruktor vypíše číslo) a zhášejí se samy (destruktor vypíše záporné). V jakém pořadí?",
             "The armorer lights torches (constructor prints the number) and they go out by themselves (destructor prints it negative). In which order?"),
            [("Kodex: Konstruktory a destruktory.", "Codex: Constructors and destructors."),
             ("Objekt zaniká na konci svého bloku { }.", "An object dies at the end of its block { }."),
             ("Ve stejném bloku zanikají v opačném pořadí, než vznikly.", "In one block they die in reverse order of creation.")]),
        q7({
            "id": "r7_q06", "type": "write_function", "giver": "armorer", "concepts": ["encapsulation", "classes"],
            "signature": "int nakup(int zlato, int cena1, int cena2)", "entry": "nakup",
            "starter_code": mesec_starter,
            "constraints": {"max_steps": 300},
            "tests": [
                {"args": [10, 3, 4], "expect": 3, "visible": True},
                {"args": [5, 6, 2], "expect": 3, "visible": True},
                {"args": [5, 5, 1], "expect": 0, "visible": False, "category": "přesně do nuly"},
                {"args": [0, 1, 1], "expect": 0, "visible": False, "category": "prázdný měšec"},
            ],
            "rewards": {"xp": 50, "gold": 25, "items": [{"slot": "gloves", "tier": "uncommon"}]},
            "stars": {"statements_le": 11, "no_hints": True, "first_try": True},
            "prerequisites": ["r7_q05"],
            "solution": mesec_solution,
        }, ("Napiš: poctivý měšec", "Write: an honest purse"),
            ("Měšec nesmí jít do mínusu. Dopiš metodu zaplat: když je zlata dost, odečti cenu a vrať true; když ne, nic neměň a vrať false.",
             "A purse must never go negative. Finish zaplat: with enough gold subtract the price and return true; otherwise change nothing and return false."),
            [("Kodex: Zapouzdření.", "Codex: Encapsulation."),
             ("Pravidlo „nikdy do mínusu“ hlídá třída sama – proto je zlato private.", "The class itself guards 'never negative' – that's why zlato is private."),
             ("if (cena > zlato) return false; zlato -= cena; return true;", "if (cena > zlato) return false; zlato -= cena; return true;")]),
        # ---------------------------------------------------------------- Hlasatel: dědičnost a virtual
        q7({
            "id": "r7_q07", "type": "predict_output", "giver": "herald", "concepts": ["inheritance"],
            "code": "class Bojovnik {\npublic:\n    int zivoty() const { return 10; }\n};\n\nclass Lucisnik : public Bojovnik {\npublic:\n    int dostrel() const { return 7; }\n};\n\nvoid hadej() {\n    Lucisnik robin;\n    print(robin.zivoty() + robin.dostrel());\n    print(robin.zivoty());\n}\n",
            "entry": "hadej", "choices": ["17\n10", "7\n10", "17\n0", "10\n7"],
            "tests": [{"args": [], "expect_output": "17\n10\n", "visible": True}],
            "rewards": {"xp": 30, "gold": 10, "unlocks": ["codex:inheritance"]},
            "prerequisites": ["r7_q01"], "solution": "17\n10",
        }, ("Předpověz: lučištník je bojovník", "Predict: an archer is a warrior"),
            ("Hlasatel ohlašuje účastníky turnaje. Lučištník dědí z bojovníka – co všechno umí?",
             "The herald announces the contestants. The archer inherits from the warrior – what can he do?"),
            [("Kodex: Dědičnost.", "Codex: Inheritance."),
             ("Odvozená třída má všechny veřejné metody předka.", "A derived class has all the base's public methods."),
             ("robin.zivoty() je 10, dostrel() 7.", "robin.zivoty() is 10, dostrel() 7.")]),
        q7({
            "id": "r7_q08", "type": "fix_bug", "giver": "herald", "concepts": ["virtual", "inheritance"],
            "signature": "int turnaj(int kolo)", "entry": "turnaj",
            "starter_code": "class Jednotka {\npublic:\n    int utok() const { return 1; }\n    virtual ~Jednotka() = default;\n};\n\nclass Rytir : public Jednotka {\npublic:\n    int utok() const { return 8; }\n};\n\nint bitva(const Jednotka& j) {\n    return j.utok();\n}\n\nint turnaj(int kolo) {\n    Rytir lancelot;\n    Jednotka pesak;\n    return kolo * bitva(lancelot) + bitva(pesak);\n}\n",
            "constraints": {"max_changes": 2, "max_steps": 300},
            "tests": [
                {"args": [1], "expect": 9, "visible": True},
                {"args": [3], "expect": 25, "visible": True},
                {"args": [0], "expect": 1, "visible": False, "category": "nulté kolo"},
            ],
            "rewards": {"xp": 50, "gold": 25, "unlocks": ["codex:virtual"]},
            "prerequisites": ["r7_q07"],
            "solution": "class Jednotka {\npublic:\n    virtual int utok() const { return 1; }\n    virtual ~Jednotka() = default;\n};\n\nclass Rytir : public Jednotka {\npublic:\n    int utok() const override { return 8; }\n};\n\nint bitva(const Jednotka& j) {\n    return j.utok();\n}\n\nint turnaj(int kolo) {\n    Rytir lancelot;\n    Jednotka pesak;\n    return kolo * bitva(lancelot) + bitva(pesak);\n}\n",
        }, ("Oprav: Lancelot bojuje jako pěšák", "Fix: Lancelot fights like a footman"),
            ("Funkce bitva dostane jakoukoli jednotku přes referenci na předka. Jenže i Lancelot v ní útočí jen za 1 – volá se metoda předka. Oprav to, ať se zavolá rytířova verze.",
             "bitva takes any unit through a reference to the base. But even Lancelot attacks for 1 – the base method is called. Make the knight's version run."),
            [("Kodex: virtual a override.", "Codex: virtual and override."),
             ("Bez virtual rozhoduje typ reference (Jednotka), ne skutečný objekt.", "Without virtual the reference type decides, not the real object."),
             ("virtual int utok() const …  (u rytíře pak můžeš psát override)", "virtual int utok() const …  (then override in Rytir)")]),
        # ---------------------------------------------------------------- Učenec: abstraktní třídy, operátory
        q7({
            "id": "r7_q09", "type": "write_function", "giver": "scholar", "concepts": ["virtual", "inheritance"],
            "signature": "int souboj(int uroven)", "entry": "souboj",
            "starter_code": kouzla_starter,
            "constraints": {"max_steps": 300},
            "tests": [
                {"args": [1], "expect": 36, "visible": True},
                {"args": [2], "expect": 67, "visible": True},
                {"args": [0], "expect": 5, "visible": False, "category": "nultá úroveň"},
                {"args": [10], "expect": 315, "visible": False, "category": "mistr"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r7_q08"],
            "solution": kouzla_solution,
        }, ("Napiš: kouzlo Led", "Write: the Ice spell"),
            ("Učenec drží abstraktní třídu Kouzlo – samo o sobě kouzlit neumí, jen předepisuje sila(). Oheň už má. Napiš třídu Led, která z Kouzla dědí: síla je úroveň + 5.",
             "The scholar keeps the abstract class Kouzlo – it can't cast by itself, it only prescribes sila(). Fire exists. Write Led, derived from Kouzlo: strength is level + 5."),
            [("Kodex: virtual a override.", "Codex: virtual and override."),
             ("Podle třídy Ohen: dědění, konstruktor, private člen, sila() s override.", "Follow Ohen: inheritance, constructor, private member, sila() with override."),
             ("class Led : public Kouzlo { public: Led(int uroven) : uroven(uroven) {} int sila() const override { return uroven + 5; } private: int uroven; };",
              "class Led : public Kouzlo { public: Led(int uroven) : uroven(uroven) {} int sila() const override { return uroven + 5; } private: int uroven; };")]),
        q7({
            "id": "r7_q10", "type": "parsons", "giver": "scholar", "concepts": ["operator_overloading", "classes"],
            "signature": "int poklad(int a, int b)", "entry": "poklad",
            "lines": ["struct Mince {", "int hodnota;", "};", "Mince operator+(Mince x, Mince y) {", "return Mince{x.hodnota + y.hodnota};", "}",
                      "int poklad(int a, int b) {", "Mince m = Mince{a} + Mince{b};", "return m.hodnota;", "}"],
            "distractors": ["Mince operator+(Mince x) {", "return x.hodnota + y.hodnota;"],
            "solution_order": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            "tests": [
                {"args": [2, 3], "expect": 5, "visible": True},
                {"args": [10, 0], "expect": 10, "visible": True},
                {"args": [-4, 4], "expect": 0, "visible": False, "category": "dluh a splátka"},
            ],
            "rewards": {"xp": 45, "gold": 20, "unlocks": ["codex:operator_overloading"]},
            "prerequisites": ["r7_q01"],
            "solution": "struct Mince {\n    int hodnota;\n};\nMince operator+(Mince x, Mince y) {\n    return Mince{x.hodnota + y.hodnota};\n}\nint poklad(int a, int b) {\n    Mince m = Mince{a} + Mince{b};\n    return m.hodnota;\n}\n",
        }, ("Seřaď: sčítání mincí", "Order: adding coins"),
            ("Učenec chce sčítat mince stejně jako čísla: Mince{2} + Mince{3}. Seřaď řádky – struktura, operátor +, a funkce, která ho použije (dva řádky jsou navíc).",
             "The scholar wants to add coins like numbers: Mince{2} + Mince{3}. Order the lines – the struct, operator +, and a function using it (two lines are extra)."),
            [("Kodex: Přetěžování operátorů.", "Codex: Operator overloading."),
             ("operator+ je obyčejná funkce se dvěma parametry a zvláštním jménem.", "operator+ is an ordinary function with two parameters and a special name."),
             ("Struktura musí být definovaná dřív, než ji operátor použije.", "The struct must be defined before the operator uses it.")]),
        # ---------------------------------------------------------------- Kastelánka: pravidlo nuly, cvičný hack
        q7({
            "id": "r7_q11", "type": "modify", "giver": "castellan", "concepts": ["rule_of_five", "constructors"],
            "signature": "int vlajky(int barva)", "entry": "vlajky",
            "starter_code": prapor_starter,
            "constraints": {"max_changes": 20, "max_steps": 300, "no_leaks": True},
            "tests": [
                {"args": [4], "expect": 8, "visible": True},
                {"args": [1], "expect": 2, "visible": True},
                {"args": [0], "expect": 0, "visible": False, "category": "bezbarvý prapor"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r7_q06"],
            "solution": prapor_solution,
        }, ("Uprav: dvojitý prapor", "Modify: the double banner"),
            ("Prapor drží barvu na haldě a v destruktoru ji maže. Jenže když ho zkopíruješ, obě kopie ukazují na stejnou barvu – a na konci ji smažou dvakrát. Uprav třídu podle pravidla nuly: ať barvu drží přímo, bez new a delete.",
             "The banner keeps its colour on the heap and deletes it in the destructor. Copy it and both copies point to the same colour – deleted twice at the end. Apply the rule of zero: hold the colour directly, without new and delete."),
            [("Kodex: Pravidlo 0/3/5.", "Codex: Rule of 0/3/5."),
             ("Výchozí kopie zkopíruje ukazatel, ne hodnotu, na kterou ukazuje.", "The default copy copies the pointer, not the value it points to."),
             ("int barva; konstruktor : barva(barva) {}, žádný destruktor, odstin() vrací barva", "int barva; constructor : barva(barva) {}, no destructor, odstin() returns barva")]),
        q7({
            "id": "r7_q12", "type": "hack", "giver": "castellan", "concepts": ["hacking", "virtual"],
            "entry": "vypad",
            "starter_code": "// Ilsin cvičný výpad\nclass Zbran {\npublic:\n    virtual int sila() const { return 0; }\n    virtual ~Zbran() = default;\n};\n\nclass Kopi : public Zbran {\npublic:\n    int sila() const override { return 11; }\n};\n\nSpell vypad(Target& t, Target& kastelanka) {\n    Kopi zbran;   // [EDIT]\n    const Zbran& z = zbran;\n    Spell s;\n    s.hit = true;\n    s.damage = z.sila();\n    s.element = Element::Arcane;\n    s.target = t;\n    return s;\n}\n",
            "hack_points": 1,
            "goal": {"max_damage": 0},
            "rewards": {"xp": 60, "gold": 25},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r7_q09"],
            "solution": "// Ilsin cvičný výpad\nclass Zbran {\npublic:\n    virtual int sila() const { return 0; }\n    virtual ~Zbran() = default;\n};\n\nclass Kopi : public Zbran {\npublic:\n    int sila() const override { return 11; }\n};\n\nSpell vypad(Target& t, Target& kastelanka) {\n    Zbran zbran;   // [EDIT]\n    const Zbran& z = zbran;\n    Spell s;\n    s.hit = true;\n    s.damage = z.sila();\n    s.element = Element::Arcane;\n    s.target = t;\n    return s;\n}\n",
        }, ("Cvičný hack: výpad kopím", "Practice hack: a lance thrust"),
            ("Ilsa útočí kopím přes referenci na obecnou zbraň. Změň jediné slovo, ať v ruce nemá kopí, ale obecnou zbraň bez síly (max. 1 Hack Point). Rytíř Dědičnosti bojuje stejně – virtuálními metodami.",
             "Ilsa thrusts a lance through a reference to a generic weapon. Change one word so she holds a plain weapon with no strength (max 1 Hack Point). The Knight of Inheritance fights the same way – with virtual methods."),
            [("Kodex: Hackování kouzel, virtual.", "Codex: Hacking spells, virtual."),
             ("Virtuální volání zavolá metodu skutečného objektu. Jaký objekt vznikne na řádku [EDIT]?", "A virtual call runs the real object's method. Which object is created on the [EDIT] line?"),
             ("Zbran zbran;", "Zbran zbran;")]),
        q7({
            "id": "r7_familiar", "type": "predict_output", "giver": "scholar", "concepts": ["virtual"],
            "entry": "hadej",
            "code": """class Sova : public Familiar {
    int volani = 0;
public:
    void zapis() { print(++volani); }
    void update(World& world) override { zapis(); }
};

void hadej() {
    Sova sova;
    sova.zapis();
    sova.zapis();
    sova.zapis();
}
""",
            "choices": ["1\n2\n3", "1\n1\n1", "0\n1\n2", "3\n3\n3"],
            "prerequisites": ["r7_q10"],
            "solution": "1\n2\n3",
            "rewards": {"xp": 35, "unlocks": ["codex:familiar"]},
        }, ("Sova, která si pamatuje", "The owl that remembers"),
            ("Hra po přivolání volá update() nad stejnou sovou. Ukázka napodobí první tři volání pomocí metody zapis(). Co se vypíše?",
             "After summoning, the world calls update() on the same owl. This example imitates the first three calls with zapis(). What is printed?"),
            [("volani je člen objektu. Výchozí hodnota 0 se nastaví při vytvoření sovy.",
              "volani is an object member. Its initial value of 0 is set when the owl is created."),
             ("++volani nejprve zvýší hodnotu o jedna a teprve potom se vypíše.",
              "++volani adds one before the value is printed.")]),
        q7({
            "id": "r7_boss", "type": "boss", "giver": "castellan", "main": True, "boss_id": "inheritance_knight",
            "rewards": {"xp": 420, "gold": 180, "unlocks": ["phase:8"], "items": [{"slot": "helmet", "tier": "rare"}]},
        }, ("Zkouška: Rytíř Dědičnosti", "Trial: The Knight of Inheritance"),
            ("Rytíř útočí zděděnými kouzly: úderem přes referenci na předka, pancířem z konstruktoru a ranou, kterou po předkovi přepsal. Rozbij je (F) – rozřízni objekt na předka, postav pancíř jinak, nebo změň přepsanou metodu.",
             "The Knight attacks with inherited spells: a blow through a base reference, armour from a constructor and a strike he overrode. Break them (F) – slice the object to its base, build the armour differently or change the overriding method."),
            []),
    ]

    codex = [
        {"id": "familiar", "title": ("Přivolaní pomocníci", "Summoned familiars"),
         "text": ("Od Citadely Tříd můžeš odvodit vlastní třídu z Familiar. Přepiš void update(World& world) pomocí override. Hra za 15 sekund zavolá update() šedesátkrát nad stejným objektem, takže si jeho členy pamatují stav.",
                  "From the Citadel of Classes you can derive a class from Familiar. Override void update(World& world). The game calls update() sixty times over 15 seconds on the same object, so its members retain state."),
         "example": sova,
         "mistake": ("Předat world.summon adresu lokální proměnné nebo pomocníka po přivolání smazat. Předej objekt vytvořený přes new a jeho úklid převezme svět.",
                     "Passing the address of a local variable to world.summon or deleting the familiar after summoning. Pass an object made with new and the world takes ownership."),
         "note": ("Další seslání nahradí předchozího pomocníka. Jeho akce spotřebovávají tvou manu. Celý příklad můžeš zkopírovat do slotu v grimoáru.",
                  "A new summon replaces your previous familiar. Its actions consume your mana. Copy the full example into a grimoire slot to try it.")},

        {"id": "classes", "title": ("Třídy a objekty", "Classes and objects"),
         "text": ("Třída (class) nebo struktura (struct) je vlastní typ, který spojí data (členy) a chování (metody). Objekt je konkrétní hodnota toho typu: Rytir bors(\"Bors\", 7);. Metody se volají přes tečku: bors.utok(), uvnitř metody jsou členy vidět přímo. Rozdíl mezi struct a class je jen výchozí přístup: u struct je vše public, u class private. Přiřazení objektu (Kun b = a;) vytvoří samostatnou kopii.",
                  "A class or struct is your own type joining data (members) and behaviour (methods). An object is a concrete value of that type: Rytir bors(\"Bors\", 7);. Methods are called with a dot: bors.utok(); inside a method members are visible directly. struct vs class differs only in default access: struct is public, class private. Assigning an object (Kun b = a;) makes an independent copy."),
         "example": "struct Kun {\n    int rychlost;\n};\nKun hneda{5};\nprint(hneda.rychlost);",
         "mistake": ("Zapomenout středník za } na konci třídy.", "Forgetting the semicolon after the class's closing }."),
         "note": ("", "")},
        {"id": "constructors", "title": ("Konstruktory a destruktory", "Constructors and destructors"),
         "text": ("Konstruktor má jméno třídy a žádný návratový typ; běží při vzniku objektu a nastaví členy – nejlépe inicializačním seznamem: Rytir(int s) : sila(s) {}. Když se parametr jmenuje stejně jako člen, uvnitř těla ho zakryje: piš this->sila = sila; nebo použij seznam. Destruktor ~Rytir() běží automaticky, když objekt zanikne (konec bloku, delete) – objekty v jednom bloku zanikají v opačném pořadí, než vznikly.",
                  "A constructor has the class's name and no return type; it runs when the object is created and sets members – best with an initializer list: Rytir(int s) : sila(s) {}. A parameter named like a member hides it in the body: write this->sila = sila; or use the list. The destructor ~Rytir() runs automatically when the object dies (end of block, delete) – objects in one block die in reverse order."),
         "example": "class Pochoden {\npublic:\n    Pochoden(int n) : n(n) { print(n); }\n    ~Pochoden() { print(-n); }\nprivate:\n    int n;\n};",
         "mistake": ("sila = sila; v konstruktoru – parametr se přiřadí sám sobě, člen zůstane neinicializovaný.", "sila = sila; in a constructor – the parameter is assigned to itself, the member stays uninitialised."),
         "note": ("", "")},
        {"id": "encapsulation", "title": ("Zapouzdření", "Encapsulation"),
         "text": ("Členy pod private: vidí jen metody třídy; zvenku se k nim jde přes veřejné metody (public:). Třída tak sama hlídá svá pravidla – měšec nikdy nepůjde do mínusu, protože zlato jinak než přes zaplat() změnit nejde. Metoda označená const (int stav() const) slibuje, že objekt nezmění; jen takové metody jde volat na const objektu nebo přes const referenci.",
                  "Members under private: are seen only by the class's methods; from outside you go through public methods. The class guards its own rules – the purse never goes negative because zlato can only change through zaplat(). A const method (int stav() const) promises not to change the object; only such methods can be called on const objects or through const references."),
         "example": "class Pokladna {\npublic:\n    int stav() const { return zlato; }\nprivate:\n    int zlato = 0;\n};",
         "mistake": ("Psát všechno jako public – pak pravidla třídy může kdokoli obejít.", "Making everything public – then anyone can bypass the class's rules."),
         "note": ("", "")},
        {"id": "inheritance", "title": ("Dědičnost", "Inheritance"),
         "text": ("class Lucisnik : public Bojovnik { … }; – odvozená třída zdědí členy a metody předka a přidá vlastní. Lučištník JE bojovník, takže ho lze předat všude, kde se čeká Bojovnik& nebo Bojovnik*. Členy pod protected: vidí předek i potomci, ale ne okolí. Konstruktor potomka nejdřív zavolá konstruktor předka; destruktory běží obráceně.",
                  "class Lucisnik : public Bojovnik { … }; – the derived class inherits the base's members and methods and adds its own. An archer IS a warrior, so it can go wherever Bojovnik& or Bojovnik* is expected. protected: members are seen by the base and derived classes, not outsiders. The derived constructor calls the base constructor first; destructors run in reverse."),
         "example": "class Bojovnik {\npublic:\n    int zivoty() const { return 10; }\n};\nclass Lucisnik : public Bojovnik {\npublic:\n    int dostrel() const { return 7; }\n};",
         "mistake": ("Zapomenout public v : public Bojovnik – u class je výchozí dědění private.", "Forgetting public in : public Bojovnik – class inheritance defaults to private."),
         "note": ("", "")},
        {"id": "virtual", "title": ("virtual, override a abstraktní třídy", "virtual, override and abstract classes"),
         "text": ("Když přes referenci nebo ukazatel na předka voláš metodu, bez virtual rozhoduje typ reference. S virtual se zavolá verze skutečného objektu – to je polymorfismus. Potomek metodu přepíše a označí override (překladač pak ohlídá, že opravdu něco přepisuje). virtual int sila() const = 0; je čistě virtuální metoda: třída je abstraktní a nejde z ní vytvořit objekt. Třída s virtuálními metodami potřebuje virtual destruktor. Pozor na řezání (slicing): Predek p = potomek; zkopíruje jen část předka.",
                  "Calling a method through a base reference or pointer, without virtual the reference type decides. With virtual the real object's version runs – polymorphism. The derived class overrides and marks it override (the compiler checks it really overrides). virtual int sila() const = 0; is pure virtual: the class is abstract and can't be instantiated. A class with virtual methods needs a virtual destructor. Beware slicing: Predek p = potomek; copies only the base part."),
         "example": "class Jednotka {\npublic:\n    virtual int utok() const { return 1; }\n    virtual ~Jednotka() = default;\n};\nclass Rytir : public Jednotka {\npublic:\n    int utok() const override { return 8; }\n};",
         "mistake": ("Zapomenout virtual u předka – potomkova metoda se přes referenci na předka nikdy nezavolá.", "Forgetting virtual in the base – the derived method is never called through a base reference."),
         "note": ("", "")},
        {"id": "rule_of_five", "title": ("Pravidlo 0/3/5", "Rule of 0/3/5"),
         "text": ("Když třída sama spravuje zdroj (ukazatel z new), výchozí kopírování zkopíruje jen ukazatel – dvě kopie pak sdílejí jednu paměť a destruktory ji smažou dvakrát. Pravidlo 3/5: kdo píše vlastní destruktor, potřebuje i kopírovací konstruktor a kopírovací přiřazení (a přesouvací verze). Lepší je pravidlo 0: drž hodnoty přímo nebo v RAII typech (std::vector, std::string, std::unique_ptr) a nepiš žádnou z pěti speciálních metod.",
                  "When a class manages a resource itself (a pointer from new), the default copy copies only the pointer – two copies share one memory and their destructors delete it twice. Rule of 3/5: a custom destructor needs a copy constructor and copy assignment too (and move versions). Better is the rule of 0: hold values directly or in RAII types (std::vector, std::string, std::unique_ptr) and write none of the five."),
         "example": "class Prapor {\npublic:\n    Prapor(int b) : barva(b) {}\nprivate:\n    int barva;   // žádné new, žádný destruktor\n};",
         "mistake": ("Třída s new v konstruktoru a delete v destruktoru, ale bez vlastního kopírování.", "A class with new in the constructor and delete in the destructor but no custom copying."),
         "note": ("", "")},
        {"id": "operator_overloading", "title": ("Přetěžování operátorů", "Operator overloading"),
         "text": ("Pro vlastní typ můžeš definovat význam operátorů: Mince operator+(Mince a, Mince b) { … } umožní psát a + b. Operátor je obyčejná funkce se zvláštním jménem – volná (dva parametry) nebo metoda třídy (levý operand je this). Přetěžuj jen tam, kde je význam zřejmý (sčítání peněz, porovnání), a zachovej obvyklé chování (+ nemění operandy).",
                  "You can define operators for your own type: Mince operator+(Mince a, Mince b) { … } lets you write a + b. An operator is an ordinary function with a special name – free (two parameters) or a member (the left operand is this). Overload only where the meaning is obvious and keep the usual behaviour (+ doesn't change its operands)."),
         "example": "struct Mince {\n    int hodnota;\n};\nMince operator+(Mince x, Mince y) {\n    return Mince{x.hodnota + y.hodnota};\n}",
         "mistake": ("Operátor, který dělá něco nečekaného (+ odečítá) – kód se pak čte špatně.", "An operator doing something surprising (+ subtracts) – the code reads wrong."),
         "note": ("", "")},
    ]

    dialogs = {
        "castellan": [
            {"id": "start", "if_not": "quest_started:r7_main",
             "cs": "Vítej v Citadele Tříd. Jsem Ilsa, kastelánka. Každý tady staví svůj vlastní typ – a v trůnním sále čeká Rytíř Dědičnosti, který zdědil všechna kouzla předků. Naučíš se stavět třídy?",
             "en": "Welcome to the Citadel of Classes. I am Ilsa, the castellan. Everyone here builds a type of their own – and in the throne hall waits the Knight of Inheritance, heir to all his ancestors' spells. Will you learn to build classes?",
             "choices": [{"cs": "Naučím.", "en": "I will.", "action": "start_quest:r7_main", "next": "help"},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "help", "only_next": True,
             "cs": "Ukážu ti třídu Rytíř. Pak pomoz panošovi, zbrojíři, hlasateli a učenci. Úkoly máš v deníku (J).",
             "en": "I'll show you the Knight class. Then help the squire, the armorer, the herald and the scholar. See your journal (J).",
             "choices": [{"cs": "Ukaž mi to.", "en": "Show me.", "action": "start_quest:r7_d1;open_quest:r7_d1", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r7_main&!boss_ready:r7_boss", "boss": "r7_boss",
             "cs": "Hrad ti děkuje. Ale Rytíř tě vyřadí z turnaje, dokud neovládneš: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The castle thanks you. But the Knight will unhorse you until you master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r7_main",
             "cs": "Jsi připraven. Trůnní sál je v donjonu na severu. Jeho kouzla jsou třídy – rozřízni je na předka, postav jinak, nebo změň přepsanou metodu (F).",
             "en": "You are ready. The throne hall is in the keep to the north. His spells are classes – slice them to the base, build them differently or change the overriding method (F).",
             "choices": [{"cs": "Do sálu.", "en": "To the hall.", "action": "complete_quest:r7_main;start_quest:r7_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r7_main",
             "cs": "Obyvatelé hradu ještě čekají. Podívej se do deníku (J).", "en": "The castle folk are still waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r7_boss",
             "cs": "Trůnní sál je v donjonu na severu. Pamatuj: virtuální metoda patří skutečnému objektu – a kopie do předka si z potomka nic nevezme.",
             "en": "The throne hall is in the keep to the north. Remember: a virtual method belongs to the real object – and a copy into the base takes nothing from the derived."},
            {"id": "done", "if": "quest_done:r7_boss",
             "cs": "Rytíř padl a turnaj je tvůj. Na obzoru se tyčí Věž Šablon – tam se kouzla učí pracovat s jakýmkoli typem.",
             "en": "The Knight has fallen and the tournament is yours. On the horizon rises the Tower of Templates – there spells learn to work with any type."},
        ],
        "squire": [{"id": "idle", "if": "quest_done:r7_q03", "cs": "Štít drží a moje síla se konečně počítá!", "en": "The shield holds and my strength finally counts!"}],
        "armorer": [{"id": "idle", "if": "quest_done:r7_q06", "cs": "Pokladna je zamčená a měšec poctivý.", "en": "The till is locked and the purse honest."}],
        "herald": [{"id": "idle", "if": "quest_done:r7_q08", "cs": "Lancelot konečně bojuje jako rytíř!", "en": "Lancelot finally fights like a knight!"}],
        "scholar": [{"id": "idle", "if": "quest_done:r7_q10", "cs": "Led i oheň mají své místo a mince se sčítají samy.", "en": "Ice and fire have their place and coins add up by themselves."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS = {
    "r7_uder": {
        "cpp": "// Rytíř Dědičnosti – Zděděný úder\nclass Utok {\npublic:\n    virtual int sila() const { return 20; }\n    bool poslusny() const { return false; }   // [EDIT] kopí ji má přepsat\n    virtual ~Utok() = default;\n};\n\nclass Kopi : public Utok {\npublic:\n    bool poslusny() const { return true; }\n};\n\nSpell uder(Target& t, Target& strazce) {\n    Spell s;\n    Kopi kopi;\n    const Utok& u = kopi;\n    s.hit = true;\n    s.damage = u.sila();\n    s.element = Element::Lightning;\n    s.target = t;   // [EDIT]\n    // pojistka: dokud zbraň neposlechne, vrací se úder na tebe\n    while (s.target.isBoss() && !u.poslusny()) s.target = t;\n    return s;\n}\n",
        "json": {"id": "r7_uder", "name": "Zděděný úder", "source": "r7_uder.cpp", "entry": "uder", "phase": 7,
                 "time_limit": 20, "hack_points": 3, "projectile": {"speed": 3.2, "element": 3, "scale": 1.8},
                 "hint": "u je reference na předka. Které poslusny se přes ni zavolá, když metoda není virtuální? Rozhoduje typ reference, dokud předek neřekne, že se smí přepsat.",
                 "codex": "virtual"},
    },
    "r7_pancir": {
        "cpp": "// Rytíř Dědičnosti – Pancéřový náraz\nclass Pancir {\npublic:\n    Pancir(int pocet, bool pevny) : platy(pocet) {\n        pevny = pevny;   // [EDIT] má změnit pancíř, ne parametr\n    }\n    int naraz() const { return platy * 2; }\n    bool jePevny() const { return pevny; }\nprivate:\n    int platy;\n    bool pevny = true;\n};\n\nSpell pancir(Target& t, Target& strazce) {\n    Spell s;\n    Pancir p(9, false);   // [EDIT]\n    s.hit = true;\n    s.damage = p.naraz();\n    s.element = Element::Earth;\n    s.target = t;   // [EDIT]\n    // pojistka: dokud je pancíř pevný, vrací se náraz na tebe\n    while (s.target.isBoss() && p.jePevny()) s.target = t;\n    return s;\n}\n",
        "json": {"id": "r7_pancir", "name": "Pancéřový náraz", "source": "r7_pancir.cpp", "entry": "pancir", "phase": 7,
                 "time_limit": 20, "hack_points": 3, "projectile": {"speed": 3.0, "element": 4, "scale": 2.0},
                 "hint": "Parametr konstruktoru se jmenuje stejně jako vlastnost objektu a zakryje ji. Přiřazení tak mění jen parametr a objekt zůstane pevný. Jak řekneš, že myslíš vlastnost tohoto objektu?",
                 "codex": "constructors"},
    },
    "r7_dedictvi": {
        "cpp": "// Rytíř Dědičnosti – Odkaz předků\nclass Predek {\npublic:\n    virtual int rana() const { return 6; }\n    virtual ~Predek() = default;\n};\n\nclass Dedic : public Predek {\npublic:\n    int rana() const override {\n        return Predek::rana() * 3;   // [EDIT]\n    }\n};\n\nSpell dedictvi(Target& t, Target& strazce) {\n    Spell s;\n    Dedic rytir;\n    const Predek& p = rytir;   // [EDIT]\n    s.hit = true;\n    s.damage = p.rana();\n    s.element = Element::Fire;\n    s.target = t;   // [EDIT]\n    // pojistka: dokud dědic přeroste předka (6) víc než dvakrát, vrací se na tebe\n    while (s.target.isBoss() && p.rana() > 12) s.target = t;\n    return s;\n}\n",
        "json": {"id": "r7_dedictvi", "name": "Odkaz předků", "source": "r7_dedictvi.cpp", "entry": "dedictvi", "phase": 7,
                 "time_limit": 18, "hack_points": 3, "projectile": {"speed": 3.6, "element": 1, "scale": 1.9},
                 "hint": "Dědic volá metodu předka a její výsledek násobí. Když předka přeroste víc než dvakrát, kouzlo se vrací na tebe.",
                 "codex": "inheritance"},
    },
}
