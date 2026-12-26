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
    Spell s;
    Dedic rytir;
    const Predek& p = rytir;   // [EDIT]
    s.hit = true;
    s.damage = p.rana();
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    // pojistka: dokud dědic přeroste předka (6) víc než dvakrát, vrací se na tebe
    while (s.target.isBoss() && p.rana() > 12) s.target = t;
    return s;
}
