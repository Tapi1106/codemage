class Creature {
	static count = 0;
	static #secret = "s";
	kind = "tvor";
	#hp = 10;
	constructor(name, hp) { this.name = name; if (hp !== undefined) this.#hp = hp; Creature.count++; }
	get hp() { return this.#hp; }
	set hp(v) { this.#hp = Math.max(0, v); }
	#hidden() { return "tajné " + this.name; }
	reveal() { return this.#hidden(); }
	hit(n) { this.hp -= n; return this; }
	static secret() { return Creature.#secret; }
	toString() { return `${this.constructor.name}(${this.name}, ${this.#hp})`; }
	has(o) { return #hp in o; }
}
class Dragon extends Creature {
	wings = 2;
	constructor(name) { super(name, 100); this.fire = true; }
	hit(n) { return super.hit(n / 2); }
	get label() { return "drak " + this.name; }
	static hatch() { return new this("mládě"); }
}
class Baby extends Dragon {}
const d = new Dragon("Šmak"), b = new Baby("Malý");
console.log(d, b, String(d), `${b}`);
console.log(d.hit(30).hit(10).hp, d.label, d.reveal(), Creature.count, Dragon.count, Creature.secret(), Dragon.hatch().name);
console.log(d instanceof Dragon, d instanceof Creature, b instanceof Dragon, d instanceof Baby, d.constructor === Dragon, typeof Dragon);
console.log(Object.keys(d), d.hasOwnProperty("hit"), "hit" in d, d.hp = -5, d.hp);
const Anon = class { x = 1; }; console.log(new Anon(), Anon.name, Anon, Dragon);
try { Creature(); } catch (e) { console.log(e.message); }
try { d.nothing(); } catch (e) { console.log(e.message); }
class Temp { static from(f) { return Object.assign(new Temp(), { c: (f - 32) / 1.8 }); } get f() { return this.c * 1.8 + 32; } }
console.log(Temp.from(212), Temp.from(212).f);
try { "use strict"; Temp.from(1).f = 3; } catch (e) { console.log(e.message); }
class P { a = 1; b = this.a + 1; m = () => this.b; } const { m } = new P(); console.log(m(), new P());
console.log(Object.getPrototypeOf(b) === Baby.prototype, Baby.prototype.constructor === Baby, new Dragon("x").toString === Creature.prototype.toString);
