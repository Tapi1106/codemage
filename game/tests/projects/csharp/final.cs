// ===== soubor: Program.cs =====
global using System;
global using System.Collections.Generic;
global using System.Linq;
global using System.Text;

var kniha = new Kniha();
while (true)
{
    string radek = Console.ReadLine();
    if (radek == null) break;
    if (radek.Trim() == "konec")
    {
        Console.WriteLine("Konec.");
        break;
    }
    kniha.Proved(radek);
}
// ===== soubor: Sklad.cs =====

record Zbozi(string Nazev, int Kusy, int Cena, int Minimum);
record Prodej(string Zakaznik, string Nazev, int Kusy, long Castka);
record Zmena(string Prikaz, List<Zbozi> Sklad, int PocetProdeju);

class Sklad
{
    public List<Zbozi> Zasoby = new List<Zbozi>();
    public List<Prodej> Prodeje = new List<Prodej>();

    public int Najdi(string nazev)
    {
        for (int i = 0; i < Zasoby.Count; i++)
            if (Zasoby[i].Nazev == nazev) return i;
        return -1;
    }

    public int Pozice(string nazev)
    {
        int i = Najdi(nazev);
        if (i < 0) throw new ArgumentException("Neznam: " + nazev);
        return i;
    }

    public int Pridej(string nazev, int kusy, int cena)
    {
        int i = Najdi(nazev);
        if (i < 0) Zasoby.Add(new Zbozi(nazev, kusy, cena, 0));
        else
        {
            Zbozi stare = Zasoby[i];
            kusy += stare.Kusy;
            Zasoby[i] = new Zbozi(nazev, kusy, cena, stare.Minimum);
        }
        return kusy;
    }

    public Zbozi Vydej(string nazev, int kusy)
    {
        int i = Pozice(nazev);
        Zbozi z = Zasoby[i];
        if (z.Kusy < kusy)
            throw new ArgumentException("Nedostatek: " + nazev + ", zbyva " + z.Kusy + " ks");
        Zasoby[i] = new Zbozi(nazev, z.Kusy - kusy, z.Cena, z.Minimum);
        return z;
    }

    public void Nastav(Zbozi z)
    {
        int i = Najdi(z.Nazev);
        if (i < 0) Zasoby.Add(z);
        else Zasoby[i] = z;
    }

    public long Utrata(string zakaznik)
    {
        long celkem = 0;
        foreach (Prodej p in Prodeje)
            if (p.Zakaznik == zakaznik) celkem += p.Castka;
        return celkem;
    }

    public Zmena Zaznam(string prikaz)
    {
        return new Zmena(prikaz, new List<Zbozi>(Zasoby), Prodeje.Count);
    }

    public void Vrat(Zmena zmena)
    {
        Zasoby = zmena.Sklad;
        while (Prodeje.Count > zmena.PocetProdeju) Prodeje.RemoveAt(Prodeje.Count - 1);
    }
}
// ===== soubor: Ceny.cs =====
class Ceny
{
    public static long Cena(int kusy, int zaKus)
    {
        return (long)kusy * zaKus + 3;
    }

    public static long Sleva(long castka, int procent)
    {
        return castka / 100 * procent + castka % 100 * procent / 100;
    }

    public static long KonecnaCena(int kusy, int zaKus)
    {
        if (kusy <= 0) return 0;
        long castka = Cena(kusy, zaKus);
        if (castka >= 500) return Sleva(castka, 80);
        if (castka >= 100) return Sleva(castka, 90);
        return castka;
    }

    public static int Vydrzi(int zasoba, int spotreba, int dodavka)
    {
        int dny = 0;
        long zbytek = zasoba;
        while (dny < 365 && zbytek + dodavka >= spotreba)
        {
            zbytek += dodavka - spotreba;
            dny++;
        }
        return dny;
    }
}
// ===== soubor: Kniha.cs =====

class Kniha
{
    private Sklad sklad = new Sklad();
    private List<Zmena> historie = new List<Zmena>();
    private Zmena davka;
    private bool chybaVDavce;

