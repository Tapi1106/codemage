"""Kniha cechu: vzorové řešení posledního kroku projektu. Projde testy kroků 5 až 17."""
import copy


class Chyba(Exception):
    """Špatný příkaz od uživatele. Text se vypíše a program pokračuje."""


def cena(kusy, za_kus):
    return kusy * za_kus + 3


def konecna_cena(kusy, za_kus):
    if kusy <= 0:
        return 0
    castka = cena(kusy, za_kus)
    if castka >= 500:
        return castka * 80 // 100
    if castka >= 100:
        return castka * 90 // 100
    return castka


def vydrzi(zasoba, spotreba, dodavka):
    dny = 0
    while dny < 365 and zasoba + dodavka >= spotreba:
        zasoba += dodavka - spotreba
        dny += 1
    return dny


class Zbozi:
    def __init__(self, nazev, kusy, za_kus, minimum=0):
        self.nazev = nazev
        self.kusy = kusy
        self.za_kus = za_kus
        self.minimum = minimum

    def popis(self):
        return f"{self.nazev}: {self.kusy} ks po {self.za_kus}"


class Prodej:
    def __init__(self, zakaznik, nazev, kusy, castka):
        self.zakaznik = zakaznik
        self.nazev = nazev
        self.kusy = kusy
        self.castka = castka


class Stav:
    def __init__(self):
        self.zbozi = []
        self.prodeje = []

    def najdi(self, nazev):
        for zbozi in self.zbozi:
            if zbozi.nazev == nazev:
                return zbozi
        raise Chyba(f"Neznam: {nazev}")

    def pridej(self, nazev, kusy, za_kus):
        for zbozi in self.zbozi:
            if zbozi.nazev == nazev:
                zbozi.kusy += kusy
                zbozi.za_kus = za_kus
                return zbozi
        zbozi = Zbozi(nazev, kusy, za_kus)
        self.zbozi.append(zbozi)
        return zbozi

    def vydej(self, nazev, kusy):
        zbozi = self.najdi(nazev)
        if zbozi.kusy < kusy:
            raise Chyba(f"Nedostatek: {nazev}, zbyva {zbozi.kusy} ks")
        zbozi.kusy -= kusy
        return zbozi

    def utrata(self, zakaznik):
        return sum(p.castka for p in self.prodeje if p.zakaznik == zakaznik)


def rozdel(radek):
    """Rozdělí řádek na slova. Text v uvozovkách je jedno slovo."""
    slova = []
    slovo = ""
    v_uvozovkach = False
    rozepsane = False
    for znak in radek:
        if znak == '"':
            v_uvozovkach = not v_uvozovkach
            rozepsane = True
        elif znak == " " and not v_uvozovkach:
            if rozepsane:
                slova.append(slovo)
            slovo = ""
            rozepsane = False
        else:
            slovo += znak
            rozepsane = True
    if v_uvozovkach:
        raise Chyba("Chyba: chybi uvozovka")
    if rozepsane:
        slova.append(slovo)
    return slova


def cislo(text):
    cislice = text[1:] if text.startswith("-") else text
    if not cislice.isdigit():
        raise Chyba(f"Chyba: {text} neni cislo")
    return int(text)


def kladna(*texty):
    cisla = [cislo(text) for text in texty]
    if any(c <= 0 for c in cisla):
        raise Chyba("Chyba: cislo musi byt kladne")
    return cisla


def nejvic(prodeje):
    """Dvojice (název, kusy) od nejprodávanějšího, při shodě podle abecedy."""
    kusy = {}
    for prodej in prodeje:
        kusy[prodej.nazev] = kusy.get(prodej.nazev, 0) + prodej.kusy
    return sorted(kusy.items(), key=lambda dvojice: (-dvojice[1], dvojice[0]))


MENI_STAV = ["pridej", "odeber", "minimum", "serad", "import", "prodej"]
POCET_UDAJU = {"pridej": 3, "odeber": 2, "minimum": 2, "vydrzi": 2, "serad": 1, "hledej": 1,
               "import": 1, "prodej": 3, "ucet": 1, "top": 1}


