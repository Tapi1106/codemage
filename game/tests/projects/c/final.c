#include <limits.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef long long Castka;

enum { RADKA = 512, ZBOZI = 128, PRODEJE = 512, HISTORIE = 512 };

typedef struct {
    const char *nazev;
    int kusy, cena, minimum;
} Zbozi;

typedef struct {
    const char *zakaznik, *nazev;
    int kusy;
    Castka castka, utrata;
} Prodej;

typedef struct {
    Zbozi zasoby[ZBOZI];
    Prodej prodeje[PRODEJE];
    int polozek, prodano;
    char jmena[65536];
    int pouzito;
} Sklad;

typedef struct {
    const char *prikaz;
    Zbozi *zasoby;
    int polozek, prodano;
} Zmena;

typedef struct {
    Sklad sklad;
    Zmena historie[HISTORIE];
    Zmena davka;
    int zmen;
    bool bezi, vadna;
} Kniha;

typedef struct {
    const char *nazev;
    Castka soucet;
    int pocet;
} Soucet;

typedef struct {
    Soucet radky[PRODEJE];
    int pocet;
} Soucty;

static void proved(Kniha *k, char radek[]);

static bool nacti_radek(char radek[]) {
    if (!fgets(radek, RADKA, stdin)) return false;
    radek[strcspn(radek, "\r\n")] = 0;
    return true;
}

int main(void) {
    static Kniha kniha;
    char radek[RADKA];
    while (nacti_radek(radek)) {
        char *prvni = radek + strspn(radek, " \t");
        if (!strncmp(prvni, "konec", 5) && !prvni[5 + strspn(prvni + 5, " \t")]) {
            puts("Konec.");
            break;
        }
        proved(&kniha, radek);
    }
    while (kniha.zmen) free(kniha.historie[--kniha.zmen].zasoby);
    if (kniha.bezi) free(kniha.davka.zasoby);
    return 0;
}

static int najdi(const Sklad *s, const char *nazev) {
    for (int i = 0; i < s->polozek; i++)
        if (!strcmp(s->zasoby[i].nazev, nazev)) return i;
    return -1;
}

static const char *uloz_jmeno(Sklad *s, const char *text) {
    size_t delka = strlen(text) + 1;
    if (delka > sizeof s->jmena - s->pouzito) return NULL;
    s->pouzito += delka;
    return strcpy(s->jmena + s->pouzito - delka, text);
}

static int pridej(Sklad *s, const char *nazev, int kusy, int cena) {
    int i = najdi(s, nazev);
    if (i < 0) {
        if (s->polozek == ZBOZI) return -1;
        nazev = uloz_jmeno(s, nazev);
        if (!nazev) return -1;
        i = s->polozek++;
        s->zasoby[i] = (Zbozi){nazev, kusy, cena, 0};
    } else {
        if (kusy > INT_MAX - s->zasoby[i].kusy) return -1;
        s->zasoby[i].kusy += kusy;
        s->zasoby[i].cena = cena;
    }
    return i;
}

static int dostupne(const Sklad *s, const char *nazev, int kusy) {
    int i = najdi(s, nazev);
    if (i < 0) printf("Neznam: %s\n", nazev);
    else if (s->zasoby[i].kusy < kusy) {
        printf("Nedostatek: %s, zbyva %d ks\n", nazev, s->zasoby[i].kusy);
        return -1;
    }
    return i;
}

static bool zaloha(Kniha *k, const char *prikaz, Zmena *z) {
    if (k->zmen == HISTORIE) return false;
    Sklad *s = &k->sklad;
    size_t bajtu = s->polozek * sizeof(Zbozi);
    *z = (Zmena){prikaz, NULL, s->polozek, s->prodano};
    if (!bajtu) return true;
    z->zasoby = malloc(bajtu);
    if (!z->zasoby) return false;
    memcpy(z->zasoby, s->zasoby, bajtu);
    return true;
}

