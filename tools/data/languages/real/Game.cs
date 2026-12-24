// Prolog herních typů pro ověření C# (docs/LANGUAGES.md, Herní API): podpisy bez chování.
global using System;
global using System.Collections.Generic;
global using System.IO;
global using System.Linq;
global using System.Threading;
global using System.Threading.Tasks;
global using CodeMageGame;
global using static CodeMageGame.Functions;

namespace CodeMageGame
{
    public enum Element { Arcane, Fire, Ice, Lightning, Earth, Poison, Wind, Light, Shadow }
    public enum Event { LowHp, EnemyKilled, ManaEmpty, Hit, Cast, Dash, LevelUp, ShieldBlock, PreciseHit }

    public struct Vec2
    {
        public double X { get; set; }
        public double Y { get; set; }
        public Vec2(double x, double y) { X = x; Y = y; }
        public Vec2 Add(Vec2 o) => new Vec2(X + o.X, Y + o.Y);
        public Vec2 Sub(Vec2 o) => new Vec2(X - o.X, Y - o.Y);
        public Vec2 Scale(double k) => new Vec2(X * k, Y * k);
        public double Length() => Math.Sqrt(X * X + Y * Y);
        public Vec2 Normalized() => Length() > 0 ? Scale(1 / Length()) : new Vec2(0, 0);
        public double Dot(Vec2 o) => X * o.X + Y * o.Y;
        public static Vec2 operator +(Vec2 a, Vec2 b) => a.Add(b);
        public static Vec2 operator -(Vec2 a, Vec2 b) => a.Sub(b);
        public static Vec2 operator *(Vec2 a, double k) => a.Scale(k);
    }

    public class Target { }
    public class Mage
    {
        public void Shoot(Element element, Vec2 direction, int power) { }
        public void Shoot(Element element, Vec2 direction, int power, double reach) { }
        public void Heal(int amount) { }
        public void Shield(int strength, double seconds) { }
        public void Dash(Vec2 direction) { }
        public void RecoverMana(int amount) { }
        public int Hp() => 1;
        public int MaxHp() => 1;
        public int Mana() => 1;
        public int MaxMana() => 1;
        public Vec2 Pos() => default;
        public Vec2 Facing() => new Vec2(1, 0);
    }
    public class Enemy
    {
        public int Hp() => 1;
        public int MaxHp() => 1;
        public Vec2 Pos() => default;
        public Element Weakness() => Element.Fire;
        public bool IsBoss() => false;
    }
    public class World
    {
        public Enemy NearestEnemy() => null;
        public List<Enemy> Enemies() => new List<Enemy>();
        public double Time() => 0;
        public double Distance(Vec2 a, Vec2 b) => a.Sub(b).Length();
        public void Summon() { }
    }
    public class Familiar
    {
        public Vec2 Pos() => default;
        public void Shoot(Element element, Vec2 direction, int power) { }
    }
    public class Damage
    {
        public int Amount { get; set; }
        public Element Element { get; set; }
        public bool Critical { get; set; }
        public int Pierce { get; set; }
        public Damage() { }
        public Damage(int amount, Element element, bool critical = false, int pierce = 0)
        { Amount = amount; Element = element; Critical = critical; Pierce = pierce; }
    }
    public class Spell
    {
        public bool Hit { get; set; }
        public int Damage { get; set; }
        public Element Element { get; set; }
        public Target Target { get; set; }
        public double Speed { get; set; }
        public int Count { get; set; }
        public Spell() { }
        public Spell(bool hit, int damage, Element element, Target target) { Hit = hit; Damage = damage; Element = element; Target = target; }
    }
    public class Stats
    {
        public int Hp { get; set; }
        public int Speed { get; set; }
        public int Magic { get; set; }
        public int Mana { get; set; }
        public int Regen { get; set; }
        public Stats() { }
        public Stats(int hp, int speed, int magic, int mana, int regen) { Hp = hp; Speed = speed; Magic = magic; Mana = mana; Regen = regen; }
    }
    public static class Functions
    {
        public static void Wait(double seconds) { }
        public static int Rand(int low, int high) => low;
        public static int Level() => 1;
        public static void Print(object value) => Console.WriteLine(value);
    }
}
