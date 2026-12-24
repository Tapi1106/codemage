const zbozi = [{ n: "meč", t: "zbraň", c: 50 }, { n: "luk", t: "zbraň", c: 40 }, { n: "jablko", t: "jídlo", c: 2 }];
const s = Object.groupBy(zbozi, x => x.t);
console.log(s, Object.keys(s), s["zbraň"].length);
const m = Map.groupBy(zbozi, x => x.c > 10);
console.log(m, m.get(true).map(x => x.n));
console.log(Object.groupBy([1, 2, 3, 4], (x, i) => i % 2 ? "liché" : "sudé"));
for (const [typ, v] of Object.entries(s)) console.log(typ, v.reduce((a, x) => a + x.c, 0));
console.log(Object.groupBy("mississippi", c => c).s.length, Object.groupBy([], x => x));
