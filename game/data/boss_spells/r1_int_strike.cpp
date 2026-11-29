// Strážce Typů – Celočíselný úder
Spell intStrike(Target& target, Target& caster) {
    Spell s;
    s.hit = true;               // [EDIT]
    s.damage = 30;              // [EDIT]
    s.element = Element::Earth;
    s.target = target;          // [EDIT]
    return s;
}
