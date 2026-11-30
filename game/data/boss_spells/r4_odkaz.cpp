// Archivář – Kopie kletby
void oslab(int sila) {   // [EDIT]
    sila = 0;
}

Spell odkaz(Target& t) {
    Spell s;
    s.hit = true;
    s.damage = 24;
    oslab(s.damage);
    s.element = Element::Fire;
    s.target = t;
    return s;
}