class Kniha:
    def __init__(self):
        self.stav = Stav()
        self.historie = []
        self.pred_davkou = None
        self.chyba_v_davce = False

    def proved(self, radek):
        slova = rozdel(radek)
        if not slova:
            return
        prikaz, udaje = slova[0], slova[1:]
        metoda = getattr(self, "cmd_" + prikaz, None)
        if metoda is None:
            raise Chyba(f"Neznamy prikaz: {prikaz}")
        if len(udaje) < POCET_UDAJU.get(prikaz, 0):
            raise Chyba("Chyba: chybi udaje")
        pred = copy.deepcopy(self.stav) if prikaz in MENI_STAV else None
        metoda(*udaje[:POCET_UDAJU.get(prikaz, 0)])
        if pred is not None and self.pred_davkou is None:
            self.historie.append((prikaz, pred))

    def cmd_pridej(self, nazev, kusy, za_kus):
        zbozi = self.stav.pridej(nazev, *kladna(kusy, za_kus))
        print(f"Pridano: {nazev}, {zbozi.kusy} ks")

    def cmd_odeber(self, nazev, kusy):
        [pocet] = kladna(kusy)
        self.stav.vydej(nazev, pocet)
        print(f"Odebrano: {nazev}, {pocet} ks")

    def cmd_vypis(self):
        for zbozi in self.stav.zbozi:
            print(zbozi.popis())
        if not self.stav.zbozi:
            print("Sklad je prazdny.")

    def cmd_hodnota(self):
        print("Hodnota skladu:", sum(z.kusy * z.za_kus for z in self.stav.zbozi))

    def cmd_minimum(self, nazev, kusy):
        [pocet] = kladna(kusy)
        self.stav.najdi(nazev).minimum = pocet
        print(f"Hlidam: {nazev}, minimum {pocet} ks")

    def cmd_dokup(self):
        chybi = [z for z in self.stav.zbozi if z.kusy < z.minimum]
        for zbozi in chybi:
            print(f"{zbozi.nazev}: chybi {zbozi.minimum - zbozi.kusy} ks")
        if not chybi:
            print("Neni co dokoupit.")

    def cmd_vydrzi(self, nazev, spotreba):
        [denne] = kladna(spotreba)
        print(f"{nazev} vydrzi {vydrzi(self.stav.najdi(nazev).kusy, denne, 0)} dni")

    def cmd_serad(self, podle):
        klice = {"nazev": lambda z: z.nazev, "kusy": lambda z: -z.kusy, "cena": lambda z: -z.za_kus}
        if podle not in klice:
            raise Chyba(f"Chyba: neznam razeni {podle}")
        self.stav.zbozi.sort(key=klice[podle])
        print(f"Serazeno: {podle}")

    def cmd_hledej(self, text):
        nalezene = [z for z in self.stav.zbozi if text in z.nazev]
        for zbozi in nalezene:
            print(zbozi.popis())
        if not nalezene:
            print("Nic nenalezeno.")

    def cmd_export(self):
        for z in self.stav.zbozi:
            print(f"{z.nazev};{z.kusy};{z.za_kus};{z.minimum}")
        print(f"Polozek: {len(self.stav.zbozi)}")

    def cmd_import(self, pocet):
        [radku] = kladna(pocet)
        nacteno = 0
        for _ in range(radku):
            radek = input()
            casti = radek.split(";")
            if len(casti) != 4 or not all(c.isdigit() for c in casti[1:]):
                print(f"Preskoceno: {radek}")
                continue
            nazev, kusy, za_kus, minimum = casti[0], *map(int, casti[1:])
            try:
                zbozi = self.stav.najdi(nazev)
                zbozi.kusy, zbozi.za_kus, zbozi.minimum = kusy, za_kus, minimum
            except Chyba:
                self.stav.zbozi.append(Zbozi(nazev, kusy, za_kus, minimum))
            nacteno += 1
        print(f"Nacteno: {nacteno}")

    def cmd_prodej(self, zakaznik, nazev, kusy):
        [pocet] = kladna(kusy)
        zbozi = self.stav.vydej(nazev, pocet)
        castka = konecna_cena(pocet, zbozi.za_kus)
        verny = self.stav.utrata(zakaznik) >= 1000
        if verny:
            castka = castka * 90 // 100
        self.stav.prodeje.append(Prodej(zakaznik, nazev, pocet, castka))
        print(f"Prodano: {zakaznik}, {nazev}, {pocet} ks za {castka}" + (" (verny zakaznik)" if verny else ""))

    def cmd_ucet(self, zakaznik):
        nakupy = [p for p in self.stav.prodeje if p.zakaznik == zakaznik]
        for nakup in nakupy:
            print(f"{nakup.nazev} {nakup.kusy} ks {nakup.castka}")
        if nakupy:
            print(f"Celkem: {self.stav.utrata(zakaznik)}")
        else:
            print(f"Zakaznik {zakaznik} nic nekoupil.")

    def cmd_top(self, pocet):
        [mist] = kladna(pocet)
        for poradi, (nazev, kusy) in enumerate(nejvic(self.stav.prodeje)[:mist], start=1):
            print(f"{poradi}. {nazev} {kusy} ks")
        if not self.stav.prodeje:
            print("Zatim se nic neprodalo.")

    def cmd_zpet(self):
        if self.pred_davkou is not None:
            raise Chyba("Chyba: v davce nejde vracet")
        if not self.historie:
            print("Neni co vratit.")
            return
        prikaz, self.stav = self.historie.pop()
        print(f"Vraceno: {prikaz}")

    def cmd_davka(self):
        if self.pred_davkou is not None:
            raise Chyba("Chyba: davka uz bezi")
        self.pred_davkou = copy.deepcopy(self.stav)
        self.chyba_v_davce = False
        print("Davka zacala.")

    def cmd_potvrd(self):
        pred = self._konec_davky()
        if self.chyba_v_davce:
            self.stav = pred
            print("Davka ma chyby, nic se nezmenilo.")
        else:
            self.historie.append(("davka", pred))
            print("Davka potvrzena.")

    def cmd_zrus(self):
        self.stav = self._konec_davky()
        print("Davka zrusena.")

    def _konec_davky(self):
        if self.pred_davkou is None:
            raise Chyba("Chyba: zadna davka nebezi")
        pred, self.pred_davkou = self.pred_davkou, None
        return pred

    def cmd_prehled(self):
        zakaznici = {}
        for prodej in self.stav.prodeje:
            zakaznici.setdefault(prodej.zakaznik, []).append(prodej)
        poradi = sorted(zakaznici, key=lambda jmeno: (-self.stav.utrata(jmeno), jmeno))
        for jmeno in poradi:
            nakupy = zakaznici[jmeno]
            print(f"{jmeno} | nakupu {len(nakupy)} | celkem {self.stav.utrata(jmeno)} | nejvic {nejvic(nakupy)[0][0]}")
        if poradi:
            print(f"Trzba: {sum(p.castka for p in self.stav.prodeje)}")
        else:
            print("Zatim se nic neprodalo.")

    def cmd_test(self):
        print(f"Testy v poradku: {otestuj()}")


