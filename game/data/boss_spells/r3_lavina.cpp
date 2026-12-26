// Lavinový Golem – Lavina (čtyři balvany po šesti)
Spell lavina(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i <= 4; i++) {   // [EDIT]
        s.damage += 6;
    }
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    // pojistka: balvan navíc strhne lavinu zpátky na tebe
    while (s.target.isBoss() && s.damage > 24) s.target = t;
    return s;
}
