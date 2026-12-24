const f = n => n <= 1n ? 1n : n * f(n - 1n);
console.log(f(25n), String(f(30n)), f(20n).toString().length);
console.log(2n ** 64n, 7n / 2n, -7n / 2n, -7n % 3n, 5n - 8n, -(3n));
console.log(1n < 2, 2n == 2, 2n === 2, 3n > 2n, 0n ? "ano" : "ne", typeof 1n);
console.log(BigInt("12345678901234567890") + 1n, BigInt(2 ** 53) + 1n, Number(10n) + 1, parseInt("12n"));
console.log([3n, 1n, 2n].sort(), [1n, { a: 2n }], `${5n}`, 5n + "x");
console.log((255n).toString(16), BigInt("0xff"), 1n << 70n, 0b101n & 3n, 5n | 8n);
try { 1n + 1; } catch (e) { console.log(e.name + ": " + e.message); }
try { BigInt(1.5); } catch (e) { console.log(e.name + ": " + e.message); }
try { BigInt("abc"); } catch (e) { console.log(e.name + ": " + e.message); }
try { 1n / 0n; } catch (e) { console.log(e.name + ": " + e.message); }
try { JSON.stringify({ a: 1n }); } catch (e) { console.log(e.name + ": " + e.message); }
try { Math.max(1n); } catch (e) { console.log(e.name + ": " + e.message); }
