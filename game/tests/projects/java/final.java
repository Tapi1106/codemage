// ===== soubor: Main.java =====
void main() {
    var kniha = new Kniha();
    while (true) {
        String radek = IO.readln();
        if (radek == null) break;
        if (radek.trim().equals("konec")) {
            IO.println("Konec.");
            break;
        }
        kniha.proved(radek);
    }
}
// ===== soubor: Sklad.java =====

record Zbozi(String nazev, int kusy, int cena, int minimum) {}
record Prodej(String zakaznik, String nazev, int kusy, long castka) {}
record Zmena(String prikaz, java.util.ArrayList<Zbozi> sklad, int pocetProdeju) {}

class Sklad {
    public java.util.ArrayList<Zbozi> zasoby = new java.util.ArrayList<Zbozi>();
    public java.util.ArrayList<Prodej> prodeje = new java.util.ArrayList<Prodej>();

    public int najdi(String nazev) {
        for (int i = 0; i < zasoby.size(); i++)
            if (zasoby.get(i).nazev().equals(nazev)) return i;
        return -1;
    }

    public int pozice(String nazev) {
        int i = najdi(nazev);
        if (i < 0) throw new IllegalArgumentException("Neznam: " + nazev);
        return i;
    }

    public int pridej(String nazev, int kusy, int cena) {
        int i = najdi(nazev);
        if (i < 0) zasoby.add(new Zbozi(nazev, kusy, cena, 0));
        else {
            Zbozi stare = zasoby.get(i);
            kusy += stare.kusy();
            zasoby.set(i, new Zbozi(nazev, kusy, cena, stare.minimum()));
        }
        return kusy;
    }

    public Zbozi vydej(String nazev, int kusy) {
        int i = pozice(nazev);
        Zbozi z = zasoby.get(i);
        if (z.kusy() < kusy)
            throw new IllegalArgumentException("Nedostatek: " + nazev + ", zbyva " + z.kusy() + " ks");
        zasoby.set(i, new Zbozi(nazev, z.kusy() - kusy, z.cena(), z.minimum()));
        return z;
    }

    public void nastav(Zbozi z) {
        int i = najdi(z.nazev());
        if (i < 0) zasoby.add(z);
        else zasoby.set(i, z);
    }

    public long utrata(String zakaznik) {
        long celkem = 0;
        for (Prodej p : prodeje)
            if (p.zakaznik().equals(zakaznik)) celkem += p.castka();
        return celkem;
    }

    public Zmena zaznam(String prikaz) {
        return new Zmena(prikaz, new java.util.ArrayList<Zbozi>(zasoby), prodeje.size());
    }

    public void vrat(Zmena zmena) {
        zasoby = zmena.sklad();
        while (prodeje.size() > zmena.pocetProdeju()) prodeje.remove(prodeje.size() - 1);
    }
}
// ===== soubor: Ceny.java =====
class Ceny {
    public static long cena(int kusy, int zaKus) {
        return (long)kusy * zaKus + 3;
    }

    public static long sleva(long castka, int procent) {
        return castka / 100 * procent + castka % 100 * procent / 100;
    }

    public static long konecnaCena(int kusy, int zaKus) {
        if (kusy <= 0) return 0;
        long castka = cena(kusy, zaKus);
        if (castka >= 500) return sleva(castka, 80);
        if (castka >= 100) return sleva(castka, 90);
        return castka;
    }

    public static int vydrzi(int zasoba, int spotreba, int dodavka) {
        int dny = 0;
        long zbytek = zasoba;
        while (dny < 365 && zbytek + dodavka >= spotreba) {
            zbytek += dodavka - spotreba;
            dny++;
        }
        return dny;
    }
}
// ===== soubor: Kniha.java =====

class Kniha {
    private Sklad sklad = new Sklad();
    private java.util.ArrayList<Zmena> historie = new java.util.ArrayList<Zmena>();
    private Zmena davka;
    private boolean chybaVDavce;