static void vrat(Sklad *s, Zmena *z) {
    if (z->polozek > 0) memcpy(s->zasoby, z->zasoby, z->polozek * sizeof(Zbozi));
    s->polozek = z->polozek;
    s->prodano = z->prodano;
    free(z->zasoby);
}

static Castka sleva(Castka castka, int procent) {
    return castka / 100 * procent + castka % 100 * procent / 100;
}

static Castka konecna_cena(int kusy, int za_kus) {
    if (kusy <= 0) return 0;
    Castka castka = (Castka)kusy * za_kus + 3;
    return castka < 100 ? castka : sleva(castka, castka >= 500 ? 80 : 90);
}

static int vydrzi(int zasoba, int spotreba, int dodavka) {
    int dny = 0;
    Castka zbytek = zasoba;
    while (dny < 365 && zbytek + dodavka >= spotreba) {
        zbytek += dodavka - spotreba;
        dny++;
    }
    return dny;
}

static int rozdel(char radek[], char *slova[], int mist) {
    int pocet = 0;
    char *zapis = radek;
    char *cti = radek;
    while (*cti) {
        if (*cti == ' ') {
            cti++;
            continue;
        }
        char *slovo = zapis;
        bool uvozovky = false;
        while (*cti && (*cti != ' ' || uvozovky)) {
            if (*cti == '"') uvozovky = !uvozovky;
            else *zapis++ = *cti;
            cti++;
        }
        if (uvozovky) return -1;
        if (*cti) cti++;
        *zapis++ = '\0';
        if (pocet < mist) slova[pocet++] = slovo;
    }
    return pocet;
}

static bool cislo(const char *text, bool zaporne, int *vysledek) {
    const char *p = zaporne && *text == '-' ? text + 1 : text;
    if (!*p || p[strspn(p, "0123456789")]) return false;
    Castka n = strtoll(text, NULL, 10);
    if (n < INT_MIN || n > INT_MAX) return false;
    *vysledek = (int)n;
    return true;
}

static bool kladna(const char *prvni, const char *druhe, int *a, int *b) {
    const char *chybne = 0;
    if (!cislo(prvni, true, a)) chybne = prvni;
    else if (druhe && !cislo(druhe, true, b)) chybne = druhe;
    if (chybne) {
        printf("Chyba: %s neni cislo\n", chybne);
        return false;
    }
    if (*a <= 0 || (druhe && *b <= 0)) {
        puts("Chyba: cislo musi byt kladne");
        return false;
    }
    return true;
}

static bool patri_pred(Zbozi a, Zbozi b, int klic) {
    if (klic == 0) return strcmp(a.nazev, b.nazev) < 0;
    if (klic == 1) return a.kusy > b.kusy;
    return a.cena > b.cena;
}

static bool serad(Sklad *s, const char *podle) {
    int klic;
    if (!strcmp(podle, "nazev")) klic = 0;
    else if (!strcmp(podle, "kusy")) klic = 1;
    else if (!strcmp(podle, "cena")) klic = 2;
    else {
        printf("Chyba: neznam razeni %s\n", podle);
        return false;
    }
    for (int i = 1; i < s->polozek; i++) {
        Zbozi z = s->zasoby[i];
        int j = i;
        while (j > 0 && patri_pred(z, s->zasoby[j - 1], klic)) {
            s->zasoby[j] = s->zasoby[j - 1];
            j--;
        }
        s->zasoby[j] = z;
    }
    printf("Serazeno: %s\n", podle);
    return true;
}

