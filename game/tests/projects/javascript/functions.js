function cena(kusy, zaKus) {
    return kusy * zaKus + 3;
}

function konecnaCena(kusy, zaKus) {
    if (kusy <= 0) return 0;
    const castka = cena(kusy, zaKus);
    if (castka >= 500) return Math.floor(castka * 80 / 100);
    if (castka >= 100) return Math.floor(castka * 90 / 100);
    return castka;
}

function vydrzi(zasoba, spotreba, dodavka) {
    let dny = 0;
    while (dny < 365 && zasoba + dodavka >= spotreba) {
        zasoba += dodavka - spotreba;
        dny++;
    }
    return dny;
}
