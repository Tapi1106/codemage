class Tvar { constructor(n) { this.n = n; } obsah() { return 0; } toString() { return `${this.n}: ${this.obsah().toFixed(2)}`; } static vytvor(...a) { return new this(...a); } }
class Kruh extends Tvar { constructor(r) { super("kruh"); this.r = r; } obsah() { return Math.PI * this.r ** 2; } }
class Ctverec extends Tvar { constructor(a) { super("čtverec"); this.a = a; } obsah() { return this.a ** 2; } toString() { return super.toString() + " cm²"; } }
for (const t of [new Kruh(1), new Ctverec(3), Kruh.vytvor(2)]) console.log(`${t}`, t instanceof Kruh, t.constructor.name);
const Letajici = B => class extends B { let() { return `${this.n} letí`; } }; class Drak extends Letajici(Tvar) {} const dr = new Drak("Šmak"); console.log(dr.let(), dr, Drak.name);
console.log(Object.getPrototypeOf(dr) === Drak.prototype, Drak.prototype instanceof Tvar, Object.getOwnPropertyNames(Kruh.prototype), new Kruh(1));
class Zasobnik extends Array { vrchol() { return this.at(-1); } } const z = new Zasobnik(); z.push(1, 2); console.log(z, z.vrchol(), z.length, z.map(x => x * 2) instanceof Zasobnik, Array.isArray(z));
function Stary(j) { this.j = j; } Stary.prototype.rekni = function () { return "jsem " + this.j; }; const s = new Stary("X"); console.log(s.rekni(), s, s.constructor === Stary);
