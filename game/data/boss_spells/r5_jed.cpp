// Hydra – Jedovatý dech
Spell jed(Target& t, Target& strazce) {
    Spell s;
    std::string dech = "sssss";   // [EDIT]
    s.hit = true;
    s.damage = dech.size() * 5;
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    // pojistka: dech se stejným prvním a posledním písmenem se vrací na tebe
    while (s.target.isBoss() && dech[0] == dech[dech.size() - 1]) s.target = t;
    return s;
}
