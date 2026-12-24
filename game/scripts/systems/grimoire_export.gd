class_name GrimoireExport
extends RefCounted
## Export grimoáru (DESIGN_ONBOARDING §8): kouzla a build jako .cpp soubor s komentáři, co je herní API.
## Spolu s ním se zapíše codemage_api.hpp – jednoduchá náhrada herního API, takže soubor jde opravdu
## přeložit běžným kompilátorem (g++ -std=c++20 grimoar.cpp) a spustit mimo hru.

const DIR := "user://export/"

const API_HEADER := """// codemage_api.hpp – náhrada herního API CodeMage pro skutečné C++ (vygenerováno hrou).
// Ve hře tyto typy a funkce dodává herní svět. Tady jen vypisují, co by kouzlo udělalo.
#pragma once
#include <cmath>
#include <iostream>
#include <memory>
#include <random>
#include <string>

enum class Element { Arcane, Fire, Ice, Lightning, Earth, Poison, Wind, Light, Shadow };
enum class Event { LowHp, EnemyKilled, ManaEmpty, Hit, Cast, Dash, LevelUp, ShieldBlock, PreciseHit };

inline const char* elementName(Element e) {
    switch (e) {
    case Element::Arcane: return "Element::Arcane";
    case Element::Fire: return "Element::Fire";
    case Element::Ice: return "Element::Ice";
    case Element::Lightning: return "Element::Lightning";
    case Element::Earth: return "Element::Earth";
    case Element::Poison: return "Element::Poison";
    case Element::Wind: return "Element::Wind";
    case Element::Light: return "Element::Light";
    case Element::Shadow: return "Element::Shadow";
    }
    return "?";
}

struct Vec2 {
    double x = 0, y = 0;
    Vec2() = default;
    Vec2(double x_, double y_) : x(x_), y(y_) {}
    double length() const { return std::sqrt(x * x + y * y); }
    Vec2 normalized() const { double l = length(); return l > 0 ? Vec2(x / l, y / l) : Vec2(); }
    double dot(const Vec2& o) const { return x * o.x + y * o.y; }
    Vec2 rotate(double deg) const {
        double r = deg * 3.14159265358979323846 / 180.0;
        return Vec2(x * std::cos(r) - y * std::sin(r), x * std::sin(r) + y * std::cos(r));
    }
};
inline Vec2 operator+(Vec2 a, Vec2 b) { return {a.x + b.x, a.y + b.y}; }
inline Vec2 operator-(Vec2 a, Vec2 b) { return {a.x - b.x, a.y - b.y}; }
inline Vec2 operator*(Vec2 a, double s) { return {a.x * s, a.y * s}; }
inline std::ostream& operator<<(std::ostream& os, Vec2 v) { return os << "(" << v.x << ", " << v.y << ")"; }

struct Enemy {
    int hp() const { return 30; }
    int maxHp() const { return 30; }
    Vec2 pos() const { return {3, 0}; }
    Element weakness() const { return Element::Fire; }
    bool isBoss() const { return false; }
};

struct World;

struct Familiar {
    virtual ~Familiar() = default;
    virtual void update(World& world) = 0;
    Vec2 pos() const { return {1, 0}; }
    void shoot(Element e, Vec2 dir, int power) {
        std::cout << "familiar.shoot " << elementName(e) << " " << dir << " sila " << power << "\\n";
    }
};

struct World {
    Enemy dummy;
    std::unique_ptr<Familiar> familiar;
    void summon(Familiar* helper) {
        familiar.reset(helper);
        std::cout << "summon\\n";
    }
    Enemy* nearestEnemy() { return &dummy; }
    double distance(Vec2 a, Vec2 b) const { return (a - b).length(); }
    double time() const { return 0.0; }
};

struct Mage {
    void shoot(Element e, Vec2 dir, int power) { std::cout << "shoot " << elementName(e) << " " << dir << " sila " << power << "\\n"; }
    void heal(int amount) { std::cout << "heal " << amount << "\\n"; }
    void shield(int strength, double seconds) { std::cout << "shield " << strength << " na " << seconds << " s\\n"; }
    void dash(Vec2 dir) { std::cout << "dash " << dir << "\\n"; }
    int hp() const { return 100; }
    int maxHp() const { return 100; }
    void recoverMana(int amount) { std::cout << "recoverMana " << amount << "\\n"; }
    int mana() const { return 100; }
    int maxMana() const { return 100; }
    Vec2 pos() const { return {0, 0}; }
    Vec2 facing() const { return {0, 1}; }
};

struct Stats { int hp = 0; int speed = 0; int magic = 0; int mana = 0; int regen = 0; };
inline int level() { return 1; }

// print(…) ve hře = std::cout ve skutečném C++ (bool se ve hře vypisuje jako true/false).
inline void printOne(bool b) { std::cout << (b ? "true" : "false"); }
inline void printOne(Element e) { std::cout << elementName(e); }
template <typename T> void printOne(const T& v) { std::cout << v; }
template <typename... Args> void print(const Args&... args) { (printOne(args), ...); std::cout << "\\n"; }

inline void wait(double) {}
inline int rand(int lo, int hi) {
    static std::mt19937 gen(1);
    return std::uniform_int_distribution<int>(lo, hi)(gen);
}
"""


