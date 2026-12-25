class Ucet {
  #zustatek = 0; static #pocet = 0; static { Ucet.verze = "1." + Ucet.#pocet; }
  constructor(v) { this.vlastnik = v; Ucet.#pocet++; }
  #over(c) { if (c <= 0) throw new RangeError("Částka musí být kladná"); }
  vloz(c) { this.#over(c); this.#zustatek += c; return this; }
  get zustatek() { return this.#zustatek; }
  set zustatek(v) { console.log("nejde", v); }
  static pocet() { return Ucet.#pocet; }
  static je(x) { return #zustatek in x; }
}
const u = new Ucet("Ema").vloz(100).vloz(50);
u.zustatek = 5; console.log(u, u.zustatek, Ucet.pocet(), Ucet.verze, Ucet.je(u), Ucet.je({}));
try { u.vloz(-1); } catch (e) { console.log(e instanceof RangeError, `${e}`); }
console.log(Object.keys(u), JSON.stringify(u), u["#zustatek"]);