    private static java.util.ArrayList<String> rozdel(String radek) {
        var slova = new java.util.ArrayList<String>();
        var slovo = new StringBuilder();
        boolean uvozovky = false;
        boolean rozepsano = false;
        for (int i = 0; i < radek.length(); i++) {
            char znak = radek.charAt(i);
            if (znak == '"') {
                uvozovky = !uvozovky;
                rozepsano = true;
            }
            else if (znak == ' ' && !uvozovky) {
                if (rozepsano) slova.add(slovo.toString());
                slovo.setLength(0);
                rozepsano = false;
            }
            else {
                slovo.append(znak);
                rozepsano = true;
            }
        }
        if (uvozovky) throw new IllegalArgumentException("Chyba: chybi uvozovka");
        if (rozepsano) slova.add(slovo.toString());
        return slova;
    }

    private static boolean jeCislo(String text, int zacatek) {
        if (zacatek >= text.length()) return false;
        for (int i = zacatek; i < text.length(); i++)
            if (text.charAt(i) < '0' || text.charAt(i) > '9') return false;
        return true;
    }

    private static int cislo(String text) {
        int zacatek = text.startsWith("-") ? 1 : 0;
        if (jeCislo(text, zacatek)) {
            try {
                return Integer.parseInt(text);
            } catch (NumberFormatException chyba) {
                // Hodnota se neve?la do typu int.
            }
        }
        throw new IllegalArgumentException("Chyba: " + text + " neni cislo");
    }

    private static int kladne(int hodnota) {
        if (hodnota <= 0) throw new IllegalArgumentException("Chyba: cislo musi byt kladne");
        return hodnota;
    }

    private static int pocetUdaju(String prikaz) {
        switch (prikaz) {
            case "pridej": case "prodej": return 3;
            case "odeber": case "minimum": case "vydrzi": return 2;
            case "serad": case "hledej": case "import": case "ucet": case "top": return 1;
            default: return 0;
        }
    }

    public void proved(String radek) {
        try {
            java.util.ArrayList<String> slova = rozdel(radek);
            if (slova.size() == 0) return;
            String prikaz = slova.get(0);
            if (slova.size() <= pocetUdaju(prikaz))
                throw new IllegalArgumentException("Chyba: chybi udaje");
            boolean meni = prikaz.equals("pridej") || prikaz.equals("odeber") || prikaz.equals("minimum")
                || prikaz.equals("serad") || prikaz.equals("import") || prikaz.equals("prodej");
            Zmena pred = meni && davka == null ? sklad.zaznam(prikaz) : null;
            provedPrikaz(prikaz, slova);
            if (pred != null) historie.add(pred);
        }
        catch (IllegalArgumentException chyba) {
            if (davka != null) chybaVDavce = true;
            IO.println(chyba.getMessage());
        }
    }

    private void provedPrikaz(String prikaz, java.util.ArrayList<String> slova) {
        if (prikaz.equals("pridej")) {
            int kusy = cislo(slova.get(2));
            int cena = cislo(slova.get(3));
            int celkem = sklad.pridej(slova.get(1), kladne(kusy), kladne(cena));
            IO.println("Pridano: " + slova.get(1) + ", " + celkem + " ks");
        }
        else if (prikaz.equals("odeber")) {
            int kusy = kladne(cislo(slova.get(2)));
            sklad.vydej(slova.get(1), kusy);
            IO.println("Odebrano: " + slova.get(1) + ", " + kusy + " ks");
        }
        else if (prikaz.equals("minimum") || prikaz.equals("vydrzi")) {
            int kusy = kladne(cislo(slova.get(2)));
            int i = sklad.pozice(slova.get(1));
            Zbozi z = sklad.zasoby.get(i);
            if (prikaz.equals("minimum")) {
                sklad.zasoby.set(i, new Zbozi(z.nazev(), z.kusy(), z.cena(), kusy));
                IO.println("Hlidam: " + z.nazev() + ", minimum " + kusy + " ks");
            }
            else IO.println(z.nazev() + " vydrzi " + Ceny.vydrzi(z.kusy(), kusy, 0) + " dni");
        }
        else if (prikaz.equals("vypis")) vypis("", "Sklad je prazdny.");
        else if (prikaz.equals("hledej")) vypis(slova.get(1), "Nic nenalezeno.");
        else if (prikaz.equals("hodnota")) {
            long hodnota = 0;
            for (Zbozi z : sklad.zasoby) hodnota += (long)z.kusy() * z.cena();
            IO.println("Hodnota skladu: " + hodnota);
        }
        else if (prikaz.equals("dokup")) dokup();
        else if (prikaz.equals("serad")) serad(slova.get(1));
        else if (prikaz.equals("export")) {
            for (Zbozi z : sklad.zasoby)
                IO.println(z.nazev() + ";" + z.kusy() + ";" + z.cena() + ";" + z.minimum());
            IO.println("Polozek: " + sklad.zasoby.size());
        }
        else if (prikaz.equals("import")) nacti(kladne(cislo(slova.get(1))));
        else if (prikaz.equals("prodej")) prodejZbozi(slova.get(1), slova.get(2), kladne(cislo(slova.get(3))));
        else if (prikaz.equals("ucet")) ucet(slova.get(1));
        else if (prikaz.equals("top")) top(kladne(cislo(slova.get(1))));
        else if (prikaz.equals("prehled")) prehled();
        else if (prikaz.equals("test")) otestuj();
        else if (prikaz.equals("zpet")) zpet();
        else if (prikaz.equals("davka")) {
            if (davka != null) throw new IllegalArgumentException("Chyba: davka uz bezi");
            davka = sklad.zaznam(prikaz);
            chybaVDavce = false;
            IO.println("Davka zacala.");
        }
        else if (prikaz.equals("potvrd") || prikaz.equals("zrus")) {
            if (davka == null) throw new IllegalArgumentException("Chyba: zadna davka nebezi");
            if (prikaz.equals("zrus") || chybaVDavce) {
                sklad.vrat(davka);
                IO.println(prikaz.equals("zrus") ? "Davka zrusena." : "Davka ma chyby, nic se nezmenilo.");
            }
            else {
                historie.add(davka);
                IO.println("Davka potvrzena.");
            }
            davka = null;
        }
        else throw new IllegalArgumentException("Neznamy prikaz: " + prikaz);
    }

