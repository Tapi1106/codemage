function* zdroj() {
  try {
    console.log("otevřeno");
    yield 1; yield 2; yield 3;
  } catch (e) {
    console.log("chyba", e.message);
    yield "náhrada";
  } finally {
    console.log("zavřeno");
  }
}
for (const x of zdroj()) { console.log(x); if (x === 2) break; }
const g = zdroj();
g.next();
console.log(g.throw(new Error("ups")));
console.log(g.next(), g.return(9), g.next());
const h = zdroj();
console.log(h.return(5), h.next());
function f() { for (const x of zdroj()) return x; }
console.log(f());
const [prvni] = zdroj();
console.log(prvni);
try { for (const x of zdroj()) throw new TypeError("uvnitř"); } catch (e) { console.log(e.name, e.message); }
