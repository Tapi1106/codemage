"""Kouzla bossů v JavaScriptu. Upravit jde jen řádky s komentářem // [EDIT]."""
from kit import code


def fill(c):
    def spell(key, entry, element, body, damage, hint, *, hit="true", target=None, guardian=False, helpers=""):
        """target="edit" dá upravitelný řádek s cílem (Strážce Typů), jiné jméno je proměnná s cílem."""
        args = "t, strazce" if guardian else "t"
        statements = "".join("    %s\n" % line for line in code(body).splitlines())
        last = "        target: t, // [EDIT]" if target == "edit" else "        target: %s," % (target or "t")
        source = ("function %s(%s) {\n%s"
                  "    return {\n        hit: %s,\n        damage: %s,\n        element: Element.%s,\n%s\n    };\n}\n"
                  % (entry, args, statements, hit, damage, element, last))
        if helpers:
            source = code(helpers) + "\n\n" + source
        c.boss_spell(key, entry, source, hint)

    spell("p_ada_cvicne", "cvicne", "ARCANE", "const damage = 10; // [EDIT]", "damage",
          ("Kouzlo zraní podle damage. Kolik poškození tě nezraní? Čas stojí, nikam nespěchej.",
           "The spell hurts by its damage. How much damage won't hurt you? Time is stopped, no rush."))

    # Strážce Typů: proměnné a výpočty
    spell("r1_tlak", "tlak", "EARTH", """
        const stit = 3; // [EDIT]
        const damage = Math.trunc(100 / stit); // [EDIT]
    """, "damage", ("Math.trunc uřízne desetinnou část. Čím větší dělitel, tím slabší rána. Cíl jde přesměrovat na strazce.",
                    "Math.trunc cuts the fraction off. A bigger divisor means a weaker hit. You can redirect the target to strazce."),
          target="edit", guardian=True)
    spell("r1_naboj", "naboj", "FIRE", """
        const levy = 10; // [EDIT]
        const pravy = 12; // [EDIT]
        const damage = Math.trunc(240 / Math.max(1, levy)) + Math.trunc(240 / Math.max(1, pravy));
        let cil = t; // [EDIT]
        if (damage > 40) cil = t; // přetížený náboj se neodrazí
    """, "damage", ("Náboj s poškozením nad 40 se neodrazí. Nejdřív ho zeslab, pak teprve měň cíl.",
                    "A charge above 40 damage won't reflect. Weaken it first, then change the target."),
          target="cil", guardian=True)
    spell("r1_presnost", "presnost", "LIGHTNING", """
        const vzdalenost = 3.5;
        const zasah = vzdalenost < 5; // [EDIT]
    """, "18", ("Buď změň podmínku zásahu, nebo pošli ránu na strazce.",
                "Either change the hit condition or send the strike to strazce."),
          hit="zasah", target="edit", guardian=True)
    spell("r1_obr", "obr", "FIRE", "const rana = 25; // [EDIT]", "rana",
          ("Která proměnná nese sílu rány? Cíl jde přesměrovat na strazce.",
           "Which variable carries the strength of the blow? You can redirect the target to strazce."),
          target="edit", guardian=True)

    # Dvouhlavý Vlk: podmínky
    spell("r2_kousnuti", "kousnuti", "EARTH", """
        const vzdalenost = 6.0;
        const zivoty = 40;
        const zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
    """, "20", ("U || k zásahu stačí jedna splněná podmínka.", "With || one true condition is enough to hit."), hit="zasah")
    spell("r2_obe_hlavy", "skok", "LIGHTNING", """
        const stit = false;
        const blizko = true;
        const zasah = !(stit && blizko); // [EDIT]
    """, "25", ("Vykřičník obrací výsledek podmínky v závorce.", "The exclamation mark flips the condition in the brackets."), hit="zasah")
    spell("r2_vyti", "vyti", "ICE", """
        const mesic = 2; // 0 nov, 1 čtvrť, 2 úplněk
        let damage = 0;
        switch (mesic) {
            case 0:
                damage = 5;
                break;
            case 1:
                damage = 10;
                break;
            case 2:
                damage = 30; // [EDIT]
            default:
                damage += 5;
        }
    """, "damage", ("Za case 2 chybí break, takže se pokračuje do default.", "Case 2 has no break, so it carries on into default."))

    # Lavinový Golem: cykly
    spell("r3_lavina", "lavina", "EARTH", """
        let damage = 0;
        for (let i = 0; i <= 4; i++) { // [EDIT]
            damage += 6;
        }
    """, "damage", ("Kolikrát cyklus proběhne? Podívej se na začátek a na podmínku.", "How many times does the loop run? Look at its start and condition."))
    spell("r3_otresy", "otresy", "LIGHTNING", """
        let damage = 0;
        for (let r = 0; r < 3; r++) {
            for (let k = 0; k < 3; k++) { // [EDIT]
                damage += 3;
            }
        }
    """, "damage", ("Vnitřní cyklus běží celý při každém průchodu vnějšího.", "The inner loop runs fully on every pass of the outer one."))
    spell("r3_valouny", "valouny", "EARTH", """
        let damage = 0;
        let vyska = 10;
        while (vyska > 0) {
            damage += 4;
            vyska -= 2; // [EDIT]
        }
    """, "damage", ("Čím rychleji výška klesá, tím méně balvanů spadne.", "The faster the height drops, the fewer boulders fall."))

    # Archivář: funkce
    spell("r4_katalog", "katalog", "ARCANE", "const damage = svazky(6); // [EDIT]", "damage",
          ("Funkce volá sama sebe a za každou polici přidá 4. Kolik polic jí dáš?",
           "The function calls itself and adds 4 for every shelf. How many shelves do you give it?"),
          helpers="""
              function svazky(police) {
                  if (police === 0) return 0;
                  return 4 + svazky(police - 1);
              }
          """)
    spell("r4_odkaz", "odkaz", "FIRE", """
        let damage = 24;
        oslab(damage); // [EDIT]
    """, "damage", ("oslab vrací novou hodnotu, ale kouzlo ji zahodí.", "oslab returns a new value, but the spell throws it away."),
          helpers="""
              function oslab(sila) {
                  return 0;
              }
          """)
    spell("r4_pretizeni", "pretizeni", "LIGHTNING", "const damage = uder(10); // [EDIT]", "damage",
          ("Druhý parametr má výchozí hodnotu 3. Volající mu může dát jinou.",
           "The second parameter defaults to 3. The caller can pass a different one."),
          helpers="""
              function uder(sila, nasobek = 3) {
                  return sila * nasobek;
              }
          """)

    # Hydra: pole a řetězce
    spell("r5_hlavy", "hlavy", "ICE", """
        const kousnuti = [6, 8, 10];
        let damage = 0;
        for (let i = 0; i < 3; i++) { // [EDIT]
            damage += kousnuti[i];
        }
    """, "damage", ("Kolik hlav cyklus projde?", "How many heads does the loop visit?"))
    spell("r5_jed", "jed", "EARTH", """
        const dech = "sssss"; // [EDIT]
        const damage = dech.length * 5;
    """, "damage", ("Síla dechu roste s délkou řetězce.", "The breath grows with the length of the string."))
    spell("r5_utoky", "utoky", "LIGHTNING", """
        const udery = [7];
        udery.push(9); // [EDIT]
    """, "udery[0] + udery[1]", ("Kouzlo čte dvě položky. Co je v nich po push?", "The spell reads two entries. What is in them after push?"))

    # Stín Dangling: sdílené hodnoty, undefined a null
    spell("r6_halda", "halda", "FIRE", """
        const rany = [5, 7, 9];
        const zaloha = [0, 0, 0];
        const vybrane = rany; // [EDIT]
        let damage = 0;
        for (const rana of vybrane) {
            damage += rana;
        }
    """, "damage", ("vybrane je jen druhé jméno pro některé pole. Pro které?", "vybrane is just a second name for one of the arrays. Which one?"))
    spell("r6_presun", "presun", "LIGHTNING", """
        const uder = { sila: 25 };
        const zbytek = { sila: 0 };
        const vybrany = uder; // [EDIT]
    """, "vybrany.sila", ("Poškození se čte z objektu, na který ukazuje jméno vybrany.", "The damage is read from the object the name vybrany refers to."))
    spell("r6_stin", "stin", "ARCANE", """
        const rana = { sila: 18 };
        const p = rana; // [EDIT]
        const damage = p?.sila ?? 0;
    """, "damage", ("?. a ?? si poradí i s prázdnou hodnotou.", "?. and ?? cope with an empty value too."))

    # Rytíř Dědičnosti: objekty a třídy
    spell("r7_dedictvi", "dedictvi", "FIRE", "const rytir = new Dedic();", "rytir.rana()",
          ("Dědic volá metodu předka přes super a něco s ní udělá.", "The heir calls the parent's method through super and does something with it."),
          helpers="""
              class Predek {
                  rana() {
                      return 6;
                  }
              }

              class Dedic extends Predek {
                  rana() {
                      return super.rana() * 3; // [EDIT]
                  }
              }
          """)
    spell("r7_pancir", "pancir", "EARTH", "const p = new Pancir(9); // [EDIT]", "p.naraz()",
          ("Konstruktor si uloží počet plátů a náraz ho zdvojnásobí.", "The constructor stores the plate count and the charge doubles it."),
          helpers="""
              class Pancir {
                  constructor(pocet) {
                      this.platy = pocet;
                  }

                  naraz() {
                      return this.platy * 2;
                  }
              }
          """)
    spell("r7_uder", "uder", "LIGHTNING", "const u = new Kopi(); // [EDIT]", "u.sila()",
          ("Která metoda sila se zavolá, záleží na tom, jaký objekt vytvoříš.", "Which sila method runs depends on the object you create."),
          helpers="""
              class Utok {
                  sila() {
                      return 0;
                  }
              }

              class Kopi extends Utok {
                  sila() {
                      return 20;
                  }
              }
          """)

    # Generický Mág: funkce jako hodnoty
    spell("r8_lambda", "pujcka", "LIGHTNING", """
        let nasobek = 4;
        const uder = (x) => x * nasobek;
        nasobek = 5; // [EDIT]
    """, "uder(4)", ("Šipková funkce čte nasobek až ve chvíli volání.", "The arrow function reads nasobek only when it is called."))
    spell("r8_mapa", "mapa", "FIRE", """
        const runy = [12, 9];
        const damage = runy.reduce((soucet, runa) => soucet + runa, 0); // [EDIT]
    """, "damage", ("Tady reduce sčítá sílu všech run. Druhý argument nastaví počáteční hodnotu součtu.", "Here reduce adds up the runes’ power. Its second argument sets the initial total."))
    spell("r8_sablona", "sablona", "ARCANE", """
        const zdvoj = (sila) => sila * 2;
        const pouzij = (kouzlo, sila) => kouzlo(sila);
        const damage = Math.trunc(pouzij(zdvoj, 9.5)); // [EDIT]
    """, "damage", ("pouzij dostane funkci a hodnotu. Obojí si vybíráš ty.", "pouzij takes a function and a value. You choose both."))

    # Undefined Behavior: chyby
    spell("r9_nahoda", "nahoda", "ARCANE", "const sila = 14; // [EDIT]", "sila * 2",
          ("Poškození je dvojnásobek síly.", "The damage is twice the strength."))
    spell("r9_preteceni", "preteceni", "LIGHTNING", """
        const rany = [5, 6, 7];
        const damage = rany[2] * 3; // [EDIT]
    """, "damage", ("Za koncem pole je undefined a s ním se počítat nedá. Vyber rozumné číslo.", "Past the end of an array there is undefined, which can't be counted with. Pick a sensible number."))
    spell("r9_vyjimka", "vyjimka", "FIRE", """
        let damage = 0;
        try {
            damage = utok(9); // [EDIT]
        } catch (chyba) {
            damage = 0;
        }
    """, "damage", ("Při jakém argumentu vyhodí utok chybu? V catch se pak poškození nastaví na nulu.", "Which argument makes utok throw? The catch block then sets the damage to zero."),
          helpers="""
              function utok(x) {
                  if (x > 10) throw new Error("příliš silné");
                  return x * 3;
              }
          """)
