const o = { _t: 20, get teplota() { return this._t + " °C"; }, set teplota(v) { if (typeof v !== "number") throw new TypeError("číslo!"); this._t = v; } };
o.teplota = 25; console.log(o.teplota, o); try { o.teplota = "x"; } catch (e) { console.log(e.message); }
Object.defineProperty(o, "id", { value: 7, enumerable: false }); console.log(o.id, Object.keys(o), o);
try { o.id = 8; } catch (e) { console.log(e.message); }
try { delete o.id; } catch (e) { console.log(e.message); }
console.log(Object.getOwnPropertyDescriptor(o, "id"), Object.getOwnPropertyNames(o));
const z = Object.freeze({ a: 1, v: [1] }); z.v.push(2); try { z.a = 2; } catch (e) { console.log(e.message); } try { z.b = 2; } catch (e) { console.log(e.message); }
console.log(z, Object.isFrozen(z), Object.isFrozen(z.v));
const s = Object.seal({ a: 1 }); s.a = 5; try { s.b = 1; } catch (e) { console.log(e.message); } try { delete s.a; } catch (e) { console.log(e.message); } console.log(s, Object.isSealed(s));
Object.defineProperty(o, "dvakrat", { get() { return this._t * 2; }, enumerable: true, configurable: true }); console.log(o.dvakrat, o);
