const id = Symbol("id"), id2 = Symbol("id");
const o = { [id]: 1, jmeno: "x", [Symbol()]: 2 };
console.log(id === id2, id.toString(), id.description, typeof id, Symbol().description);
console.log(o, o[id], Object.keys(o), JSON.stringify(o), id in o, Object.getOwnPropertySymbols(o).length);
console.log(Symbol.for("a") === Symbol.for("a"), Symbol.keyFor(Symbol.for("a")), [id]);
for (const k in o) console.log(k);
const kopie = { ...o }; console.log(kopie[id]);
class Teplota { constructor(c) { this.c = c; } [Symbol.toPrimitive](hint) { return hint === "string" ? `${this.c} °C` : this.c; } get [Symbol.toStringTag]() { return "Teplota"; } }
const t = new Teplota(20);
console.log(`${t}`, t + 1, t > 10, String(t), Object.prototype.toString.call(t));
class Sude { static [Symbol.hasInstance](n) { return n % 2 === 0; } }
console.log(2 instanceof Sude, 3 instanceof Sude);
try { `${id}`; } catch (e) { console.log(e.message); }
try { id + ""; } catch (e) { console.log(e.message); }
try { new Symbol(); } catch (e) { console.log(e.message); }