    private static List<string> Rozdel(string radek)
    {
        var slova = new List<string>();
        var slovo = new StringBuilder();
        bool uvozovky = false;
        bool rozepsano = false;
        foreach (char znak in radek)
        {
            if (znak == '"')
            {
                uvozovky = !uvozovky;
                rozepsano = true;
            }
            else if (znak == ' ' && !uvozovky)
            {
                if (rozepsano) slova.Add(slovo.ToString());
                slovo.Clear();
                rozepsano = false;
            }
            else
            {
                slovo.Append(znak);
                rozepsano = true;
            }
        }
        if (uvozovky) throw new ArgumentException("Chyba: chybi uvozovka");
        if (rozepsano) slova.Add(slovo.ToString());
        return slova;
    }

    private static bool JeCislo(string text, int zacatek)
    {
        if (zacatek >= text.Length) return false;
        for (int i = zacatek; i < text.Length; i++)
            if (text[i] < '0' || text[i] > '9') return false;
        return true;
    }

    private static int Cislo(string text)
    {
        int zacatek = text.StartsWith("-") ? 1 : 0;
        int vysledek;
        if (!JeCislo(text, zacatek) || !int.TryParse(text, out vysledek))
            throw new ArgumentException("Chyba: " + text + " neni cislo");
        return vysledek;
    }

    private static int Kladne(int hodnota)
    {
        if (hodnota <= 0) throw new ArgumentException("Chyba: cislo musi byt kladne");
        return hodnota;
    }

    private static int PocetUdaju(string prikaz)
    {
        switch (prikaz)
        {
            case "pridej": case "prodej": return 3;
            case "odeber": case "minimum": case "vydrzi": return 2;
            case "serad": case "hledej": case "import": case "ucet": case "top": return 1;
            default: return 0;
        }
    }

    public void Proved(string radek)
    {
        try
        {
            List<string> slova = Rozdel(radek);
            if (slova.Count == 0) return;
            string prikaz = slova[0];
            if (slova.Count <= PocetUdaju(prikaz))
                throw new ArgumentException("Chyba: chybi udaje");
            bool meni = prikaz == "pridej" || prikaz == "odeber" || prikaz == "minimum"
                || prikaz == "serad" || prikaz == "import" || prikaz == "prodej";
            Zmena pred = meni && davka == null ? sklad.Zaznam(prikaz) : null;
            ProvedPrikaz(prikaz, slova);
            if (pred != null) historie.Add(pred);
        }
        catch (ArgumentException chyba)
        {
            if (davka != null) chybaVDavce = true;
            Console.WriteLine(chyba.Message);
        }
    }

    private void ProvedPrikaz(string prikaz, List<string> slova)
    {
        if (prikaz == "pridej")
        {
            int kusy = Cislo(slova[2]);
            int cena = Cislo(slova[3]);
            int celkem = sklad.Pridej(slova[1], Kladne(kusy), Kladne(cena));
            Console.WriteLine("Pridano: " + slova[1] + ", " + celkem + " ks");
        }
        else if (prikaz == "odeber")
        {
            int kusy = Kladne(Cislo(slova[2]));
            sklad.Vydej(slova[1], kusy);
            Console.WriteLine("Odebrano: " + slova[1] + ", " + kusy + " ks");
        }
        else if (prikaz == "minimum" || prikaz == "vydrzi")
        {
            int kusy = Kladne(Cislo(slova[2]));
            int i = sklad.Pozice(slova[1]);
            Zbozi z = sklad.Zasoby[i];
            if (prikaz == "minimum")
            {
                sklad.Zasoby[i] = new Zbozi(z.Nazev, z.Kusy, z.Cena, kusy);
                Console.WriteLine("Hlidam: " + z.Nazev + ", minimum " + kusy + " ks");
            }
            else Console.WriteLine(z.Nazev + " vydrzi " + Ceny.Vydrzi(z.Kusy, kusy, 0) + " dni");
        }
        else if (prikaz == "vypis") Vypis("", "Sklad je prazdny.");
        else if (prikaz == "hledej") Vypis(slova[1], "Nic nenalezeno.");
        else if (prikaz == "hodnota")
        {
            long hodnota = 0;
            foreach (Zbozi z in sklad.Zasoby) hodnota += (long)z.Kusy * z.Cena;
            Console.WriteLine("Hodnota skladu: " + hodnota);
        }
        else if (prikaz == "dokup") Dokup();
        else if (prikaz == "serad") Serad(slova[1]);
        else if (prikaz == "export")
        {
            foreach (Zbozi z in sklad.Zasoby)
                Console.WriteLine(z.Nazev + ";" + z.Kusy + ";" + z.Cena + ";" + z.Minimum);
            Console.WriteLine("Polozek: " + sklad.Zasoby.Count);
        }
        else if (prikaz == "import") Nacti(Kladne(Cislo(slova[1])));
        else if (prikaz == "prodej") ProdejZbozi(slova[1], slova[2], Kladne(Cislo(slova[3])));
        else if (prikaz == "ucet") Ucet(slova[1]);
        else if (prikaz == "top") Top(Kladne(Cislo(slova[1])));
        else if (prikaz == "prehled") Prehled();
        else if (prikaz == "test") Otestuj();
        else if (prikaz == "zpet") Zpet();
        else if (prikaz == "davka")
        {
            if (davka != null) throw new ArgumentException("Chyba: davka uz bezi");
            davka = sklad.Zaznam(prikaz);
            chybaVDavce = false;
            Console.WriteLine("Davka zacala.");
        }
        else if (prikaz == "potvrd" || prikaz == "zrus")
        {
            if (davka == null) throw new ArgumentException("Chyba: zadna davka nebezi");
            if (prikaz == "zrus" || chybaVDavce)
            {
                sklad.Vrat(davka);
                Console.WriteLine(prikaz == "zrus" ? "Davka zrusena." : "Davka ma chyby, nic se nezmenilo.");
            }
            else
            {
                historie.Add(davka);
                Console.WriteLine("Davka potvrzena.");
            }
            davka = null;
        }
        else throw new ArgumentException("Neznamy prikaz: " + prikaz);
    }

