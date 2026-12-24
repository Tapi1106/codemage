"""Kouzla bossů v C#. Značky [EDIT] označují řádky přístupné hráči."""
from kit import code


def fill(lang):
    def spell(key, entry, element, body, damage, hint, *, hit="true",
              target="cil", guardian=False, helpers=""):
        args = "Target cil, Target strazce" if guardian else "Target cil"
        statements = "".join(f"    {line}\n" for line in code(body).splitlines())
        source = (f"Spell {entry}({args}) {{\n{statements}"
                  f"    return new Spell {{ Hit = {hit}, Damage = {damage}, "
                  f"Element = Element.{element}, Target = {target} }};\n}}\n")
        if helpers:
            source += "\n" + code(helpers)
        lang.boss_spell(key, entry, source, hint)

    spell("p_ada_cvicne", "Cvicne", "Arcane", "int sila = 10; // [EDIT]", "sila",
          ("Nastav sila na nulu.", "Set sila to zero."))
    spell("r1_tlak", "Tlak", "Earth", """
        int stit = 3; // [EDIT]
        int sila = 100 / stit; // [EDIT]
        Target smer = cil; // [EDIT]
    """, "sila", ("Při dělení dvou čísel typu int zůstane jen celá část. Cíl můžeš změnit na strážce.",
                  "Dividing two ints leaves only the whole part. You can redirect the hit to the guardian."),
          target="smer", guardian=True)
    spell("r1_naboj", "Naboj", "Fire", """
        int levy = 10; // [EDIT]
        int pravy = 12; // [EDIT]
        int sila = 240 / Math.Max(1, levy) + 240 / Math.Max(1, pravy);
        Target smer = cil; // [EDIT]
        if (sila > 40) smer = cil;
    """, "sila", ("Zvětši dělitele. Poškození nad 40 vždy vrací cíl na tebe.",
                  "Increase the divisors. Damage above 40 always sets the target back to you."),
          target="smer", guardian=True)
    spell("r1_presnost", "Presnost", "Lightning", """
        double vzdalenost = 3.5;
        bool zasah = vzdalenost < 5; // [EDIT]
        Target smer = cil; // [EDIT]
    """, "18", ("Změň mez pro zásah nebo pošli ránu na strážce.",
                "Change the hit threshold or send the strike to the guardian."),
          hit="zasah", target="smer", guardian=True)
    spell("r1_obr", "Obr", "Fire", """
        int zaklad = 2147483600;
        int rana = 25; // [EDIT]
        int sila = zaklad + rana - zaklad;
        Target smer = cil; // [EDIT]
    """, "sila", ("Základ se zase odečte. Které číslo určuje poškození?",
                  "The base is subtracted again. Which number sets the damage?"),
          target="smer", guardian=True)
    spell("r2_kousnuti", "Kousnuti", "Earth", """
        double vzdalenost = 6.0;
        int zivoty = 40;
        bool zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
    """, "20", ("U || k zásahu stačí jedna splněná podmínka.",
                 "With || one true condition is enough to hit."), hit="zasah")
    spell("r2_obe_hlavy", "Skok", "Lightning", """
        bool stit = false;
        bool blizko = true;
        bool zasah = !(stit && blizko); // [EDIT]
    """, "25", ("Vykřičník obrací výsledek podmínky.", "The exclamation mark reverses the condition."), hit="zasah")
    spell("r2_vyti", "Vyti", "Ice", """
        int mesic = 2;
        int sila = mesic switch {
            0 => 5,
            1 => 10,
            2 => 35, // [EDIT]
            _ => 5
        };
    """, "sila", ("Kterou větev vybere měsíc s hodnotou 2?", "Which arm does a moon value of 2 select?"))
    spell("r3_lavina", "Lavina", "Earth", """
        int sila = 0;
        for (int i = 0; i <= 4; i++) { // [EDIT]
            sila += 6;
        }
    """, "sila", ("Změň počet průchodů. Počítadlo začíná na nule.", "Change the number of passes. The counter starts at zero."))
    spell("r3_otresy", "Otresy", "Lightning", """
        int sila = 0;
        for (int radek = 0; radek < 3; radek++) {
            for (int krok = 0; krok < 3; krok++) { // [EDIT]
                sila += 3;
            }
        }
    """, "sila", ("Vnitřní cyklus běží znovu pro každý řádek.", "The inner loop runs again for each row."))
    spell("r3_valouny", "Valouny", "Earth", """
        int sila = 0;
        int vyska = 10;
        while (vyska > 0) {
            sila += 4;
            vyska -= 2; // [EDIT]
        }
    """, "sila", ("Větší pokles výšky znamená méně průchodů cyklem.", "A bigger drop in height means fewer loop passes."))
    spell("r4_katalog", "Katalog", "Arcane", "int sila = Svazky(6); // [EDIT]", "sila",
          ("Katalog přičítá čtyři za každou polici.", "The catalogue adds four per shelf."),
          helpers="""
              int Svazky(int police) {
                  if (police == 0) return 0;
                  return 4 + Svazky(police - 1);
              }
          """)
    spell("r4_odkaz", "Odkaz", "Fire", """
        int sila = 24;
        Oslab(sila); // [EDIT]
    """, "sila", ("Oslab teď mění kopii. Uprav volání i parametr na předání přes ref.",
                  "Oslab currently changes a copy. Use ref on both the call and the parameter."),
          helpers="""
              void Oslab(int sila) { // [EDIT]
                  sila = 0;
              }
          """)
    spell("r4_pretizeni", "Pretizeni", "Lightning", "int sila = Uder(10); // [EDIT]", "sila",
          ("Desetinný argument vybere druhou verzi Uder.", "A fractional argument selects the second Uder overload."),
          helpers="""
              int Uder(int sila) { return sila * 3; }
              int Uder(double sila) { return 0; }
          """)
    spell("r5_hlavy", "Hlavy", "Ice", """
        int[] kousnuti = {6, 8, 10}; // [EDIT]
        int sila = 0;
        foreach (int rana in kousnuti) sila += rana;
    """, "sila", ("Foreach sečte všechny rány z pole.", "Foreach adds every strike in the array."))
    spell("r5_jed", "Jed", "Earth", 'string dech = "sssss"; // [EDIT]', "dech.Length * 5",
          ("Sílu určuje délka textu.", "The length of the string sets the strength."))
    spell("r5_utoky", "Utoky", "Lightning", """
        var udery = new List<int>();
        udery.Add(7); // [EDIT]
        udery.Add(9); // [EDIT]
    """, "udery[0] + udery[1]", ("Zachovej dvě položky a uprav jejich sílu.", "Keep both entries and change their strengths."))
    spell("r6_halda", "Halda", "Fire", """
        int[] rany = {5, 7, 9};
        int[] kopie = rany;
        kopie[1] = 7; // [EDIT]
        int sila = 0;
        foreach (int rana in rany) sila += rana;
    """, "sila", ("Obě proměnné ukazují na stejné pole. Druhá položka se změní i v rany.",
                  "Both variables refer to the same array. The second entry changes through either name."))
    spell("r6_presun", "Presun", "Lightning", """
        int? uder = 25; // [EDIT]
        int zbytek = 0;
    """, "uder ?? zbytek", ("Při null použije ?? hodnotu napravo.", "For null, ?? uses the value on its right."))
    spell("r6_stin", "Stin", "Arcane", """
        int[] rany = {18};
        int[] ozvena = rany;
        ozvena[0] = 18; // [EDIT]
    """, "rany[0]", ("Změna přes ozvena se projeví i přes rany.", "Changing the array through ozvena is visible through rany too."))
    spell("r7_dedictvi", "Dedictvi", "Fire", "Predek rytir = new Dedic();", "rytir.Rana()",
          ("Potomek počítá sílu ze základní hodnoty předka.", "The derived class computes its strength from the base value."),
          helpers="""
              class Predek {
                  protected int Odkaz() { return 6; }
                  public virtual int Rana() { return Odkaz(); }
              }
              class Dedic : Predek {
                  public override int Rana() {
                      return Odkaz() * 3; // [EDIT]
                  }
              }
          """)
    spell("r7_pancir", "Naraz", "Earth", "var pancir = new Pancir(9); // [EDIT]", "pancir.Sila",
          ("Počet plátů určuje sílu nárazu.", "The number of plates determines the strength of the impact."),
          helpers="""
              class Pancir {
                  private int platy;
                  public Pancir(int pocet) { platy = pocet; }
                  public int Sila => platy * 2;
              }
          """)
    spell("r7_uder", "Uder", "Lightning", "Utok zbran = new Kopi(); // [EDIT]", "zbran.Sila()",
          ("Základní Utok má nulovou sílu. Kopí metodu přepisuje.", "The base Utok has zero strength. The spear overrides the method."),
          helpers="""
              class Utok {
                  public virtual int Sila() { return 0; }
              }
              class Kopi : Utok {
                  public override int Sila() { return 20; }
              }
          """)
    spell("r8_lambda", "Lambda", "Lightning", """
        int nasobek = 4;
        Func<int, int> uder = x => x * nasobek;
        nasobek = 5; // [EDIT]
    """, "uder(4)", ("Lambda čte proměnnou nasobek až ve chvíli, kdy ji zavoláš.", "The lambda reads the variable nasobek only when you call it."))
    spell("r8_mapa", "Mapa", "Fire", """
        int[] runy = {12, 9};
        int sila = runy.Where(x => x > 0).Sum(); // [EDIT]
    """, "sila", ("Podmínka ve Where vybírá runy, které se sečtou.", "The condition in Where selects the runes to sum."))
    spell("r8_sablona", "Sablona", "Arcane", "double sila = Predano(19.0); // [EDIT]", "(int)sila",
          ("Generická metoda vrátí zadanou hodnotu beze změny.", "The generic method returns its argument unchanged."),
          helpers="T Predano<T>(T sila) { return sila; }")
    spell("r9_nahoda", "Nahoda", "Arcane", "int sila = 14; // [EDIT]", "sila * 2",
          ("Výsledek je dvojnásobek nastavené síly.", "The result is twice the assigned strength."))
    spell("r9_preteceni", "Preteceni", "Lightning", """
        int[] rany = {5, 6, 7};
        int sila = 0;
        try {
            sila = rany[2] * 3; // [EDIT]
        } catch (IndexOutOfRangeException) {
            sila = 0;
        }
    """, "sila", ("Při přístupu mimo pole převezme řízení catch.", "The catch block takes over if the index is outside the array."))
    spell("r9_vyjimka", "Vyjimka", "Fire", """
        int sila = 0;
        try {
            sila = Utok(9); // [EDIT]
        } catch (ArgumentOutOfRangeException) {
            sila = 0;
        }
    """, "sila", ("Pro argument nad deset metoda vyhodí výjimku.", "An argument above ten makes the method throw."),
          helpers="""
              int Utok(int x) {
                  if (x > 10) throw new ArgumentOutOfRangeException("x");
                  return x * 3;
              }
          """)
