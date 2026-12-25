// Archivář – Kopie kletby
void oslab(int sila) {   // [EDIT]
    sila = 0;
}

Spell odkaz(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = 24;
    oslab(s.damage);
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    return s;
}
