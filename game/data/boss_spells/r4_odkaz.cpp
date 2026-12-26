// Archivář – Kopie kletby
void oslab(int sila) {   // [EDIT]
    sila = sila - 10;
}

Spell odkaz(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = 24;
    oslab(s.damage);
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    // pojistka: dokud je kletba silnější než 20, vrací se na tebe
    while (s.target.isBoss() && s.damage > 20) s.target = t;
    return s;
}
