// Undefined Behavior – Náhodná rána
Spell nahoda(Target& t, Target& strazce) {
    Spell s;
    int sila = 14;   // [EDIT]
    int klic;        // zatím v něm je, co v paměti zbylo
    if (sila > 14) klic = sila;   // [EDIT] klíč se má nastavit
    s.hit = true;
    s.damage = sila * 2;
    s.element = Element::Arcane;
    s.target = t;   // [EDIT]
    // pojistka: na Strážce smí jen klíč, který se rovná síle
    while (s.target.isBoss() && klic != sila) s.target = t;
    return s;
}
