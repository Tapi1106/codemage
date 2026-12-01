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
    s.target = t;               // [EDIT]
    if (s.damage > 40) s.target = t;   // přetížený náboj se neodrazí
    return s;
}
