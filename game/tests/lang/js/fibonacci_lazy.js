function* fib() { let [a, b] = [0, 1]; while (true) { yield a; [a, b] = [b, a + b]; } }
function* take(n, it) { let i = 0; if (n <= 0) return; for (const x of it) { yield x; if (++i >= n) return; } }
function* filter(it, f) { for (const x of it) if (f(x)) yield x; }
const suda = filter(fib(), x => x % 2 === 0);
console.log([...take(8, suda)].join(" "));
console.log(fib().take(10).toArray());
console.log(fib().filter(x => x % 3 === 0).map(x => x / 3).take(5).toArray());
console.log(fib().drop(5).take(3).reduce((a, b) => a + b, 0));
console.log(fib().take(5).some(x => x > 2), fib().take(4).every(x => x < 3), fib().find(x => x > 50));
for (const [i, x] of fib().take(3).toArray().entries()) console.log(i, x);
