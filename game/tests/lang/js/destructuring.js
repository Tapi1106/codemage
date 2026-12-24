const [a, , b = 10, ...rest] = [1, 2, undefined, 4, 5];
console.log(a, b, rest);
const { x, y: { z = 3, w } = {}, ...others } = { x: 1, y: { w: 4 }, p: 5, q: 6 };
console.log(x, z, w, others);
let m = 1, n = 2;
[m, n] = [n, m];
console.log(m, n);
const o = {};
[o.first, o["second"]] = "ab";
({ m, n: o.third } = { m: 9, n: 8 });
console.log(m, o);
function draw({ width = 10, height = width * 2, color: { name } = { name: "red" } } = {}) { return `${width}x${height} ${name}`; }
console.log(draw(), draw({ width: 3 }), draw({ height: 1, color: { name: "blue" } }));
for (const [k, { v }] of Object.entries({ a: { v: 1 }, b: { v: 2 } })) console.log(k, v);
const key = "dyn";
const { [key]: dynamic, missing } = { dyn: 42 };
console.log(dynamic, missing);
const swap = ([p, q]) => [q, p];
console.log(swap([1, 2]), (({ length }) => length)("text"));
const [c1, c2] = new Set(["s1", "s2", "s3"]);
console.log(c1, c2);
for (const bad of [null, undefined]) try { const { q } = bad; } catch (e) { console.log(e.name); }
try { const [q] = 5; } catch (e) { console.log(e.name); }
const list = [1, 2, 3];
[list[0], list[2]] = [list[2], list[0]];
console.log(list);