static void importuj(Sklad *s, int radku) {
    int nacteno = 0;
    char radek[RADKA];
    for (int i = 0; i < radku && nacti_radek(radek); i++) {
        char kopie[RADKA];
        strcpy(kopie, radek);
        char *pole[4] = {kopie};
        int casti = 1;
        for (char *p = kopie; *p; p++) {
            if (*p == ';') {
                *p = '\0';
                if (casti < 4) pole[casti] = p + 1;
                casti++;
            }
        }
        int kusy, cena, minimum;
        if (casti != 4 || !cislo(pole[1], false, &kusy) || !cislo(pole[2], false, &cena)
                || !cislo(pole[3], false, &minimum)) {
            printf("Preskoceno: %s\n", radek);
            continue;
        }
        int pozice = najdi(s, pole[0]);
        if (pozice < 0) pozice = pridej(s, pole[0], kusy, cena);
        if (pozice < 0) {
            printf("Preskoceno: %s\n", radek);
            continue;
        }
        s->zasoby[pozice].kusy = kusy;
        s->zasoby[pozice].cena = cena;
        s->zasoby[pozice].minimum = minimum;
        nacteno++;
    }
    printf("Nacteno: %d\n", nacteno);
}

static Castka utrata(const Sklad *s, const char *zakaznik, bool vypis) {
    if (!vypis) {
        for (int i = s->prodano - 1; i >= 0; i--)
            if (!strcmp(s->prodeje[i].zakaznik, zakaznik)) return s->prodeje[i].utrata;
        return 0;
    }
    Castka celkem = 0;
    for (int i = 0; i < s->prodano; i++) {
        const Prodej *p = &s->prodeje[i];
        if (strcmp(p->zakaznik, zakaznik)) continue;
        printf("%s %d ks %lld\n", p->nazev, p->kusy, p->castka);
        celkem = p->utrata;
    }
    if (celkem) printf("Celkem: %lld\n", celkem);
    else printf("Zakaznik %s nic nekoupil.\n", zakaznik);
    return celkem;
}

static bool prodej(Sklad *s, const char *zakaznik, const char *nazev, int kusy) {
    int i = dostupne(s, nazev, kusy);
    if (i < 0) return false;
    zakaznik = s->prodano < PRODEJE ? uloz_jmeno(s, zakaznik) : NULL;
    if (!zakaznik) {
        puts("Chyba: kniha je plna");
        return false;
    }
    Zbozi *z = &s->zasoby[i];
    Castka castka = konecna_cena(kusy, z->cena);
    Castka dosud = utrata(s, zakaznik, false);
    bool verny = dosud >= 1000;
    if (verny) castka = sleva(castka, 90);
    z->kusy -= kusy;
    s->prodeje[s->prodano++] = (Prodej){zakaznik, z->nazev, kusy, castka, dosud + castka};
    printf("Prodano: %s, %s, %d ks za %lld%s\n", zakaznik, nazev, kusy,
        castka, verny ? " (verny zakaznik)" : "");
    return true;
}

static void pricist(Soucty *s, const char *nazev, Castka hodnota) {
    for (int i = 0; i < s->pocet; i++) {
        Soucet *radek = &s->radky[i];
        if (!strcmp(radek->nazev, nazev)) {
            radek->soucet += hodnota;
            radek->pocet++;
            return;
        }
    }
    s->radky[s->pocet++] = (Soucet){nazev, hodnota, 1};
}

static int poradi(const void *prvni, const void *druhy) {
    const Soucet *a = prvni;
    const Soucet *b = druhy;
    if (a->soucet != b->soucet) return a->soucet > b->soucet ? -1 : 1;
    return strcmp(a->nazev, b->nazev);
}

static void soucty(const Sklad *s, Soucty *vysledek, const char *jmeno, bool zakaznici) {
    vysledek->pocet = 0;
    for (int i = 0; i < s->prodano; i++) {
        const Prodej *p = &s->prodeje[i];
        if (jmeno && strcmp(p->zakaznik, jmeno)) continue;
        if (zakaznici) pricist(vysledek, p->zakaznik, p->castka);
        else pricist(vysledek, p->nazev, p->kusy);
    }
    qsort(vysledek->radky, vysledek->pocet, sizeof(Soucet), poradi);
}

