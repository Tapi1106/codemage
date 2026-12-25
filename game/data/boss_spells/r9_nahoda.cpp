// Undefined Behavior – Náhodná rána
Spell nahoda(Target& t, Target& strazce) {
    int sila = 14;   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = sila * 2;
    s.element = Element::Arcane;
    s.target = t;   // [EDIT]
    return s;
}
