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


def main():
    pocet = int(input())
    celkem = 0
    for cislo in range(1, pocet + 1):
        kusy = int(input())
        za_kus = int(input())
        castka = konecna_cena(kusy, za_kus)
        print(f"Polozka {cislo}: {castka}")
        celkem += castka
    print(f"Celkem: {celkem}")


main()
