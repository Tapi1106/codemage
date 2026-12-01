// Strážce Typů – Dvojitý náboj
Spell naboj(Target& t) {
    Spell s;
    int levy = 10;              // [EDIT]
    int pravy = 12;             // [EDIT]
    if (levy < 1) levy = 1;
    if (pravy < 1) pravy = 1;
    s.damage = 240 / levy + 240 / pravy;
    s.hit = true;
    s.element = Element::Fire;
    s.target = t;
    return s;
}
