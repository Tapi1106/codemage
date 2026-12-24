const o = { a: 1, d: new Date(0), v: [1, [2]], m: new Map([["k", { z: 1 }]]), s: new Set([1]), r: /x/g, n: null, u: undefined };
o.self = o;
const k = structuredClone(o);
console.log(k, k !== o, k.v !== o.v, k.self === k, k.m.get("k") !== o.m.get("k"));
k.v[1][0] = 9; console.log(o.v, k.v);
class A { constructor() { this.x = 1; } get y() { return 2; } }
console.log(structuredClone(new A()), structuredClone([1, , 3]), structuredClone("a"));
try { structuredClone({ f() {} }); } catch (e) { console.log(e.name); }
const melka = { ...o, v: [...o.v] }; melka.v[1].push(7); console.log(o.v);
const pres = JSON.parse(JSON.stringify({ d: new Date(0), u: undefined, n: NaN, f() {} })); console.log(pres);
