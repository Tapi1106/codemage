"""Kouzla bossů v C#. Značky [EDIT] označují řádky, které stojí za úpravu.

Každé kouzlo drží cíl na hráči pojistka (while na konci), dokud je v programu chyba z látky oblasti.
"""
from boss_hints import HINTS
from kit import code


def fill(lang):
    lang.boss_spell("p_ada_cvicne", "Cvicne", code("""
        Spell Cvicne(Target cil) {
            int sila = 10; // [EDIT]
            return new Spell { Hit = true, Damage = sila, Element = Element.Arcane, Target = cil };
        }
    """), ("Nastav sila na nulu.", "Set sila to zero."))

    def spell(key, entry, element, body, damage, note, lock, *, hint=None, hit="true", helpers=""):
        """lock je podmínka pojistky, note ji vysvětlí hráči."""
        statements = "".join(f"    {line}\n" for line in code(body).splitlines())
        source = (f"Spell {entry}(Target cil, Target strazce) {{\n{statements}"
                  "    Target smer = cil; // [EDIT]\n"
                  f"    var s = new Spell {{ Hit = {hit}, Damage = {damage}, Element = Element.{element}, Target = smer }};\n"
                  f"    // pojistka: {note}\n"
                  f"    while (s.Target == strazce && {lock}) s.Target = cil;\n"
                  "    return s;\n}\n")
        if helpers:
            source += "\n" + code(helpers)
        lang.boss_spell(key, entry, source, hint or HINTS[key])

    spell("r1_tlak", "Tlak", "Earth", """
        int stit = 3; // [EDIT]
        int sila = 100 / stit; // [EDIT]
    """, "sila", "dokud po dělení zbývá zbytek, vrací se tlak na tebe", "100 % stit != 0")
    spell("r1_naboj", "Naboj", "Fire", """
        int levy = 10; // [EDIT]
        int pravy = 12; // [EDIT]
        int sila = 240 / Math.Max(1, levy) + 240 / Math.Max(1, pravy);
    """, "sila", "dokud je náboj přetížený (víc než 40), vrací se na tebe", "sila > 40")
    spell("r1_presnost", "Presnost", "Lightning", """
        double vzdalenost = 7 / 2; // [EDIT] má to být 3.5
        bool zasah = vzdalenost < 5; // [EDIT]
    """, "18", "dokud je vzdálenost změřená nepřesně, vrací se rána na tebe", "vzdalenost < 3.5", hit="zasah")
    spell("r1_obr", "Obr", "Fire", """
        int zaklad = 2147483600;
        int rana = 25; // [EDIT]
        int sila = zaklad + rana - zaklad;
        int rezerva = int.MaxValue - zaklad - rana; // kolik zbývá do největšího intu
    """, "sila", "dokud má Obr rezervu větší než 10, vrací se na tebe", "rezerva > 10")

    spell("r2_kousnuti", "Kousnuti", "Earth", """
        double vzdalenost = 6.0;
        int zivoty = 40;
        bool zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
        bool daleko = vzdalenost < 5; // [EDIT] stojíš dál než 5 sáhů?
    """, "20", "dokud nejsi daleko, vrací se kousnutí na tebe", "!daleko", hit="zasah")
    spell("r2_obe_hlavy", "Skok", "Lightning", """
        bool stit = false;
        bool blizko = true;
        bool zasah = !(stit && blizko); // [EDIT]
        bool volno = !stit && !blizko; // [EDIT] má znamenat totéž co !(stit && blizko)
    """, "25", "dokud není volno, vrací se skok na tebe", "!volno", hit="zasah")
    spell("r2_vyti", "Vyti", "Ice", """
        int mesic = 2; // 0 nov, 1 čtvrť, 2 úplněk
        int sila = mesic switch {
            0 => 5,
            1 => 10,
            2 => 35, // [EDIT]
            _ => 5
        };
        bool klid = mesic switch {
            0 => true,
            1 => true, // [EDIT]
            _ => false
        };
    """, "sila", "dokud měsíc nepřinese klid, vrací se vytí na tebe", "!klid",
          hint=("Výraz switch vybere první větev, která sedí na hodnotu měsíce. Úplněk ve druhém switchi vlastní větev nemá, takže spadne do podtržítka.",
                "A switch expression picks the first arm that matches the moon. The full moon has no arm of its own in the second switch, so it falls into the underscore."))

    spell("r3_lavina", "Lavina", "Earth", """
        int sila = 0;
        for (int i = 0; i <= 4; i++) { // [EDIT] čtyři balvany po šesti
            sila += 6;
        }
    """, "sila", "balvan navíc strhne lavinu zpátky na tebe", "sila > 24")
    lang.boss_spell("r3_otresy", "Otresy", code("""
        Spell Otresy(Target cil, Target strazce) {
            Target smer = cil; // [EDIT]
            var s = new Spell { Hit = true, Damage = 0, Element = Element.Lightning, Target = smer };
            for (int r = 0; r < 3; r++) {
                for (int k = 0; k < 3; k++) { // [EDIT]
                    s.Damage += 3;
                    // pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
                    while (s.Target == strazce && k == 2) s.Target = cil;
                }
            }
            return s;
        }
    """), HINTS["r3_otresy"])
    spell("r3_valouny", "Valouny", "Earth", """
        int sila = 0;
        int vyska = 10;
        while (vyska > 0) {
            sila += 4;
            vyska -= 2; // [EDIT]
        }
    """, "sila", "dokud valoun neskončí pod nulou, vrací se na tebe", "vyska >= 0")

    spell("r4_katalog", "Katalog", "Arcane", "int sila = Svazky(6); // [EDIT]", "sila",
          "dokud je katalog silnější než 20, vrací se na tebe", "sila > 20", helpers="""
              int Svazky(int police) {
                  if (police == 0) return 0;
                  return 4 + Svazky(police - 1);
              }
          """)
    spell("r4_odkaz", "Odkaz", "Fire", """
        int sila = 24; // [EDIT]
        Oslab(sila); // [EDIT]
    """, "sila", "dokud je kletba silnější než 20, vrací se na tebe", "sila > 20",
          hint=("Oslab ránu opravdu zeslabí, ale jen svou vlastní kopii čísla. Které slovo předá původní proměnnou? Patří do hlavičky metody i do volání.",
                "Oslab does weaken the blow, but only its own copy of the number. Which word passes the original variable? It belongs in both the method header and the call."),
          helpers="""
              void Oslab(int sila) { // [EDIT]
                  sila -= 10;
              }
          """)
    spell("r4_pretizeni", "Pretizeni", "Lightning", "int sila = Uder(10); // [EDIT]", "sila",
          "dokud je kletba silnější než 20, vrací se na tebe", "sila > 20", helpers="""
              int Uder(int sila) { return sila * 3; }
              int Uder(double sila) { return 12; }
          """)

    spell("r5_hlavy", "Hlavy", "Ice", """
        int[] kousnuti = {6, 8, 10};
        int sila = 0;
        for (int i = 0; i < 3; i++) sila += kousnuti[i]; // [EDIT]
        int vudce = kousnuti[1]; // [EDIT] vede poslední hlava
    """, "sila", "dokud nevede hlava se silou 10, vrací se útok na tebe", "vudce < 10")
    spell("r5_jed", "Jed", "Earth", 'string dech = "sssss"; // [EDIT]', "dech.Length * 5",
          "dech se stejným prvním a posledním písmenem se vrací na tebe", "dech[0] == dech[dech.Length - 1]")
    spell("r5_utoky", "Utoky", "Lightning", """
        var udery = new List<int>();
        udery.Add(7); // [EDIT]
        udery.Add(9); // [EDIT]
    """, "udery[0] + udery[1]", "dokud je první úder slabší než druhý, vrací se na tebe", "udery[0] < udery[1]")

    spell("r6_halda", "Halda", "Fire", """
        int[] puvodni = {7, 7, 9};
        int[] kopie = puvodni.ToArray();
        int[] rany = puvodni; // [EDIT] originál má zůstat celý
        rany[0] = 5;
    """, "rany[0] + rany[1] + rany[2]", "dokud se s ranami změnil i originál, vrací se na tebe", "puvodni[0] != 7", hint=HINTS["r6_halda_kopie"])
    spell("r6_presun", "Presun", "Lightning", """
        int? odemceno = null; // [EDIT]
        int zamek = odemceno ?? 3;
    """, "25", "dokud zámek není nula, vrací se úder na tebe", "zamek != 0",
          hint=("null znamená, že hodnota chybí, a ?? za ni dosadí náhradu. Nula je naopak hodnota jako každá jiná. Co musí proměnná obsahovat, aby se náhrada nepoužila?",
                "null means the value is missing, and ?? puts a fallback in its place. Zero, on the other hand, is a value like any other. What must the variable hold so that the fallback is not used?"))
    spell("r6_stin", "Stin", "Arcane", """
        int[] rana = {18};
        int[] zamek = {0};
        int[] odkaz = rana; // [EDIT] má ukazovat na zámek
        odkaz[0] = 18;
    """, "rana[0]", "dokud je v zámku nula, vrací se rána na tebe", "zamek[0] == 0")

    spell("r7_dedictvi", "Dedictvi", "Fire", "Predek rytir = new Dedic();", "rytir.Rana()",
          "dokud dědic přeroste předka (6) víc než dvakrát, vrací se na tebe", "rytir.Rana() > 12", helpers="""
              class Predek {
                  public virtual int Rana() { return 6; }
              }
              class Dedic : Predek {
                  public override int Rana() {
                      return base.Rana() * 3; // [EDIT]
                  }
              }
          """)
    spell("r7_pancir", "Naraz", "Earth", "var p = new Pancir(9, false); // [EDIT]", "p.Sila",
          "dokud je pancíř pevný, vrací se náraz na tebe", "p.JePevny", helpers="""
              class Pancir {
                  private int platy;
                  private bool pevny = true;
                  public Pancir(int pocet, bool pevny) {
                      platy = pocet;
                      pevny = pevny; // [EDIT] má změnit pancíř, ne parametr
                  }
                  public int Sila => platy * 2;
                  public bool JePevny => pevny;
              }
          """)
    spell("r7_uder", "Uder", "Lightning", "Utok zbran = new Kopi();", "zbran.Sila()",
          "dokud zbraň neposlechne, vrací se úder na tebe", "!zbran.Poslusny()", helpers="""
              class Utok {
                  public int Sila() { return 20; }
                  public virtual bool Poslusny() { return false; }
              }
              class Kopi : Utok {
                  public bool Poslusny() { return true; } // [EDIT] má přepsat metodu předka
              }
          """)

    spell("r8_lambda", "Lambda", "Lightning", """
        int nasobek = 4;
        Func<int, int> uder = x => x * nasobek;
        nasobek = 5; // [EDIT]
    """, "uder(4)", "dokud lambda násobí víc než čtyřmi, vrací se úder na tebe", "uder(1) > 4")
    spell("r8_mapa", "Mapa", "Fire", """
        int[] runy = {9, 12};
        int vudce = runy.OrderBy(x => x).First(); // [EDIT] má vést nejsilnější runa
    """, "runy.Sum()", "dokud nevede runa se silou 12, vrací se kouzlo na tebe", "vudce != 12")
    spell("r8_sablona", "Sablona", "Arcane", "double klic = Predano(1) / 2; // [EDIT] má vyjít 0.5", "Predano(19)",
          "dokud z klíče nic nezbylo, vrací se kouzlo na tebe", "klic == 0", helpers="T Predano<T>(T sila) { return sila; }")

    spell("r9_nahoda", "Nahoda", "Arcane", """
        int sila = Zdroj(14); // [EDIT]
        int klic = 0;
        try {
            klic = Zdroj(-14); // [EDIT]
        } catch (ArgumentException) {
            klic = 0; // chyba se tiše ztratí
        }
    """, "sila", "dokud je klíč prázdný, vrací se rána na tebe", "klic == 0", helpers="""
              int Zdroj(int x) {
                  if (x < 0) throw new ArgumentException("záporná síla");
                  return x * 2;
              }
          """)
    spell("r9_preteceni", "Preteceni", "Lightning", """
        int[] rany = {5, 6, 7};
        int nejvic = 0;
        for (int i = 0; i < 2; i++) { // [EDIT] má projít všechny rány
            nejvic = Math.Max(nejvic, rany[i]);
        }
    """, "rany[2] * 3", "dokud se nenašla nejsilnější rána, vrací se na tebe", "nejvic < 7")
    spell("r9_vyjimka", "Vyjimka", "Fire", """
        int sila = Utok(9); // [EDIT]
        bool zamek = true;
        try {
            Utok(9); // [EDIT] pokusný útok má selhat
        } catch (ArgumentOutOfRangeException) {
            zamek = false;
        }
    """, "sila", "dokud je zamčeno, vrací se útok na tebe", "zamek", helpers="""
              int Utok(int x) {
                  if (x > 10) throw new ArgumentOutOfRangeException("x");
                  return x * 3;
              }
          """)
