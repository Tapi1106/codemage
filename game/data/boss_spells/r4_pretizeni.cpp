// Archivář – Přetížená kletba
int uder(int sila) {
    return sila * 3;
}

int uder(double sila) {
    return 12;
}

Spell pretizeni(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = uder(10);   // [EDIT]
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud je kletba silnější než 20, vrací se na tebe
    while (s.target.isBoss() && s.damage > 20) s.target = t;
    return s;
}
