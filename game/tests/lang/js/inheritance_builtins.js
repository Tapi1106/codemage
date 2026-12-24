class Stack extends Array { peek() { return this[this.length - 1]; } }
const s = new Stack(); s.push(1, 2); console.log(s, s.peek(), s.length, s instanceof Array, Array.isArray(s));
class ManaError extends Error { constructor(need) { super(`chybí ${need} many`); this.name = "ManaError"; this.need = need; } }
try { throw new ManaError(5); } catch (e) { console.log(e.name, e.message, e.need, e instanceof ManaError, e instanceof Error, e instanceof TypeError, String(e)); }
class Counter extends Map { inc(k) { return this.set(k, (this.get(k) ?? 0) + 1); } }
console.log(new Counter().inc("a").inc("a").inc("b"));
class Shape { area() { return 0; } describe() { return `${this.constructor.name} ${this.area().toFixed(2)}`; } }
class Circle extends Shape { constructor(r) { super(); this.r = r; } area() { return Math.PI * this.r ** 2; } }
class Square extends Shape { constructor(a) { super(); this.a = a; } area() { return this.a ** 2; } }
for (const shape of [new Circle(1), new Square(2), new Shape()]) console.log(shape.describe());
class A { constructor() { this.log = ["A"]; this.init(); } init() { this.log.push("A.init"); } }
class B extends A { field = "B"; init() { super.init(); this.log.push("B.init " + this.field); } }
console.log(new B());
class Base { static create() { return new this(); } who() { return "base"; } }
class Derived extends Base { who() { return "derived+" + super.who(); } static create() { const o = super.create(); o.made = true; return o; } }
console.log(Derived.create().who(), Derived.create());
function Old(name) { this.name = name; }
Old.prototype.hi = function () { return "hi " + this.name; };
const old = new Old("Karel"); console.log(old.hi(), old, old instanceof Old);
const proto = { greet() { return "ahoj " + this.who; } }; const child = Object.create(proto); child.who = "ty";
console.log(child.greet(), Object.keys(child), "greet" in child, child.hasOwnProperty("greet"));