    private void vypis(String text, String prazdny) {
        boolean nalezeno = false;
        for (Zbozi z : sklad.zasoby) {
            if (!z.nazev().contains(text)) continue;
            IO.println(z.nazev() + ": " + z.kusy() + " ks po " + z.cena());
            nalezeno = true;
        }
        if (!nalezeno) IO.println(prazdny);
    }

    private void dokup() {
        boolean chybi = false;
        for (Zbozi z : sklad.zasoby) {
            if (z.kusy() >= z.minimum()) continue;
            IO.println(z.nazev() + ": chybi " + (z.minimum() - z.kusy()) + " ks");
            chybi = true;
        }
        if (!chybi) IO.println("Neni co dokoupit.");
    }

    private void serad(String podle) {
        if (podle.equals("nazev")) sklad.zasoby.sort((a, b) -> a.nazev().compareTo(b.nazev()));
        else if (podle.equals("kusy")) sklad.zasoby.sort((a, b) -> Integer.compare(b.kusy(), a.kusy()));
        else if (podle.equals("cena")) sklad.zasoby.sort((a, b) -> Integer.compare(b.cena(), a.cena()));
        else throw new IllegalArgumentException("Chyba: neznam razeni " + podle);
        IO.println("Serazeno: " + podle);
    }

    private void nacti(int radku) {
        int nacteno = 0;
        for (int i = 0; i < radku; i++) {
            String radek = IO.readln();
            if (radek == null) break;
            String[] pole = radek.split(";", -1);
            if (pole.length == 4 && jeCislo(pole[1], 0) && jeCislo(pole[2], 0) && jeCislo(pole[3], 0)) {
                try {
                    sklad.nastav(new Zbozi(pole[0], Integer.parseInt(pole[1]),
                        Integer.parseInt(pole[2]), Integer.parseInt(pole[3])));
                    nacteno++;
                    continue;
                } catch (NumberFormatException chyba) {
                    // P??li? velk? ??slo se ohl?s? stejn? jako jin? chybn? ??dek.
                }
            }
            IO.println("Preskoceno: " + radek);
        }
        IO.println("Nacteno: " + nacteno);
    }

    private void prodejZbozi(String zakaznik, String nazev, int kusy) {
        Zbozi z = sklad.vydej(nazev, kusy);
        long castka = Ceny.konecnaCena(kusy, z.cena());
        boolean verny = sklad.utrata(zakaznik) >= 1000;
        if (verny) castka = Ceny.sleva(castka, 90);
        sklad.prodeje.add(new Prodej(zakaznik, nazev, kusy, castka));
        String sleva = verny ? " (verny zakaznik)" : "";
        IO.println("Prodano: " + zakaznik + ", " + nazev + ", " + kusy + " ks za " + castka + sleva);
    }

