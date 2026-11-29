// Strážce Typů – Typová obnova (léčí sám sebe)
Spell typeRepair(Target& target, Target& caster) {
    Spell s;
    s.hit = true;
    double factor = 1.5;        // [EDIT]
    int heal = 40 * factor;
    s.damage = -heal;
    s.element = Element::Heal;
    s.target = caster;
    return s;
}
