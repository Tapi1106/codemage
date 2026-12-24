const m = new Map([["a", 1], [2, "b"]]);
m.set("c", { x: 1 }).set(NaN, "nan").set(0, "zero");
console.log(m, m.size, m.get("a"), m.get("nic"), m.has(2), m.has("2"), m.get(NaN), m.get(-0));
console.log(m.delete("a"), m.delete("a"), [...m.keys()], [...m.values()], [...m][0]);
m.forEach((v, k) => console.log(k, v));
const s = new Set([3, 1, 3, "1", 1]);
console.log(s, s.size, s.has("1"), s.add(9) === s, [...s], new Set("hello").size, [...new Set([1, 1, 2])]);
s.delete(3); s.forEach((v) => console.log(v));
const byObject = new Map(); const key = {}; byObject.set(key, 1).set({}, 2);
console.log(byObject.get(key), byObject.get({}), byObject.size, byObject);
const counts = new Map(); for (const c of "abracadabra") counts.set(c, (counts.get(c) || 0) + 1);
console.log([...counts].sort(([a, x], [b, y]) => y - x || (a < b ? -1 : 1)), Object.fromEntries(counts));
const live = new Set([1, 2, 3]); let round = 0;
for (const v of live) { if (v === 1) { live.delete(1); live.delete(2); live.add(4); live.add(1); } if (++round > 9) break; console.log("živě", v); }
const it = m.entries(); console.log(it.next(), it.next().done, new Map([[1, 2]]).entries(), new Set([5]).values(), it[0]);
console.log(new Map(), new Set(), new Map([["k", new Map([["i", [1, 2]]])]]), new Set([[1], { a: 1 }]));
m.clear(); console.log(m.size, m);
const a = new Set([1, 2, 3]), b = new Set([2, 3, 4]);
console.log([...a].filter((x) => b.has(x)), new Set([...a, ...b]), JSON.stringify([...a]), JSON.stringify(a));
