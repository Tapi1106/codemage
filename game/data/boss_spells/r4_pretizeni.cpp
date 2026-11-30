// Archivář – Přetížená kletba
int uder(int sila) {
    return sila * 3;
}

int uder(double sila) {
    return 0;
}

Spell pretizeni(Target& t) {
    Spell s;
    s.hit = true;
    s.damage = uder(10);   // [EDIT]
    s.element = Element::Lightning;
    s.target = t;
    return s;
}
