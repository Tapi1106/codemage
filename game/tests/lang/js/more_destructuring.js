const { a, b: { c = 5, ...d } = {}, ...e } = { a: 1, b: { x: 2, y: 3 }, z: 9, w: 8 }; console.log(a, c, d, e);
const [x, [y, z = 3] = [], ...r] = [1, [2], 4, 5]; console.log(x, y, z, r); let p = 1, q = 2;[p, q] = [q, p]; console.log(p, q);
function f({ jmeno = "nikdo", vek } = {}, [k, l] = [7, 8]) { return `${jmeno} ${vek} ${k}${l}`; } console.log(f(), f({ vek: 3 }, "ab"), f({ jmeno: null }));
const klic = "dyn"; const { [klic]: dyn, [`x${1}`]: x1 = "vých" } = { dyn: 1 }; console.log(dyn, x1); const o = {}; ({ a: o.a, b: o["b"], c: [o.c] } = { a: 1, b: 2, c: [3] }); console.log(o);
for (const { id, t: [prvni] } of [{ id: 1, t: "ab" }, { id: 2, t: "cd" }]) console.log(id, prvni); for (const [k, v] of Object.entries({ a: 1 })) console.log(k, v); for (const [k, v] of new Map([["m", 2]])) console.log(k, v);
try { const { q } = null; } catch (e) { console.log(e.message); } try { const [q] = undefined; } catch (e) { console.log(e.message); } try { const [q] = {}; } catch (e) { console.log(e.message); }
console.log((({ a, b }) => a + b)({ a: 1, b: 2 }), ((a, b = a * 2, ...c) => [a, b, c])(1), ((a, b) => a + b).length, ((a, b = 1) => 0).length, ((...a) => 0).length);
