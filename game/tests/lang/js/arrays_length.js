const a = [1, 2, 3];
a[5] = 6;
console.log(a, a.length, a[4], 4 in a, 5 in a);
a.length = 2; console.log(a);
a.length = 4; console.log(a, a.map((v) => v * 2), a.indexOf(undefined), a.includes(undefined));
let visits = 0; a.forEach(() => visits++); console.log(visits);
for (const v of a) console.log(v);
for (const i in a) console.log(i, typeof i);
console.log([, 1, , 2], [1, 2, ,].length, Array(3), [...Array(2)], new Array(2, 3), new Array("3"));
const b = [1, 2, 3];
delete b[1]; console.log(b, b.length, Object.keys(b));
b.name = "pole"; console.log(b, b.length, Object.keys(b));
console.log(b["0"], b["length"], b[-1], b[1.5], [1, 2, 3]["1"]);
const c = b; c.push(4); console.log(b === c, b.length);
const copy = [...b]; copy.push(5); console.log(b.length, copy.length, copy);
try { new Array(-1); } catch (e) { console.log(e.name, e.message); }
const grow = [1, 2, 3]; let steps = 0;
for (const v of grow) { if (steps++ < 3) grow.push(v * 10); }
console.log(grow, steps);
console.log([1, 2] + "", [] + "", [[]] + "", [[], []] + "", [1, [2, 3]].toString());
console.log([undefined, null], [[1, [2, [3, [4]]]]], [[], {}]);
