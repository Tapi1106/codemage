// Stín Dangling – Rány z haldy
Spell halda(Target& t, Target& strazce) {
    int* rany = new int[3]{5, 7, 9};
    int* posledni = rany + 1;       // [EDIT] má mířit na poslední ránu
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i < 3; i++) {   // [EDIT]
        s.damage += rany[i];
    }
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    // pojistka: dokud ukazatel nemíří na devítku, vrací se rány na tebe
    while (s.target.isBoss() && *posledni != 9) s.target = t;
    delete[] rany;
    return s;
}
