// Cvičné kouzlo mistryně Ady
Spell cvicne(Target& t) {
    Spell s;
    s.hit = true;
    s.damage = 10;              // [EDIT]
    s.element = Element::Arcane;
    s.target = t;
    return s;
}
