// Rytíř Dědičnosti – Pancéřový náraz
class Pancir {
public:
    Pancir(int pocet) : platy(pocet) {}
    int naraz() const { return platy * 2; }
private:
    int platy;
};

Spell pancir(Target& t, Target& strazce) {
    Pancir p(9);   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = p.naraz();
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    return s;
}
