// Strážce Typů – Tlak
Spell tlak(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    int stit = 3;               // [EDIT]
    s.damage = 100 / stit;      // [EDIT]
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    // pojistka: dokud po dělení zbývá zbytek, vrací se tlak na tebe
    while (s.target.isBoss() && 100 % stit != 0) s.target = t;
    return s;
}
