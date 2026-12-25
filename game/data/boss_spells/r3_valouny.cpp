// Lavinový Golem – Valouny
Spell valouny(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = 0;
    int vyska = 10;
    while (vyska > 0) {
        s.damage += 4;
        vyska -= 2;          // [EDIT]
    }
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    return s;
}
