// Generický Mág – Runy z mapy
Spell mapa(Target& t, Target& strazce) {
    Spell s;
    std::map<std::string, int> runy = {{"ohen", 12}, {"led", 9}};
    s.hit = true;
    s.damage = runy.at("ohen") + runy.at("led");   // [EDIT]
    int klic = runy["Ohen"];   // [EDIT] síla ohnivé runy
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    // pojistka: dokud má klíč nulovou sílu, vrací se kouzlo na tebe
    while (s.target.isBoss() && klic == 0) s.target = t;
    return s;
}
