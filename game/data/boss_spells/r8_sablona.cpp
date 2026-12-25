// Generický Mág – Kouzlo pro každý typ
template<typename T>
T zdvoj(T sila) {
    return sila * 2;
}

Spell sablona(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = zdvoj(9.5);   // [EDIT]
    s.element = Element::Arcane;
    s.target = t;   // [EDIT]
    return s;
}
