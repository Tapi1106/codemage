// Hydra – Dvojitý úder
Spell utoky(Target& t, Target& strazce) {
    Spell s;
    std::vector<int> udery;
    udery.push_back(7);   // [EDIT]
    udery.push_back(9);   // [EDIT]
    s.hit = true;
    s.damage = udery[0] + udery[1];
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud je první úder slabší než druhý, vrací se na tebe
    while (s.target.isBoss() && udery[0] < udery[1]) s.target = t;
    return s;
}
