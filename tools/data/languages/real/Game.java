// Prolog herních typů pro ověření Javy (docs/LANGUAGES.md, Herní API): podpisy bez chování.
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Předek třídy s řešením: volné funkce hry. */
class Game {
    static void wait(double seconds) {}
    static int rand(int low, int high) { return low; }
    static int level() { return 1; }
    static void print(Object value) { System.out.println(value); }
}

/** Zastupuje java.lang.IO: ten si vstup zapamatuje, každý test ale potřebuje svůj. */
final class IO {
    private static BufferedReader in;
    static String readln() {
        try {
            if (in == null) in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
            return in.readLine();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
    static String readln(String prompt) { print(prompt); return readln(); }
    static void println(Object value) { System.out.println(value); }
    static void println() { System.out.println(); }
    static void print(Object value) { System.out.print(value); System.out.flush(); }
}

enum Element { ARCANE, FIRE, ICE, LIGHTNING, EARTH, POISON, WIND, LIGHT, SHADOW }
enum Event { LOW_HP, ENEMY_KILLED, MANA_EMPTY, HIT, CAST, DASH, LEVEL_UP, SHIELD_BLOCK, PRECISE_HIT }

final class Vec2 {
    public final double x, y;
    Vec2(double x, double y) { this.x = x; this.y = y; }
    double x() { return x; }
    double y() { return y; }
    Vec2 add(Vec2 o) { return new Vec2(x + o.x, y + o.y); }
    Vec2 sub(Vec2 o) { return new Vec2(x - o.x, y - o.y); }
    Vec2 scale(double k) { return new Vec2(x * k, y * k); }
    double length() { return Math.hypot(x, y); }
    Vec2 normalized() { return length() > 0 ? scale(1 / length()) : new Vec2(0, 0); }
    double dot(Vec2 o) { return x * o.x + y * o.y; }
}

class Target {}

class Mage {
    void shoot(Element element, Vec2 direction, int power) {}
    void shoot(Element element, Vec2 direction, int power, double reach) {}
    void heal(int amount) {}
    void shield(int strength, double seconds) {}
    void dash(Vec2 direction) {}
    void recoverMana(int amount) {}
    int hp() { return 1; }
    int maxHp() { return 1; }
    int mana() { return 1; }
    int maxMana() { return 1; }
    Vec2 pos() { return new Vec2(0, 0); }
    Vec2 facing() { return new Vec2(1, 0); }
}

class Enemy {
    int hp() { return 1; }
    int maxHp() { return 1; }
    Vec2 pos() { return new Vec2(0, 0); }
    Element weakness() { return Element.FIRE; }
    boolean isBoss() { return false; }
}

class World {
    Enemy nearestEnemy() { return null; }
    List<Enemy> enemies() { return new ArrayList<>(); }
    double time() { return 0; }
    double distance(Vec2 a, Vec2 b) { return a.sub(b).length(); }
    void summon() {}
}

class Familiar {
    Vec2 pos() { return new Vec2(0, 0); }
    void shoot(Element element, Vec2 direction, int power) {}
}

class Damage {
    public int amount;
    public Element element;
    public boolean critical;
    public int pierce;
    Damage() {}
    Damage(int amount, Element element) { this(amount, element, false, 0); }
    Damage(int amount, Element element, boolean critical, int pierce) {
        this.amount = amount; this.element = element; this.critical = critical; this.pierce = pierce;
    }
}

class Spell {
    public boolean hit;
    public int damage;
    public Element element;
    public Target target;
    public double speed;
    public int count;
    Spell() {}
    Spell(boolean hit, int damage, Element element, Target target) {
        this.hit = hit; this.damage = damage; this.element = element; this.target = target;
    }
}

class Stats {
    public int hp, speed, magic, mana, regen;
    Stats() {}
    Stats(int hp, int speed, int magic, int mana, int regen) {
        this.hp = hp; this.speed = speed; this.magic = magic; this.mana = mana; this.regen = regen;
    }
}
