const counter = () => { let n = 0; return { up: () => ++n, down: () => --n, get value() { return n; } }; };
const a = counter(), b = counter();
a.up(); a.up(); b.down();
console.log(a.value, b.value);
const later = [];
for (let i = 0; i < 3; i++) { later.push(() => i); i += 0; }
console.log(later.map((f) => f()));
const changed = [];
for (let i = 0; i < 3; i++) { changed.push(() => i++); }
console.log(changed[0](), changed[0](), changed[1](), changed[2]());
const words = [];
for (const w of ["a", "b"]) words.push(() => w);
for (const k in { x: 1, y: 2 }) words.push(() => k);
console.log(words.map((f) => f()).join(""));
let shared; const all = [];
for (shared = 0; shared < 3; shared++) all.push(() => shared);
console.log(all.map((f) => f()));
const memo = (f) => { const cache = new Map(); return (n) => { if (!cache.has(n)) cache.set(n, f(n)); return cache.get(n); }; };
let calls = 0;
const square = memo((n) => { calls++; return n * n; });
console.log(square(4), square(4), square(5), calls);
const add = (x) => (y) => (z) => x + y + z;
console.log(add(1)(2)(3));
let i = 0; const whileFns = [];
while (i < 3) { const j = i * 10; whileFns.push(() => j + i); i++; }
console.log(whileFns.map((f) => f()));
const compose = (...fs) => (x) => fs.reduceRight((v, f) => f(v), x);
console.log(compose((x) => x + 1, (x) => x * 2)(5));
