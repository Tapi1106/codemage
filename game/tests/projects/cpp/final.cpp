// ===== soubor: main.cpp =====
#include "kniha.h"
#include <iostream>

int main() {
    Kniha kniha;
    for (std::string radek; std::getline(std::cin, radek);) {
        if (radek.find_first_not_of(" \t\r") != std::string::npos
                && radek.substr(radek.find_first_not_of(" \t\r"),
                    radek.find_last_not_of(" \t\r") - radek.find_first_not_of(" \t\r") + 1) == "konec") {
            std::cout << "Konec.\n";
            break;
        }
        kniha.proved(radek);
    }
}
// ===== soubor: sklad.h =====
#pragma once
#include <string>
#include <vector>

struct Zbozi {
    std::string nazev;
    int kusy;
    int cena;
    int minimum = 0;
};

struct Prodej {
    std::string zakaznik;
    std::string nazev;
    int kusy;
    long long castka;
};

struct Stav {
    std::vector<Zbozi> sklad;
    std::vector<Prodej> prodeje;

    Zbozi* najdi(const std::string& nazev);
    int pridej(const std::string& nazev, int kusy, int cena);
    Zbozi& vydej(const std::string& nazev, int kusy);
    long long utrata(const std::string& zakaznik) const;
};

long long konecna_cena(int kusy, int za_kus);
int vydrzi(int zasoba, int spotreba, int dodavka);
// ===== soubor: sklad.cpp =====
#include "sklad.h"
#include <algorithm>
#include <stdexcept>

long long cena(int kusy, int za_kus) {
    return 1LL * kusy * za_kus + 3;
}

long long konecna_cena(int kusy, int za_kus) {
    if (kusy <= 0) return 0;
    long long castka = cena(kusy, za_kus);
    if (castka >= 500) return castka / 5 * 4 + castka % 5 * 4 / 5;
    if (castka >= 100) return castka / 10 * 9 + castka % 10 * 9 / 10;
    return castka;
}

int vydrzi(int zasoba, int spotreba, int dodavka) {
    int dny = 0;
    long long zbytek = zasoba;
    while (dny < 365 && zbytek + dodavka >= spotreba) {
        zbytek += dodavka - spotreba;
        dny++;
    }
    return dny;
}

Zbozi* Stav::najdi(const std::string& nazev) {
    auto pozice = std::ranges::find(sklad, nazev, &Zbozi::nazev);
    return pozice == sklad.end() ? nullptr : &*pozice;
}

int Stav::pridej(const std::string& nazev, int kusy, int cena) {
    if (auto* zbozi = najdi(nazev)) {
        zbozi->kusy += kusy;
        zbozi->cena = cena;
        return zbozi->kusy;
    }
    sklad.push_back({nazev, kusy, cena});
    return kusy;
}

Zbozi& Stav::vydej(const std::string& nazev, int kusy) {
    auto* zbozi = najdi(nazev);
    if (!zbozi) throw std::runtime_error("Neznam: " + nazev);
    if (zbozi->kusy < kusy) {
        throw std::runtime_error("Nedostatek: " + nazev + ", zbyva " + std::to_string(zbozi->kusy) + " ks");
    }
    zbozi->kusy -= kusy;
    return *zbozi;
}

long long Stav::utrata(const std::string& zakaznik) const {
    long long celkem = 0;
    for (const auto& prodej : prodeje) {
        if (prodej.zakaznik == zakaznik) celkem += prodej.castka;
    }
    return celkem;
}
// ===== soubor: kniha.h =====
#pragma once
#include "sklad.h"
#include <optional>

class Kniha {
public:
    void proved(const std::string& radek);

private:
    struct Zmena {
        std::string prikaz;
        std::vector<Zbozi> sklad;
        std::size_t pocet_prodeju;
    };

    Stav stav;
    std::vector<Zmena> historie;
    std::optional<Zmena> davka;
    bool chyba_v_davce = false;

    Zmena zaznam(const std::string& prikaz) const;
    void vrat(Zmena zmena);
    void proved_prikaz(const std::vector<std::string>& slova);
    void vypis(const std::string& text, const char* prazdny) const;
    void serad(const std::string& podle);
    void nacti(int radku);
    void ucet(const std::string& zakaznik) const;
    void top(int pocet) const;
    void prehled() const;
};
// ===== soubor: kniha.cpp =====
#include "kniha.h"
#include <algorithm>
#include <charconv>
#include <iostream>
#include <map>
#include <stdexcept>
#include <utility>