static void sestava(const Sklad *s, int mist) {
    if (!s->prodano) {
        puts("Zatim se nic neprodalo.");
        return;
    }
    Soucty vysledek;
    soucty(s, &vysledek, NULL, mist == 0);
    Castka trzba = 0;
    Soucty zbozi;
    for (int i = 0; i < vysledek.pocet; i++) {
        const Soucet *z = &vysledek.radky[i];
        if (mist) {
            if (i == mist) break;
            printf("%d. %s %lld ks\n", i + 1, z->nazev, z->soucet);
        } else {
            soucty(s, &zbozi, z->nazev, false);
            printf("%s | nakupu %d | celkem %lld | nejvic %s\n",
                z->nazev, z->pocet, z->soucet, zbozi.radky[0].nazev);
            trzba += z->soucet;
        }
    }
    if (!mist) printf("Trzba: %lld\n", trzba);
}

static void otestuj(void) {
    int hodnota;
    char radek[] = "pridej \"stary mec\" 3 40";
    char *slova[4];
    Soucet a = {"mec", 3, 1}, b = {"stit", 3, 1};
    if (konecna_cena(1, 97) != 90 || vydrzi(11, 2, 0) != 5
            || !cislo("-7", true, &hodnota) || hodnota != -7
            || rozdel(radek, slova, 4) != 4 || strcmp(slova[1], "stary mec")
            || poradi(&a, &b) >= 0) {
        puts("Selhal vlastni test knihy");
        abort();
    }
    puts("Testy v poradku: 5");
}

typedef enum {
    PRIDEJ, ODEBER, MINIMUM, SERAD, IMPORT, PRODAT,
    VYDRZI, HLEDEJ, UCET, TOP, VYPIS, HODNOTA, DOKUP, EXPORT,
    PREHLED, TEST, ZPET, DAVKA, POTVRD, ZRUS, NEZNAMY
} Prikaz;

static const char *nazvy[] = {
    "pridej", "odeber", "minimum", "serad", "import", "prodej",
    "vydrzi", "hledej", "ucet", "top", "vypis", "hodnota", "dokup", "export",
    "prehled", "test", "zpet", "davka", "potvrd", "zrus"
};
static const int pocty[] = {3, 2, 2, 1, 1, 3, 2, 1, 1, 1};

static bool chyba(const char *text) {
    puts(text);
    return false;
}

