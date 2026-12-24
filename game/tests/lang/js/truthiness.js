for (const v of [0, -0, NaN, "", null, undefined, false, "0", " ", [], {}, -1, Infinity, () => 0]) {
	console.log(v, v ? "ano" : "ne", !!v, Boolean(v));
}
console.log(0 || "default", 0 ?? "default", "" || "x", "" ?? "x", null ?? undefined ?? 3);
console.log(1 && 2, 0 && 2, "a" && "", null && 1, 1 && 2 && 3, 1 && 0 || 5);
let count = 0;
const touch = (v) => { count++; return v; };
touch(false) && touch(true); touch(true) || touch(true); touch(null) ?? touch(1);
console.log(count);
let a = null, b = 0, c = 1;
a ??= 5; b ||= 6; c &&= 7;
console.log(a, b, c);
const o = { hp: 0 };
o.hp ||= 10; o.mana ??= 3; o.mana &&= o.mana + 1;
console.log(o);
