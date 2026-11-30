// Lavinový Golem – Lavina
Spell lavina(Target& t) {
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i <= 4; i++) {   // [EDIT]
        s.damage += 6;
    }
    s.element = Element::Earth;
    s.target = t;
    return s;
}
