// Rytíř Dědičnosti – Odkaz předků
class Predek {
public:
    virtual int rana() const { return 6; }
    virtual ~Predek() = default;
};

class Dedic : public Predek {
public:
    int rana() const override {
        return Predek::rana() * 3;   // [EDIT]
    }
};

Spell dedictvi(Target& t, Target& strazce) {
    Dedic rytir;
    const Predek& p = rytir;
    Spell s;
    s.hit = true;
    s.damage = p.rana();
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    return s;
}
