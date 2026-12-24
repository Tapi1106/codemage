function debounce(f, ms) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; }
function throttle(f, ms) { let ceka = false; return (...a) => { if (ceka) return; f(...a); ceka = true; setTimeout(() => ceka = false, ms); }; }
function memo(f) { const c = new Map(); return n => { if (!c.has(n)) c.set(n, f(n)); return c.get(n); }; }
function once(f) { let hotovo = false, v; return (...a) => hotovo ? v : (hotovo = true, v = f(...a)); }
const d = debounce(x => console.log("debounce", x), 30); d(1); d(2); d(3);
const t = throttle(x => console.log("throttle", x), 30); t(1); t(2);
const fib = memo(n => n < 2 ? n : fib(n - 1) + fib(n - 2)); console.log(fib(80));
const init = once(() => { console.log("init"); return 42; }); console.log(init(), init());
const compose = (...f) => x => f.reduceRight((v, g) => g(v), x); const curry = f => function c(...a) { return a.length >= f.length ? f(...a) : (...b) => c(...a, ...b); };
console.log(compose(x => x + 1, x => x * 2)(5), curry((a, b, c) => a + b + c)(1)(2, 3), curry((a, b) => a * b)(3)(4));
