const data = { name: "Ohnivá koule", dmg: 12.5, tags: ["fire", null, undefined, () => 1], nested: { ok: true, u: undefined, f() {} }, n: NaN, i: -Infinity, z: -0 };
console.log(JSON.stringify(data));
console.log(JSON.stringify(data, null, 2));
console.log(JSON.stringify([]), JSON.stringify({}), JSON.stringify([[]], null, 1), JSON.stringify("a\"b\\\n\u0001"), JSON.stringify(undefined), JSON.stringify(null), JSON.stringify([undefined]));
console.log(JSON.stringify({ a: 1, b: 2, c: { a: 3, b: 4 } }, ["a", "c"]), JSON.stringify({ a: 1, b: "x" }, (k, v) => (typeof v === "number" ? v * 2 : v)), JSON.stringify({ a: [1, 2] }, null, "--"));
console.log(JSON.stringify({ toJSON() { return { custom: 1 }; } }), JSON.stringify({ 2: "b", 1: "a", z: 1 }), JSON.stringify(new Map([[1, 2]])));
const back = JSON.parse('{"a":[1,2,{"b":null}],"s":"\\u0041\\n","n":-1.5e2,"t":true}');
console.log(back, back.a[2].b, JSON.parse(" 5 "), JSON.parse('"x"'), JSON.parse("[]"));
const clone = JSON.parse(JSON.stringify(back)); clone.a.push(4); console.log(back.a.length, clone.a.length);
for (const bad of ["", "{", "[1,]", "{'a':1}", "{\"a\":1,}", "01", "1 2", "nul", "\"abc", "{\"a\" 1}", "[1 2]", "{\"a\":1 \"b\"}", "tru", "\"\\x\"", "-", "1.", "{\"abcdefghijklmnop\": bad, \"x\": 1}"])
	try { console.log(JSON.parse(bad)); } catch (e) { console.log(e.name + ": " + e.message); }
const loop = { a: { b: {} } }; loop.a.b.c = loop;
try { JSON.stringify(loop); } catch (e) { console.log(e.message); }
const arr = [1]; arr.push(arr); try { JSON.stringify(arr); } catch (e) { console.log(e.message); }
const far = { p: { q: { r: { s: {} } } } }; far.p.q.r.s.t = far; try { JSON.stringify(far); } catch (e) { console.log(e.message); }