    private void ucet(String zakaznik) {
        long celkem = 0;
        boolean nakoupil = false;
        for (Prodej p : sklad.prodeje) {
            if (!p.zakaznik().equals(zakaznik)) continue;
            IO.println(p.nazev() + " " + p.kusy() + " ks " + p.castka());
            celkem += p.castka();
            nakoupil = true;
        }
        if (nakoupil) IO.println("Celkem: " + celkem);
        else IO.println("Zakaznik " + zakaznik + " nic nekoupil.");
    }

    private static void pricist(java.util.HashMap<String, Long> soucty, String nazev, long hodnota) {
        soucty.put(nazev, soucty.getOrDefault(nazev, 0L) + hodnota);
    }

    private static java.util.ArrayList<String> poradi(java.util.HashMap<String, Long> soucty) {
        var jmena = new java.util.ArrayList<String>(soucty.keySet());
        jmena.sort((a, b) -> {
            int porovnani = Long.compare(soucty.get(b), soucty.get(a));
            return porovnani == 0 ? a.compareTo(b) : porovnani;
        });
        return jmena;
    }

    private void top(int pocet) {
        var soucty = new java.util.HashMap<String, Long>();
        for (Prodej p : sklad.prodeje) pricist(soucty, p.nazev(), p.kusy());
        if (soucty.size() == 0) IO.println("Zatim se nic neprodalo.");
        int misto = 0;
        for (String nazev : poradi(soucty)) {
            if (misto == pocet) break;
            misto++;
            IO.println(misto + ". " + nazev + " " + soucty.get(nazev) + " ks");
        }
    }

    private void prehled() {
        var utraty = new java.util.HashMap<String, Long>();
        var nakupy = new java.util.HashMap<String, Long>();
        var kusy = new java.util.HashMap<String, java.util.HashMap<String, Long>>();
        long trzba = 0;
        for (Prodej p : sklad.prodeje) {
            pricist(utraty, p.zakaznik(), p.castka());
            pricist(nakupy, p.zakaznik(), 1);
            if (!kusy.containsKey(p.zakaznik())) kusy.put(p.zakaznik(), new java.util.HashMap<String, Long>());
            pricist(kusy.get(p.zakaznik()), p.nazev(), p.kusy());
            trzba += p.castka();
        }
        for (String jmeno : poradi(utraty))
            IO.println(jmeno + " | nakupu " + nakupy.get(jmeno) + " | celkem " + utraty.get(jmeno)
                + " | nejvic " + poradi(kusy.get(jmeno)).get(0));
        if (utraty.size() == 0) IO.println("Zatim se nic neprodalo.");
        else IO.println("Trzba: " + trzba);
    }

    private void zpet() {
        if (davka != null) throw new IllegalArgumentException("Chyba: v davce nejde vracet");
        if (historie.size() == 0) {
            IO.println("Neni co vratit.");
            return;
        }
        int i = historie.size() - 1;
        Zmena z = historie.get(i);
        historie.remove(i);
        sklad.vrat(z);
        IO.println("Vraceno: " + z.prikaz());
    }

    private static void over(boolean plati) {
        if (!plati) throw new IllegalStateException("Selhal vlastni test knihy");
    }

    private static void otestuj() {
        over(Ceny.konecnaCena(1, 97) == 90);
        var pokus = new Sklad();
        pokus.pridej("mec", 3, 40);
        over(pokus.pridej("mec", 2, 45) == 5);
        try {
            pokus.vydej("mec", 6);
            over(false);
        }
        catch (IllegalArgumentException chyba) {
            over(pokus.zasoby.get(0).kusy() == 5);
        }
        over(rozdel("pridej \"stary mec\" 3 40").get(1).equals("stary mec"));
        var soucty = new java.util.HashMap<String, Long>();
        pricist(soucty, "stit", 1);
        pricist(soucty, "mec", 1);
        over(poradi(soucty).get(0).equals("mec"));
        IO.println("Testy v poradku: 5");
    }
}