## Zdrojový text exportu (bez zápisu na disk).
static func build_source() -> String:
	var parts: Array[String] = []
	parts.append("// Grimoár hráče CodeMage – vyexportováno %s." % Time.get_date_string_from_system())
	parts.append("// Přeložíš ho skutečným kompilátorem:  g++ -std=c++20 -Wall grimoar.cpp -o grimoar   (MSVC: cl /std:c++20 /EHsc grimoar.cpp)")
	parts.append("// Herní API (Mage, World, Element, print, wait, rand…) nahrazuje soubor codemage_api.hpp.")
	parts.append("#include \"codemage_api.hpp\"")
	parts.append("")
	var names: Array[String] = []
	for i in GameState.grimoire.size():
		var s: SpellData = GameState.grimoire[i]
		if s.is_empty():
			continue
		var fn := "cast_%d" % (i + 1)
		parts.append("// Slot %d: %s%s" % [i + 1, s.name, "" if s.ok else "   (POZOR: ve hře obsahuje chyby)"])
		parts.append(_rename_cast(s.code, fn).strip_edges())
		parts.append("")
		names.append(fn)
	if GameState.build_code.strip_edges() != "":
		parts.append("// Oltář Sebe – vlastnosti mága")
		parts.append(GameState.build_code.strip_edges())
		parts.append("")
	parts.append("int main() {")
	parts.append("    Mage me;")
	parts.append("    World world;")
	for fn in names:
		parts.append("    std::cout << \"--- %s ---\\n\";" % fn)
		parts.append("    %s(me, world);" % fn)
	if GameState.build_code.contains("Stats build()"):
		parts.append("    Stats s = build();")
		parts.append("    std::cout << \"build: hp \" << s.hp << \", speed \" << s.speed << \", magic \" << s.magic << \"\\n\";")
	parts.append("    return 0;")
	parts.append("}")
	return "\n".join(parts) + "\n"


## Zapíše grimoar.cpp a codemage_api.hpp do user://export/. Vrací absolutní cestu ke grimoar.cpp ("" = chyba).
static func export_files() -> String:
	DirAccess.make_dir_recursive_absolute(DIR)
	var language := CodeLanguage.current()
	if not language.is_cpp():
		var path := DIR + "grimoar." + language.extension
		var listing := FileAccess.open(path, FileAccess.WRITE)
		if listing == null:
			return ""
		listing.store_line("%s CodeMage · %s. Spells use the in-game API." % [language.comment, language.label])
		for i in GameState.grimoire.size():
			var spell: SpellData = GameState.grimoire[i]
			if not spell.is_empty():
				listing.store_line("\n%s %d. %s" % [language.comment, i + 1, spell.name])
				listing.store_line(RegEx.create_from_string("\\b([Cc]ast)\\(").sub(spell.code, "$1_%d(" % (i + 1)))
		listing.close()
		return ProjectSettings.globalize_path(path)
	var f := FileAccess.open(DIR + "grimoar.cpp", FileAccess.WRITE)
	if f == null:
		return ""
	f.store_string(build_source())
	f.close()
	var h := FileAccess.open(DIR + "codemage_api.hpp", FileAccess.WRITE)
	if h == null:
		return ""
	h.store_string(API_HEADER)
	h.close()
	return ProjectSettings.globalize_path(DIR + "grimoar.cpp")


static func _rename_cast(code: String, fn: String) -> String:
	return RegEx.create_from_string("\\bvoid\\s+cast\\s*\\(").sub(code, "void %s(" % fn)