static bool spust(Kniha *k, Prikaz prikaz, char *slova[]) {
    Sklad *s = &k->sklad;
    int kusy, cena;
    if (prikaz == PRIDEJ) {
        if (!kladna(slova[2], slova[3], &kusy, &cena)) return false;
        int i = pridej(s, slova[1], kusy, cena);
        if (i < 0) return chyba("Chyba: sklad je plny");
        printf("Pridano: %s, %d ks\n", slova[1], s->zasoby[i].kusy);
    } else if (prikaz == ODEBER || prikaz == MINIMUM || prikaz == VYDRZI) {
        const char *nazev = slova[1];
        if (!kladna(slova[2], NULL, &kusy, NULL)) return false;
        int i = dostupne(s, nazev, prikaz == ODEBER ? kusy : 0);
        if (i < 0) return false;
        Zbozi *z = &s->zasoby[i];
        if (prikaz == ODEBER) {
            z->kusy -= kusy;
            printf("Odebrano: %s, %d ks\n", nazev, kusy);
        } else if (prikaz == MINIMUM) {
            z->minimum = kusy;
            printf("Hlidam: %s, minimum %d ks\n", nazev, kusy);
        } else printf("%s vydrzi %d dni\n", nazev, vydrzi(z->kusy, kusy, 0));
    } else if (prikaz == SERAD) return serad(s, slova[1]);
    else if (prikaz == IMPORT || prikaz == TOP) {
        if (!kladna(slova[1], NULL, &kusy, NULL)) return false;
        if (prikaz == IMPORT) importuj(s, kusy);
        else sestava(s, kusy);
    } else if (prikaz == PRODAT) {
        return kladna(slova[3], NULL, &kusy, NULL) && prodej(s, slova[1], slova[2], kusy);
    } else if (prikaz == UCET) utrata(s, slova[1], true);
    else if (prikaz == PREHLED) sestava(s, 0);
    else if (prikaz == TEST) otestuj();
    else if (prikaz <= EXPORT) {
        Castka hodnota = 0;
        bool nalezeno = false;
        for (int i = 0; i < s->polozek; i++) {
            const Zbozi *z = &s->zasoby[i];
            if (prikaz == HODNOTA) hodnota += (Castka)z->kusy * z->cena;
            else if (prikaz == EXPORT)
                printf("%s;%d;%d;%d\n", z->nazev, z->kusy, z->cena, z->minimum);
            else if (prikaz == DOKUP && z->kusy < z->minimum) {
                printf("%s: chybi %d ks\n", z->nazev, z->minimum - z->kusy);
                nalezeno = true;
            } else if (prikaz == VYPIS || (prikaz == HLEDEJ && strstr(z->nazev, slova[1]))) {
                printf("%s: %d ks po %d\n", z->nazev, z->kusy, z->cena);
                nalezeno = true;
            }
        }
        if (prikaz == HODNOTA) printf("Hodnota skladu: %lld\n", hodnota);
        else if (prikaz == EXPORT) printf("Polozek: %d\n", s->polozek);
        else if (!nalezeno) {
            if (prikaz == VYPIS) puts("Sklad je prazdny.");
            else if (prikaz == HLEDEJ) puts("Nic nenalezeno.");
            else puts("Neni co dokoupit.");
        }
    } else if (prikaz == ZPET) {
        if (k->bezi) return chyba("Chyba: v davce nejde vracet");
        if (!k->zmen) puts("Neni co vratit.");
        else {
            Zmena *z = &k->historie[--k->zmen];
            printf("Vraceno: %s\n", z->prikaz);
            vrat(s, z);
        }
    } else if (prikaz == DAVKA) {
        if (k->bezi) return chyba("Chyba: davka uz bezi");
        if (!zaloha(k, "davka", &k->davka))
            return chyba("Chyba: historie je plna");
        k->bezi = true;
        k->vadna = false;
        puts("Davka zacala.");
    } else {
        if (!k->bezi) return chyba("Chyba: zadna davka nebezi");
        if (prikaz == ZRUS || k->vadna) {
            vrat(s, &k->davka);
            puts(prikaz == ZRUS ? "Davka zrusena." : "Davka ma chyby, nic se nezmenilo.");
        } else {
            k->historie[k->zmen++] = k->davka;
            puts("Davka potvrzena.");
        }
        k->bezi = false;
    }
    return true;
}

static void proved(Kniha *k, char radek[]) {
    char *slova[4];
    int pocet = rozdel(radek, slova, 4);
    if (!pocet) return;
    bool uspech = false;
    if (pocet < 0) puts("Chyba: chybi uvozovka");
    else {
        Prikaz prikaz = PRIDEJ;
        while (prikaz < NEZNAMY && strcmp(nazvy[prikaz], slova[0])) prikaz++;
        if (prikaz == NEZNAMY) printf("Neznamy prikaz: %s\n", slova[0]);
        else if (prikaz <= TOP && pocet <= pocty[prikaz]) puts("Chyba: chybi udaje");
        else if (prikaz > PRODAT || k->bezi) uspech = spust(k, prikaz, slova);
        else {
            Zmena *pred = &k->historie[k->zmen];
            if (!zaloha(k, nazvy[prikaz], pred)) puts("Chyba: historie je plna");
            else {
                uspech = spust(k, prikaz, slova);
                if (uspech) k->zmen++;
                else free(pred->zasoby);
            }
        }
    }
    if (!uspech && k->bezi) k->vadna = true;
}
