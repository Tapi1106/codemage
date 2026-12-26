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
    // pojistka: dokud valoun neskončí pod nulou, vrací se na tebe
    while (s.target.isBoss() && vyska >= 0) s.target = t;
    return s;
}