namespace {
std::vector<std::string> rozdel(const std::string& radek) {
    std::vector<std::string> slova;
    std::string slovo;
    bool uvozovky = false;
    bool rozepsano = false;
    for (char znak : radek) {
        if (znak == '"') {
            uvozovky = !uvozovky;
            rozepsano = true;
        } else if (znak == ' ' && !uvozovky) {
            if (rozepsano) slova.push_back(slovo);
            slovo.clear();
            rozepsano = false;
        } else {
            slovo += znak;
            rozepsano = true;
        }
    }
    if (uvozovky) throw std::runtime_error("Chyba: chybi uvozovka");
    if (rozepsano) slova.push_back(slovo);
    return slova;
}

int cislo(const std::string& slovo) {
    int vysledek = 0;
    const auto* konec = slovo.data() + slovo.size();
    auto [pozice, chyba] = std::from_chars(slovo.data(), konec, vysledek);
    if (chyba != std::errc{} || pozice != konec) {
        throw std::runtime_error("Chyba: " + slovo + " neni cislo");
    }
    return vysledek;
}

int kladne(int hodnota) {
    if (hodnota <= 0) throw std::runtime_error("Chyba: cislo musi byt kladne");
    return hodnota;
}

using Soucty = std::map<std::string, long long>;

auto poradi(const Soucty& soucty) {
    std::vector<std::pair<std::string, long long>> seznam(soucty.begin(), soucty.end());
    std::ranges::stable_sort(seznam, std::greater{}, &decltype(seznam)::value_type::second);
    return seznam;
}

void over(bool plati) {
    if (!plati) throw std::logic_error("Selhal vlastni test knihy");
}

void otestuj() {
    over(konecna_cena(1, 97) == 90);
    Stav pokus;
    pokus.pridej("mec", 3, 40);
    over(pokus.pridej("mec", 2, 45) == 5);
    try {
        pokus.vydej("mec", 6);
        over(false);
    } catch (const std::runtime_error&) {
        over(pokus.najdi("mec")->kusy == 5);
    }
    over(rozdel("pridej \"stary mec\" 3 40")[1] == "stary mec");
    over(poradi({{"stit", 1}, {"mec", 1}}).front().first == "mec");
    std::cout << "Testy v poradku: 5\n";
}
} // namespace

Kniha::Zmena Kniha::zaznam(const std::string& prikaz) const {
    return {prikaz, stav.sklad, stav.prodeje.size()};
}

void Kniha::vrat(Zmena zmena) {
    stav.sklad = std::move(zmena.sklad);
    stav.prodeje.resize(zmena.pocet_prodeju);
}

void Kniha::proved(const std::string& radek) {
    try {
        auto slova = rozdel(radek);
        if (slova.empty()) return;
        const auto& prikaz = slova.front();
        static const std::map<std::string, int> pocty{
            {"pridej", 3}, {"odeber", 2}, {"minimum", 2}, {"vydrzi", 2},
            {"serad", 1}, {"hledej", 1}, {"import", 1}, {"prodej", 3}, {"ucet", 1}, {"top", 1}
        };
        if (pocty.contains(prikaz) && slova.size() <= static_cast<std::size_t>(pocty.at(prikaz))) {
            throw std::runtime_error("Chyba: chybi udaje");
        }
        bool meni = prikaz == "pridej" || prikaz == "odeber" || prikaz == "minimum"
            || prikaz == "serad" || prikaz == "import" || prikaz == "prodej";
        std::optional<Zmena> pred;
        if (meni && !davka) pred = zaznam(prikaz);
        proved_prikaz(slova);
        if (pred) historie.push_back(std::move(*pred));
    } catch (const std::runtime_error& chyba) {
        if (davka) chyba_v_davce = true;
        std::cout << chyba.what() << '\n';
    }
}

