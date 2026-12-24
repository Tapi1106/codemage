/* Prolog herních typů pro ověření C: podpisy podle c_check.gd a c_types.gd, těla nic nedělají. */
#ifndef CODEMAGE_H
#define CODEMAGE_H
#pragma GCC system_header

typedef int Element;
enum { ELEMENT_ARCANE, ELEMENT_FIRE, ELEMENT_ICE, ELEMENT_LIGHTNING, ELEMENT_EARTH, ELEMENT_POISON, ELEMENT_WIND,
       ELEMENT_LIGHT, ELEMENT_SHADOW };
typedef int Event;
enum { EVENT_LOW_HP, EVENT_ENEMY_KILLED, EVENT_MANA_EMPTY, EVENT_HIT, EVENT_CAST, EVENT_DASH, EVENT_LEVEL_UP,
       EVENT_SHIELD_BLOCK, EVENT_PRECISE_HIT };

typedef struct Mage Mage;
typedef struct World World;
typedef struct Enemy Enemy;
typedef struct Familiar Familiar;
typedef struct Target Target;
typedef struct { double x, y; } Vec2;
typedef struct { int amount; int element; _Bool critical; int pierce; } Damage;
typedef struct { _Bool hit; int damage; int element; Target *target; double speed; int count; } Spell;
typedef struct { int hp, speed, magic, mana, regen; } Stats;

static inline Vec2 vec2_add(Vec2 a, Vec2 b) { return (Vec2){a.x + b.x, a.y + b.y}; }
static inline Vec2 vec2_sub(Vec2 a, Vec2 b) { return (Vec2){a.x - b.x, a.y - b.y}; }
static inline Vec2 vec2_scale(Vec2 a, double k) { return (Vec2){a.x * k, a.y * k}; }
static inline double vec2_length(Vec2 a) { return a.x * a.x + a.y * a.y; }
static inline Vec2 vec2_normalized(Vec2 a) { return a; }
static inline double vec2_dot(Vec2 a, Vec2 b) { return a.x * b.x + a.y * b.y; }

static inline void mage_shoot(Mage *me, int element, Vec2 direction, int power, ...) {}
static inline void mage_heal(Mage *me, int amount) {}
static inline void mage_shield(Mage *me, int strength, double seconds) {}
static inline void mage_dash(Mage *me, Vec2 direction) {}
static inline void mage_recover_mana(Mage *me, int amount) {}
static inline int mage_hp(Mage *me) { return 1; }
static inline int mage_max_hp(Mage *me) { return 1; }
static inline int mage_mana(Mage *me) { return 1; }
static inline int mage_max_mana(Mage *me) { return 1; }
static inline Vec2 mage_pos(Mage *me) { return (Vec2){0, 0}; }
static inline Vec2 mage_facing(Mage *me) { return (Vec2){1, 0}; }
static inline Enemy *world_nearest_enemy(World *world) { return 0; }
static inline int world_enemies(World *world, Enemy *out[], int max) { return 0; }
static inline double world_time(World *world) { return 0; }
static inline double world_distance(World *world, Vec2 a, Vec2 b) { return 0; }
static inline void world_summon(World *world) {}
static inline int enemy_hp(Enemy *enemy) { return 1; }
static inline int enemy_max_hp(Enemy *enemy) { return 1; }
static inline Vec2 enemy_pos(Enemy *enemy) { return (Vec2){0, 0}; }
static inline int enemy_weakness(Enemy *enemy) { return 0; }
static inline _Bool enemy_is_boss(Enemy *enemy) { return 0; }
static inline Vec2 familiar_pos(Familiar *owl) { return (Vec2){0, 0}; }
static inline void familiar_shoot(Familiar *owl, int element, Vec2 direction, int power) {}
static inline void wait(double seconds) {}
static inline int rand_between(int low, int high) { return low; }
static inline int level(void) { return 1; }
#endif
