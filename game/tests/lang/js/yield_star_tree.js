class Uzel {
  constructor(v, l = null, r = null) { this.v = v; this.l = l; this.r = r; }
  *[Symbol.iterator]() {
    if (this.l) yield* this.l;
    yield this.v;
    if (this.r) yield* this.r;
  }
}
const strom = new Uzel(5, new Uzel(2, new Uzel(1), new Uzel(3)), new Uzel(8, null, new Uzel(9)));
console.log([...strom]);
let s = 0; for (const v of strom) s += v;
console.log(s, new Set(strom).size, Math.min(...strom));
function* vnitrni() { const x = yield "a"; console.log("dostal", x); return "vysledek"; }
function* vnejsi() { const r = yield* vnitrni(); yield r; yield* [1, 2]; yield* "áb"; }
const g = vnejsi();
console.log(g.next(), g.next("X"), [...g]);
console.log(strom);
