// Strážce Typů – Dělení osudu
Spell divideStrike(Target& target, Target& caster) {
    Spell s;
    s.hit = true;
    int power = 120;
    int parts = 3;              // [EDIT]
    s.damage = power / parts;
    s.element = Element::Fire;
    s.target = target;
    return s;
}
