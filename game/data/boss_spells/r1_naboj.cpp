// Strážce Typů – Dvojitý náboj
Spell naboj(Target& t, Target& strazce) {
    Spell s;
    int levy = 10;              // [EDIT]
    int pravy = 12;             // [EDIT]
    if (levy < 1) levy = 1;
    if (pravy < 1) pravy = 1;
    s.damage = 240 / levy + 240 / pravy;
    s.hit = true;
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    // pojistka: dokud je náboj přetížený (víc než 40), vrací se na tebe
    while (s.target.isBoss() && s.damage > 40) s.target = t;
    return s;
}
