function* pocitej(od, po) {
  for (let i = od; i <= po; i++) {
    const krok = yield i;
    if (krok) { console.log("krok", krok); i += krok - 1; }
  }
  return "konec";
}
const g = pocitej(1, 10);
console.log(g.next(), g.next(), g.next(5), g.next());
console.log([...g], g.next());
console.log([...pocitej(1, 4)].map(x => x * x));
console.log(g[Symbol.iterator]() === g, typeof g.next, String(g));
console.log(pocitej, g);
const [a, , b = 7, ...zbytek] = pocitej(3, 8);
console.log(a, b, zbytek);
console.log(Math.max(...pocitej(1, 5)), Array.from(pocitej(1, 3), x => x + 0.5));
