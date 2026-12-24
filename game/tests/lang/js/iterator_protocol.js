class Rozsah {
  constructor(od, po, krok = 1) { Object.assign(this, { od, po, krok }); }
  [Symbol.iterator]() {
    let x = this.od; const { po, krok } = this;
    return { next: () => x <= po ? { value: (x += krok) - krok, done: false } : { value: undefined, done: true },
      return() { console.log("uklízím"); return {}; } };
  }
}
const r = new Rozsah(1, 9, 2);
console.log([...r], Array.from(r, x => x * 10));
for (const x of r) { if (x > 4) break; console.log(x); }
const [a, b] = r; console.log(a, b);
const [...vse] = r; console.log(vse.length);
console.log(Object.fromEntries([...r].map(x => [x, x ** 2])), new Map([...r].map(x => ["k" + x, x])));
const it = [10, 20][Symbol.iterator]();
console.log(it.next(), it.next(), it.next(), it);
console.log(typeof r[Symbol.iterator], Symbol.iterator in r, Symbol.iterator.toString());