def otestuj():
    """Vlastní testy. Každý ověří jednu věc a nesahá na skutečný sklad."""
    def slevy():
        assert konecna_cena(1, 97) == 90
        assert konecna_cena(0, 50) == 0

    def pridani_scita():
        stav = Stav()
        stav.pridej("mec", 3, 40)
        assert stav.pridej("mec", 2, 45).kusy == 5

    def nedostatek_nic_neodebere():
        stav = Stav()
        stav.pridej("mec", 1, 40)
        try:
            stav.vydej("mec", 2)
        except Chyba:
            pass
        assert stav.najdi("mec").kusy == 1

    def uvozovky():
        assert rozdel('pridej "stary mec" 3 40') == ["pridej", "stary mec", "3", "40"]

    def poradi_prodeju():
        prodeje = [Prodej("Ada", "stit", 1, 5), Prodej("Ada", "mec", 1, 5)]
        assert nejvic(prodeje) == [("mec", 1), ("stit", 1)]

    testy = [slevy, pridani_scita, nedostatek_nic_neodebere, uvozovky, poradi_prodeju]
    for test in testy:
        test()
    return len(testy)


def main():
    kniha = Kniha()
    while True:
        radek = input()
        if radek.strip() == "konec":
            print("Konec.")
            return
        try:
            kniha.proved(radek)
        except Chyba as chyba:
            kniha.chyba_v_davce = True
            print(chyba)


if __name__ == "__main__":
    main()
