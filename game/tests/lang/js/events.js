class Udalosti {
  #posluchaci = {};
  on(j, f) { (this.#posluchaci[j] ??= []).push(f); return () => this.off(j, f); }
  off(j, f) { this.#posluchaci[j] = this.#posluchaci[j]?.filter(x => x !== f); }
  emit(j, ...a) { this.#posluchaci[j]?.forEach(f => f(...a)); return this.#posluchaci[j]?.length ?? 0; }
}
const e = new Udalosti(); const zrus = e.on("hit", (kdo, n) => console.log(`${kdo} -${n}`)); e.on("hit", () => console.log("au"));
console.log(e.emit("hit", "Ork", 5)); zrus(); console.log(e.emit("hit", "Ork", 2), e.emit("nic")); console.log(e);
const o = { jmeno: "Ema", pozdrav() { return "Ahoj " + this?.jmeno; }, sipka: () => typeof this };
const p = o.pozdrav; console.log(o.pozdrav(), p(), p.bind(o)(), p.call({ jmeno: "Jan" }), p.apply({ jmeno: "Eva" }, []));