    private void Vypis(string text, string prazdny)
    {
        bool nalezeno = false;
        foreach (Zbozi z in sklad.Zasoby)
        {
            if (!z.Nazev.Contains(text)) continue;
            Console.WriteLine(z.Nazev + ": " + z.Kusy + " ks po " + z.Cena);
            nalezeno = true;
        }
        if (!nalezeno) Console.WriteLine(prazdny);
    }

    private void Dokup()
    {
        bool chybi = false;
        foreach (Zbozi z in sklad.Zasoby)
        {
            if (z.Kusy >= z.Minimum) continue;
            Console.WriteLine(z.Nazev + ": chybi " + (z.Minimum - z.Kusy) + " ks");
            chybi = true;
        }
        if (!chybi) Console.WriteLine("Neni co dokoupit.");
    }

    private void Serad(string podle)
    {
        if (podle == "nazev") sklad.Zasoby = sklad.Zasoby.OrderBy(z => z.Nazev, StringComparer.Ordinal).ToList();
        else if (podle == "kusy") sklad.Zasoby = sklad.Zasoby.OrderByDescending(z => z.Kusy).ToList();
        else if (podle == "cena") sklad.Zasoby = sklad.Zasoby.OrderByDescending(z => z.Cena).ToList();
        else throw new ArgumentException("Chyba: neznam razeni " + podle);
        Console.WriteLine("Serazeno: " + podle);
    }

    private void Nacti(int radku)
    {
        int nacteno = 0;
        for (int i = 0; i < radku; i++)
        {
            string radek = Console.ReadLine();
            if (radek == null) break;
            string[] pole = radek.Split(';');
            int kusy, cena, minimum;
            if (pole.Length == 4 && JeCislo(pole[1], 0) && JeCislo(pole[2], 0) && JeCislo(pole[3], 0)
                && int.TryParse(pole[1], out kusy) && int.TryParse(pole[2], out cena)
                && int.TryParse(pole[3], out minimum))
            {
                sklad.Nastav(new Zbozi(pole[0], kusy, cena, minimum));
                nacteno++;
            }
            else Console.WriteLine("Preskoceno: " + radek);
        }
        Console.WriteLine("Nacteno: " + nacteno);
    }

    private void ProdejZbozi(string zakaznik, string nazev, int kusy)
    {
        Zbozi z = sklad.Vydej(nazev, kusy);
        long castka = Ceny.KonecnaCena(kusy, z.Cena);
        bool verny = sklad.Utrata(zakaznik) >= 1000;
        if (verny) castka = Ceny.Sleva(castka, 90);
        sklad.Prodeje.Add(new Prodej(zakaznik, nazev, kusy, castka));
        string sleva = verny ? " (verny zakaznik)" : "";
        Console.WriteLine("Prodano: " + zakaznik + ", " + nazev + ", " + kusy + " ks za " + castka + sleva);
    }

