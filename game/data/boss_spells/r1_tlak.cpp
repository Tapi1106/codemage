// Strážce Typů – Tlak
Spell tlak(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    int stit = 3;               // [EDIT]
    s.damage = 100 / stit;      // [EDIT]
    s.element = Element::Earth;
    s.target = t;               // [EDIT]
    return s;
}
