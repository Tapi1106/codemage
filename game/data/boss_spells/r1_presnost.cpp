// Strážce Typů – Přesná rána
Spell presnost(Target& t, Target& strazce) {
    Spell s;
    double vzdalenost = 7 / 2;  // [EDIT] má to být 3.5
    s.hit = vzdalenost < 5;     // [EDIT]
    s.damage = 18;
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud je vzdálenost změřená nepřesně, vrací se rána na tebe
    while (s.target.isBoss() && vzdalenost < 3.5) s.target = t;
    return s;
}
