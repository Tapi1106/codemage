// Rytíř Dědičnosti – Pancéřový náraz
class Pancir {
public:
    Pancir(int pocet, bool pevny) : platy(pocet) {
        pevny = pevny;   // [EDIT] má změnit pancíř, ne parametr
    }
    int naraz() const { return platy * 2; }
    bool jePevny() const { return pevny; }
private:
    int platy;
    bool pevny = true;
};

Spell pancir(Target& t, Target& strazce) {
    Spell s;
    Pancir p(9, false);   // [EDIT]
    s.hit = true;
    s.damage = p.naraz();
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    // pojistka: dokud je pancíř pevný, vrací se náraz na tebe
    while (s.target.isBoss() && p.jePevny()) s.target = t;
    return s;
}
