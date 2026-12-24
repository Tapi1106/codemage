const o = { jmeno: "Ema", hp: 10, zbran: { typ: "meč", sila: 5.5 }, veci: ["a", null, undefined, () => 1], u: undefined, d: new Date(1e12), t: true };
console.log(JSON.stringify(o)); console.log(JSON.stringify(o, null, 2)); console.log(JSON.stringify(o, ["jmeno", "hp"]), JSON.stringify(o, (k, v) => typeof v === "number" ? v * 2 : v));
console.log(JSON.parse('{"a":[1,2,{"b":null}]}'), JSON.parse('{"d":"2024-01-01","n":5}', (k, v) => k === "d" ? new Date(v) : k === "n" ? undefined : v), JSON.parse(" 5 "), JSON.parse('"x"'));
for (const t of ["{a:1}", "[1,]", "", "{'a':1}", "nic"]) try { JSON.parse(t); } catch (e) { console.log(e.name + ": " + e.message); }
class P { constructor() { this.a = 1; } toJSON() { return { typ: "P", ...this }; } } console.log(JSON.stringify([new P(), new Map([[1, 2]]), new Set([1]), NaN, -0, "ž\n\"", Symbol("x"), 1e21]), JSON.stringify("a"), JSON.stringify(undefined), JSON.stringify({ [Symbol("a")]: 1 }));
const c = {}; c.c = c; try { JSON.stringify(c); } catch (e) { console.log(e.name, e.message.split("\n")[0]); }
console.log(JSON.stringify({ a: [] , b: {} }, null, "\t"), JSON.stringify([[1, [2]]], null, 1));