void Kniha::proved_prikaz(const std::vector<std::string>& slova) {
    const auto& prikaz = slova[0];
    if (prikaz == "pridej") {
        int kusy = cislo(slova[2]);
        int cena = cislo(slova[3]);
        int celkem = stav.pridej(slova[1], kladne(kusy), kladne(cena));
        std::cout << "Pridano: " << slova[1] << ", " << celkem << " ks\n";
    } else if (prikaz == "odeber" || prikaz == "prodej") {
        bool prodavam = prikaz == "prodej";
        const auto& nazev = slova[prodavam ? 2 : 1];
        int kusy = kladne(cislo(slova[prodavam ? 3 : 2]));
        auto& zbozi = stav.vydej(nazev, kusy);
        if (prodavam) {
            const auto& zakaznik = slova[1];
            auto castka = konecna_cena(kusy, zbozi.cena);
            bool verny = stav.utrata(zakaznik) >= 1000;
            if (verny) castka = castka / 10 * 9 + castka % 10 * 9 / 10;
            stav.prodeje.push_back({zakaznik, nazev, kusy, castka});
            std::cout << "Prodano: " << zakaznik << ", " << nazev << ", " << kusy << " ks za "
                      << castka << (verny ? " (verny zakaznik)" : "") << '\n';
        } else {
            std::cout << "Odebrano: " << nazev << ", " << kusy << " ks\n";
        }
    } else if (prikaz == "minimum" || prikaz == "vydrzi") {
        int kusy = kladne(cislo(slova[2]));
        auto* zbozi = stav.najdi(slova[1]);
        if (!zbozi) throw std::runtime_error("Neznam: " + slova[1]);
        if (prikaz == "minimum") {
            zbozi->minimum = kusy;
            std::cout << "Hlidam: " << zbozi->nazev << ", minimum " << kusy << " ks\n";
        } else {
            std::cout << zbozi->nazev << " vydrzi " << vydrzi(zbozi->kusy, kusy, 0) << " dni\n";
        }
    } else if (prikaz == "vypis") {
        vypis("", "Sklad je prazdny.");
    } else if (prikaz == "hledej") {
        vypis(slova[1], "Nic nenalezeno.");
    } else if (prikaz == "hodnota") {
        long long hodnota = 0;
        for (const auto& z : stav.sklad) hodnota += 1LL * z.kusy * z.cena;
        std::cout << "Hodnota skladu: " << hodnota << '\n';
    } else if (prikaz == "dokup") {
        bool chybi = false;
        for (const auto& z : stav.sklad) {
            if (z.kusy >= z.minimum) continue;
            std::cout << z.nazev << ": chybi " << z.minimum - z.kusy << " ks\n";
            chybi = true;
        }
        if (!chybi) std::cout << "Neni co dokoupit.\n";
    } else if (prikaz == "serad") {
        serad(slova[1]);
    } else if (prikaz == "export") {
        for (const auto& z : stav.sklad) {
            std::cout << z.nazev << ';' << z.kusy << ';' << z.cena << ';' << z.minimum << '\n';
        }
        std::cout << "Polozek: " << stav.sklad.size() << '\n';
    } else if (prikaz == "import") {
        nacti(kladne(cislo(slova[1])));
    } else if (prikaz == "ucet") {
        ucet(slova[1]);
    } else if (prikaz == "top") {
        top(kladne(cislo(slova[1])));
    } else if (prikaz == "prehled") {
        prehled();
    } else if (prikaz == "test") {
        otestuj();
    } else if (prikaz == "zpet") {
        if (davka) throw std::runtime_error("Chyba: v davce nejde vracet");
        if (historie.empty()) {
            std::cout << "Neni co vratit.\n";
        } else {
            std::cout << "Vraceno: " << historie.back().prikaz << '\n';
            vrat(std::move(historie.back()));
            historie.pop_back();
        }
    } else if (prikaz == "davka") {
        if (davka) throw std::runtime_error("Chyba: davka uz bezi");
        davka = zaznam(prikaz);
        chyba_v_davce = false;
        std::cout << "Davka zacala.\n";
    } else if (prikaz == "potvrd" || prikaz == "zrus") {
        if (!davka) throw std::runtime_error("Chyba: zadna davka nebezi");
        if (prikaz == "zrus" || chyba_v_davce) {
            vrat(std::move(*davka));
            std::cout << (prikaz == "zrus" ? "Davka zrusena." : "Davka ma chyby, nic se nezmenilo.") << '\n';
        } else {
            historie.push_back(std::move(*davka));
            std::cout << "Davka potvrzena.\n";
        }
        davka.reset();
    } else {
        throw std::runtime_error("Neznamy prikaz: " + prikaz);
    }
}