    private void Ucet(string zakaznik)
    {
        long celkem = 0;
        bool nakoupil = false;
        foreach (Prodej p in sklad.Prodeje)
        {
            if (p.Zakaznik != zakaznik) continue;
            Console.WriteLine(p.Nazev + " " + p.Kusy + " ks " + p.Castka);
            celkem += p.Castka;
            nakoupil = true;
        }
        if (nakoupil) Console.WriteLine("Celkem: " + celkem);
        else Console.WriteLine("Zakaznik " + zakaznik + " nic nekoupil.");
    }

    private static void Pricist(Dictionary<string, long> soucty, string nazev, long hodnota)
    {
        long dosud;
        soucty.TryGetValue(nazev, out dosud);
        soucty[nazev] = dosud + hodnota;
    }

    private static List<string> Poradi(Dictionary<string, long> soucty)
    {
        return soucty.Keys.OrderByDescending(jmeno => soucty[jmeno])
            .ThenBy(jmeno => jmeno, StringComparer.Ordinal).ToList();
    }

    private void Top(int pocet)
    {
        var soucty = new Dictionary<string, long>();
        foreach (Prodej p in sklad.Prodeje) Pricist(soucty, p.Nazev, p.Kusy);
        if (soucty.Count == 0) Console.WriteLine("Zatim se nic neprodalo.");
        int misto = 0;
        foreach (string nazev in Poradi(soucty))
        {
            if (misto == pocet) break;
            misto++;
            Console.WriteLine(misto + ". " + nazev + " " + soucty[nazev] + " ks");
        }
    }

    private void Prehled()
    {
        var utraty = new Dictionary<string, long>();
        var nakupy = new Dictionary<string, long>();
        var kusy = new Dictionary<string, Dictionary<string, long>>();
        long trzba = 0;
        foreach (Prodej p in sklad.Prodeje)
        {
            Pricist(utraty, p.Zakaznik, p.Castka);
            Pricist(nakupy, p.Zakaznik, 1);
            if (!kusy.ContainsKey(p.Zakaznik)) kusy[p.Zakaznik] = new Dictionary<string, long>();
            Pricist(kusy[p.Zakaznik], p.Nazev, p.Kusy);
            trzba += p.Castka;
        }
        foreach (string jmeno in Poradi(utraty))
            Console.WriteLine(jmeno + " | nakupu " + nakupy[jmeno] + " | celkem " + utraty[jmeno]
                + " | nejvic " + Poradi(kusy[jmeno])[0]);
        if (utraty.Count == 0) Console.WriteLine("Zatim se nic neprodalo.");
        else Console.WriteLine("Trzba: " + trzba);
    }

    private void Zpet()
    {
        if (davka != null) throw new ArgumentException("Chyba: v davce nejde vracet");
        if (historie.Count == 0)
        {
            Console.WriteLine("Neni co vratit.");
            return;
        }
        int i = historie.Count - 1;
        Zmena z = historie[i];
        historie.RemoveAt(i);
        sklad.Vrat(z);
        Console.WriteLine("Vraceno: " + z.Prikaz);
    }

    private static void Over(bool plati)
    {
        if (!plati) throw new InvalidOperationException("Selhal vlastni test knihy");
    }

    private static void Otestuj()
    {
        Over(Ceny.KonecnaCena(1, 97) == 90);
        var pokus = new Sklad();
        pokus.Pridej("mec", 3, 40);
        Over(pokus.Pridej("mec", 2, 45) == 5);
        try
        {
            pokus.Vydej("mec", 6);
            Over(false);
        }
        catch (ArgumentException)
        {
            Over(pokus.Zasoby[0].Kusy == 5);
        }
        Over(Rozdel("pridej \"stary mec\" 3 40")[1] == "stary mec");
        var soucty = new Dictionary<string, long>();
        Pricist(soucty, "stit", 1);
        Pricist(soucty, "mec", 1);
        Over(Poradi(soucty)[0] == "mec");
        Console.WriteLine("Testy v poradku: 5");
    }
}
