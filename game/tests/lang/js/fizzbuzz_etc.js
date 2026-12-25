for (let i = 1; i <= 15; i++) console.log(i % 15 === 0 ? "FizzBuzz" : i % 5 === 0 ? "Buzz" : i % 3 === 0 ? "Fizz" : i);
const prvocislo = n => { if (n < 2) return false; for (let i = 2; i * i <= n; i++) if (n % i === 0) return false; return true; }; console.log([...Array(30).keys()].filter(prvocislo));
const nsd = (a, b) => b ? nsd(b, a % b) : a; console.log(nsd(48, 18), 48 * 18 / nsd(48, 18));
const hanoj = (n, a, b, c) => n === 0 ? 0 : hanoj(n - 1, a, c, b) + 1 + hanoj(n - 1, c, b, a); console.log(hanoj(6, "A", "B", "C"));
const palindrom = s => { const c = s.toLowerCase().replace(/[^\p{L}]/gu, ""); return c === [...c].reverse().join(""); }; console.log(palindrom("Kobyla má malý bok"), palindrom("ahoj"), palindrom("Jelenovi pivo nelej"));
const perm = a => a.length <= 1 ? [a] : a.flatMap((x, i) => perm([...a.slice(0, i), ...a.slice(i + 1)]).map(p => [x, ...p])); console.log(perm([1, 2, 3]).map(p => p.join("")).join());
const cetnost = {}; for (const c of "abrakadabra") cetnost[c] = (cetnost[c] || 0) + 1; console.log(cetnost, Object.entries(cetnost).sort(([, a], [, b]) => b - a)[0]);
console.log("#".repeat(3), Array.from({ length: 4 }, (_, i) => " ".repeat(3 - i) + "*".repeat(2 * i + 1)).join("\n"));
