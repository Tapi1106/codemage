function greet(name = "nikdo", mark = name.length) { return name + mark; }
console.log(greet(), greet("Eva"), greet(undefined, "!"), greet(null ?? "x", null));
const sum = (...n) => n.reduce((a, b) => a + b, 0);
console.log(sum(), sum(1), sum(1, 2, 3), sum(...[4, 5], 6, ...new Set([7, 7])));
function rest(first, ...others) { return [first, others, others.length]; }
console.log(rest(1, 2, 3), rest(1), rest.length, greet.length, sum.length, ((a, b) => 0).length);
function none() {}
const obj = () => ({ a: 1 });
console.log(none(), obj(), (() => {})(), (function () { return 7; })());
const apply = (f, times, x) => times === 0 ? x : apply(f, times - 1, f(x));
console.log(apply((x) => x * 2, 10, 1));
function early(n) { for (const v of [1, 2, 3]) { if (v === n) return "našel " + v; } return "nic"; }
console.log(early(2), early(9));
const person = { name: "Jan", hello() { return "já " + this.name; }, arrow: function () { return [1].map(() => this.name); } };
console.log(person.hello(), person.arrow());
const loose = person.hello;
try { loose(); } catch (e) { console.log(e.message); }
console.log(person.hello.call({ name: "Eva" }), person.hello.apply({ name: "Petr" }, []), person.hello.bind({ name: "Bára" })());
const plus = (a, b) => a + b;
console.log(plus.bind(null, 5)(6), plus.name, none.name, (() => 1).name, plus.bind(null).name, plus.call(null, 1, 2));
console.log(String(plus), none + "");
let order = [];
const t = (x) => { order.push(x); return x; };
plus(t(1), t(2)) + t(3) * t(4);
console.log(order);
