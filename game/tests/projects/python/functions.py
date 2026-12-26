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