void Kniha::vypis(const std::string& text, const char* prazdny) const {
    bool nalezeno = false;
    for (const auto& z : stav.sklad) {
        if (z.nazev.find(text) == std::string::npos) continue;
        std::cout << z.nazev << ": " << z.kusy << " ks po " << z.cena << '\n';
        nalezeno = true;
    }
    if (!nalezeno) std::cout << prazdny << '\n';
}

void Kniha::serad(const std::string& podle) {
    if (podle == "nazev") {
        std::ranges::stable_sort(stav.sklad, std::less{}, &Zbozi::nazev);
    } else if (podle == "kusy") {
        std::ranges::stable_sort(stav.sklad, std::greater{}, &Zbozi::kusy);
    } else if (podle == "cena") {
        std::ranges::stable_sort(stav.sklad, std::greater{}, &Zbozi::cena);
    } else {
        throw std::runtime_error("Chyba: neznam razeni " + podle);
    }
    std::cout << "Serazeno: " << podle << '\n';
}

void Kniha::nacti(int radku) {
    int nacteno = 0;
    for (std::string radek; radku > 0 && std::getline(std::cin, radek); --radku) {
        std::vector<std::string> pole;
        std::size_t zacatek = 0;
        for (std::size_t i = 0; i <= radek.size(); ++i) {
            if (i < radek.size() && radek[i] != ';') continue;
            pole.push_back(radek.substr(zacatek, i - zacatek));
            zacatek = i + 1;
        }
        try {
            if (pole.size() != 4) throw std::runtime_error("format");
            for (std::size_t i = 1; i < pole.size(); ++i) {
                if (pole[i].find_first_not_of("0123456789") != std::string::npos) throw std::runtime_error("format");
            }
            Zbozi nove{pole[0], cislo(pole[1]), cislo(pole[2]), cislo(pole[3])};
            if (auto* stare = stav.najdi(nove.nazev)) *stare = std::move(nove);
            else stav.sklad.push_back(std::move(nove));
            nacteno++;
        } catch (const std::runtime_error&) {
            std::cout << "Preskoceno: " << radek << '\n';
        }
    }
    std::cout << "Nacteno: " << nacteno << '\n';
}

void Kniha::ucet(const std::string& zakaznik) const {
    bool nakoupil = false;
    long long celkem = 0;
    for (const auto& p : stav.prodeje) {
        if (p.zakaznik != zakaznik) continue;
        std::cout << p.nazev << ' ' << p.kusy << " ks " << p.castka << '\n';
        celkem += p.castka;
        nakoupil = true;
    }
    if (nakoupil) std::cout << "Celkem: " << celkem << '\n';
    else std::cout << "Zakaznik " << zakaznik << " nic nekoupil.\n";
}

void Kniha::top(int pocet) const {
    Soucty soucty;
    for (const auto& p : stav.prodeje) soucty[p.nazev] += p.kusy;
    if (soucty.empty()) std::cout << "Zatim se nic neprodalo.\n";
    int misto = 0;
    for (const auto& [nazev, kusy] : poradi(soucty)) {
        if (misto == pocet) break;
        std::cout << ++misto << ". " << nazev << ' ' << kusy << " ks\n";
    }
}

void Kniha::prehled() const {
    struct Zakaznik {
        int nakupy = 0;
        Soucty kusy;
    };
    std::map<std::string, Zakaznik> zakaznici;
    Soucty utraty;
    long long trzba = 0;
    for (const auto& p : stav.prodeje) {
        auto& z = zakaznici[p.zakaznik];
        z.nakupy++;
        z.kusy[p.nazev] += p.kusy;
        utraty[p.zakaznik] += p.castka;
        trzba += p.castka;
    }
    for (const auto& [jmeno, celkem] : poradi(utraty)) {
        const auto& z = zakaznici.at(jmeno);
        std::cout << jmeno << " | nakupu " << z.nakupy << " | celkem " << celkem
                  << " | nejvic " << poradi(z.kusy).front().first << '\n';
    }
    if (zakaznici.empty()) std::cout << "Zatim se nic neprodalo.\n";
    else std::cout << "Trzba: " << trzba << '\n';
}
