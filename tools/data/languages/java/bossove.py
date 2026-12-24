"""Kouzla Strážce Typů až po Jádro, včetně Adiny zkoušky."""
from kit import code


def fill(lang):
    lang.boss_spell("p_ada_cvicne", "cvicne", code("""
        Spell cvicne(Target t) {
            int sila = 10; // [EDIT]
            return new Spell(true, sila, Element.ARCANE, t);
        }
    """), ("Sniž sílu cvičné střely.", "Reduce the practice bolt's power."))

    lang.boss_spell("r1_naboj", "naboj", code("""
        Spell naboj(Target t, Target strazce) {
            int levy = 10; // [EDIT]
            int pravy = 12; // [EDIT]
            int sila = 240 / Math.max(1, levy) + 240 / Math.max(1, pravy);
            Target cil = t; // [EDIT]
            if (sila > 40) {
                cil = t;
            }
            return new Spell(true, sila, Element.FIRE, cil);
        }
    """), ("Větší dělitel zmenší náboj. Nad 40 si náboj cíl přepíše zpátky, takže na strážce ho obrátíš jen slabší.", "A larger divisor weakens the charge. Above 40 the charge resets its target, so only a weaker one can be turned on the guardian."))

    lang.boss_spell("r1_obr", "obr", code("""
        Spell obr(Target t, Target strazce) {
            int zaklad = 2147483600;
            int rana = 25; // [EDIT]
            int sila = zaklad + rana - zaklad;
            Target cil = t; // [EDIT]
            return new Spell(true, sila, Element.FIRE, cil);
        }
    """), ("Velká hodnota je jen základ. Sleduj malý přírůstek.", "The large value is a baseline. Trace the small increment."))

    lang.boss_spell("r1_presnost", "presnost", code("""
        Spell presnost(Target t, Target strazce) {
            double vzdalenost = 3.5;
            boolean zasah = vzdalenost < 5; // [EDIT]
            int sila = 18;
            Target cil = t; // [EDIT]
            return new Spell(zasah, sila, Element.LIGHTNING, cil);
        }
    """), ("Podmínka rozhoduje, jestli střela zasáhne.", "The condition decides whether the bolt hits."))

    lang.boss_spell("r1_tlak", "tlak", code("""
        Spell tlak(Target t, Target strazce) {
            int stit = 3; // [EDIT]
            int sila = 100 / stit; // [EDIT]
            Target cil = t; // [EDIT]
            return new Spell(true, sila, Element.EARTH, cil);
        }
    """), ("Tlak je 100 děleno štítem, obě čísla jsou celá. Cíl lze také obrátit na strážce.", "The pressure is 100 divided by the shield, both whole numbers. The target can also be turned on the guardian."))

    lang.boss_spell("r2_kousnuti", "kousnuti", code("""
        Spell kousnuti(Target t) {
            double vzdalenost = 6.0;
            int zivoty = 40;
            boolean zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
            int sila = 20;
            return new Spell(zasah, sila, Element.EARTH, t);
        }
    """), ("Stačí jeden pravdivý důvod a vlk kousne.", "A single true condition makes the wolf bite."))

    lang.boss_spell("r2_obe_hlavy", "skok", code("""
        Spell skok(Target t) {
            boolean stit = false;
            boolean blizko = true;
            boolean zasah = !(stit && blizko); // [EDIT]
            int sila = 25;
            return new Spell(zasah, sila, Element.LIGHTNING, t);
        }
    """), ("Vnější vykřičník obrací výsledek podmínky.", "The outer exclamation mark reverses the condition."))

    lang.boss_spell("r2_vyti", "vyti", code("""
        Spell vyti(Target t) {
            int mesic = 2;
            int sila = switch (mesic) {
                case 0 -> 5;
                case 1 -> 10;
                case 2 -> 35; // [EDIT]
                default -> 5;
            };
            return new Spell(true, sila, Element.ICE, t);
        }
    """), ("Uprav větev, kterou vybere úplněk.", "Adjust the branch selected at full moon."))

    lang.boss_spell("r3_lavina", "lavina", code("""
        Spell lavina(Target t) {
            int sila = 0;
            for (int i = 0; i <= 4; i++) { // [EDIT]
                sila += 6;
            }
            return new Spell(true, sila, Element.EARTH, t);
        }
    """), ("Počítá se i průchod na horní mezi.", "The iteration at the upper bound also counts."))

    lang.boss_spell("r3_otresy", "otresy", code("""
        Spell otresy(Target t) {
            int sila = 0;
            for (int radek = 0; radek < 3; radek++) {
                for (int sloup = 0; sloup < 3; sloup++) { // [EDIT]
                    sila += 3;
                }
            }
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
    """), ("Vnitřní cyklus běží znovu pro každou řadu.", "The inner loop starts again for each row."))

    lang.boss_spell("r3_valouny", "valouny", code("""
        Spell valouny(Target t) {
            int sila = 0;
            int vyska = 10;
            while (vyska > 0) {
                sila += 4;
                vyska -= 2; // [EDIT]
            }
            return new Spell(true, sila, Element.EARTH, t);
        }
    """), ("Čím rychleji výška klesne k nule, tím méně ran vznikne.", "The faster the height falls to zero, the fewer blows land."))

    lang.boss_spell("r4_katalog", "katalog", code("""
        Spell katalog(Target t) {
            int sila = svazky(6); // [EDIT]
            return new Spell(true, sila, Element.ARCANE, t);
        }
        
        int svazky(int police) {
            if (police <= 0) {
                return 0;
            }
            return 4 + svazky(police - 1);
        }
    """), ("Počet polic rozhoduje, jak hluboko metoda sestoupí.", "The shelf count determines the recursion depth."))

    lang.boss_spell("r4_odkaz", "odkaz", code("""
        Spell odkaz(Target t) {
            int sila = 24;
            sila = oslab(sila); // [EDIT]
            return new Spell(true, sila, Element.FIRE, t);
        }
        
        int oslab(int sila) {
            return sila;
        }
    """), ("Změna parametru se projeví venku teprve přes návrat.", "A parameter change needs a return value to affect the caller."))

    lang.boss_spell("r4_pretizeni", "pretizeni", code("""
        Spell pretizeni(Target t) {
            int sila = uder(10); // [EDIT]
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
        
        int uder(int sila) {
            return sila * 3;
        }
        
        int uder(double sila) {
            return 0;
        }
    """), ("Celé a desetinné číslo vyberou jinou metodu.", "An integer and a decimal select different methods."))

    lang.boss_spell("r5_hlavy", "hlavy", code("""
        Spell hlavy(Target t) {
            int[] kousnuti = {6, 8, 10};
            int sila = 0;
            for (int i = 0; i < kousnuti.length; i++) { // [EDIT]
                sila += kousnuti[i];
            }
            return new Spell(true, sila, Element.ICE, t);
        }
    """), ("Každý průchod přidá sílu jedné hlavy.", "Each iteration adds the force from one head."))

    lang.boss_spell("r5_jed", "jed", code("""
        Spell jed(Target t) {
            String dech = "sssss"; // [EDIT]
            int sila = dech.length() * 5;
            return new Spell(true, sila, Element.EARTH, t);
        }
    """), ("Jed se počítá podle délky dechu.", "The poison depends on the length of the hiss."))

    lang.boss_spell("r5_utoky", "utoky", code("""
        Spell utoky(Target t) {
            ArrayList<Integer> udery = new ArrayList<>();
            udery.add(7);
            udery.add(9); // [EDIT]
            int sila = udery.get(0) + udery.get(1);
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
    """), ("Druhou hodnotu můžeš zmenšit a seznam ponechat stejně dlouhý.", "You can weaken the second value while keeping the list the same size."))

    lang.boss_spell("r6_halda", "halda", code("""
        Spell halda(Target t) {
            int[] rany = {5, 7, 9}; // [EDIT]
            int[] odkaz = rany;
            int sila = 0;
            for (int rana : odkaz) {
                sila += rana;
            }
            return new Spell(true, sila, Element.FIRE, t);
        }
    """), ("Obě jména ukazují na stejné pole.", "Both names point to the same array."))

    lang.boss_spell("r6_presun", "presun", code("""
        Spell presun(Target t) {
            int[] uder = {25};
            int[] zbytek = {0};
            int[] odkaz = uder; // [EDIT]
            int sila = odkaz[0];
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
    """), ("Odkaz může převzít jedno ze dvou připravených polí.", "The reference can take either of the prepared arrays."))

    lang.boss_spell("r6_stin", "stin", code("""
        Spell stin(Target t) {
            String znamenko = new String("rana");
            boolean zasah = znamenko.equals("rana"); // [EDIT]
            int sila = 18;
            return new Spell(zasah, sila, Element.ARCANE, t);
        }
    """), ("Zaměř se na rozdíl mezi shodným textem a shodným odkazem.", "Consider the difference between equal text and identical references."))

    lang.boss_spell("r7_dedictvi", "dedictvi", code("""
        Spell dedictvi(Target t) {
            Predek bojovnik = new Dedic();
            int sila = bojovnik.rana();
            return new Spell(true, sila, Element.FIRE, t);
        }
        
        class Predek {
            int zaklad() { return 6; }
            int rana() { return zaklad(); }
        }
        
        class Dedic extends Predek {
            @Override
            int rana() {
                return zaklad() * 3; // [EDIT]
            }
        }
    """), ("Potomek přepisuje metodu předka.", "The subclass overrides the ancestor's method."))

    lang.boss_spell("r7_pancir", "pancir", code("""
        Spell pancir(Target t) {
            Pancir pancir = new Pancir(9); // [EDIT]
            int sila = pancir.naraz();
            return new Spell(true, sila, Element.EARTH, t);
        }
        
        class Pancir {
            private int platy;
        
            Pancir(int platy) { this.platy = platy; }
        
            int naraz() { return platy * 2; }
        }
    """), ("Konstruktor dostává počet plátů.", "The constructor receives the number of plates."))

    lang.boss_spell("r7_uder", "uder", code("""
        Spell uder(Target t) {
            Utok zbran = new Kopi(); // [EDIT]
            int sila = zbran.sila();
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
        
        interface Utok {
            int sila();
        }
        
        class Kopi implements Utok {
            public int sila() { return 20; }
        }
        
        class Hole implements Utok {
            public int sila() { return 0; }
        }
    """), ("Připravené zbraně plní stejnou smlouvu, ale dávají jiný úder.", "The available weapons follow the same contract but strike differently."))

    lang.boss_spell("r8_lambda", "lambda", code("""
        Spell lambda(Target t) {
            int nasobek = 5; // [EDIT]
            Function<Integer, Integer> uder = x -> x * nasobek;
            int sila = uder.apply(4);
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
    """), ("Lambda používá násobek, který se po deklaraci nemění.", "The lambda captures a multiplier that stays fixed after its declaration."))

    lang.boss_spell("r8_mapa", "mapa", code("""
        Spell mapa(Target t) {
            List<Integer> runy = List.of(12, 9);
            int sila = runy.stream().filter(x -> x > 0).mapToInt(x -> x).sum(); // [EDIT]
            return new Spell(true, sila, Element.FIRE, t);
        }
    """), ("Změň, které runy projdou filtrem proudu.", "Change which runes pass the stream filter."))

    lang.boss_spell("r8_sablona", "sablona", code("""
        Spell sablona(Target t) {
            CelaRunka<Integer> runa = new CelaRunka<>(19); // [EDIT]
            int sila = runa.hodnota();
            return new Spell(true, sila, Element.ARCANE, t);
        }
        
        class CelaRunka<T> {
            T sila;

            CelaRunka(T sila) {
                this.sila = sila;
            }

            T hodnota() {
                return sila;
            }
        }
    """), ("Typový parametr určuje typ uložené hodnoty.", "The type parameter determines the type of the stored value."))

    lang.boss_spell("r9_nahoda", "nahoda", code("""
        Spell nahoda(Target t) {
            int sila;
            try {
                sila = zdroj(14); // [EDIT]
            } catch (IllegalArgumentException chyba) {
                sila = 0;
            }
            return new Spell(true, sila, Element.ARCANE, t);
        }
        
        int zdroj(int sila) {
            if (sila < 0) {
                throw new IllegalArgumentException("sila");
            }
            return sila * 2;
        }
    """), ("Zdroj odmítá zápornou sílu výjimkou.", "The source rejects negative power with an exception."))

    lang.boss_spell("r9_preteceni", "preteceni", code("""
        Spell preteceni(Target t) {
            int[] rany = {5, 6, 7};
            int sila;
            try {
                sila = rany[2] * 3; // [EDIT]
            } catch (ArrayIndexOutOfBoundsException chyba) {
                sila = 0;
            }
            return new Spell(true, sila, Element.LIGHTNING, t);
        }
    """), ("Přístup mimo pole má připravený blok catch.", "The catch block handles an out-of-bounds access."))

    lang.boss_spell("r9_vyjimka", "vyjimka", code("""
        Spell vyjimka(Target t) {
            int sila;
            try {
                sila = utok(9); // [EDIT]
            } catch (IllegalArgumentException chyba) {
                sila = 0;
            }
            return new Spell(true, sila, Element.FIRE, t);
        }
        
        int utok(int pokus) {
            if (pokus > 10) {
                throw new IllegalArgumentException("pokus");
            }
            return pokus * 3;
        }
    """), ("Metoda vyhodí výjimku, jakmile argument překročí deset.", "The method throws an exception when the argument exceeds ten."))

