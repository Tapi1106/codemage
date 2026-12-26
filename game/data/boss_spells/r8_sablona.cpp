// Generický Mág – Kouzlo pro každý typ
template<typename T>
T pulka(T sila) {
    return sila / 2;
}

Spell sablona(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = pulka(38);      // [EDIT]
    double klic = pulka(1);    // [EDIT] má vyjít 0.5
    s.element = Element::Arcane;
    s.target = t;   // [EDIT]
    // pojistka: dokud z klíče nic nezbylo, vrací se kouzlo na tebe
    while (s.target.isBoss() && klic == 0) s.target = t;
    return s;
}
