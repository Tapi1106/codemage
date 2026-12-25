// Stín Dangling – Rány z haldy
Spell halda(Target& t, Target& strazce) {
    int* rany = new int[3]{5, 7, 9};   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i < 3; i++) {
        s.damage += rany[i];
    }
    delete[] rany;
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    return s;
}
