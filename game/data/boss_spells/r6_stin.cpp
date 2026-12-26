// Stín Dangling – Rána přes adresu
Spell stin(Target& t, Target& strazce) {
    Spell s;
    int rana = 18;
    int zamek = 0;
    int* p = &rana;   // [EDIT] má mířit na zámek
    *p = 18;
    s.hit = true;
    s.damage = rana;
    s.element = Element::Arcane;
    s.target = t;   // [EDIT]
    // pojistka: dokud je v zámku nula, vrací se rána na tebe
    while (s.target.isBoss() && zamek == 0) s.target = t;
    return s;
}
