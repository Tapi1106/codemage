// Dělení je vždy desetinné a zbytek má znaménko dělence.
for (const [a, b] of [[7, 2], [-7, 2], [7, -2], [-7, -2], [0, 5], [-0, 5], [5, 0], [-5, 0], [0, 0], [5.5, 2], [-5.5, 2], [1, 0.1]]) {
	console.log(a, b, a / b, a % b, Math.floor(a / b), Math.trunc(a / b));
}
console.log(5 % Infinity, Infinity % 5, 5 % 0, -1 % 1, 1e17 % 7, 0.3 % 0.1);
const wrap = (i, n) => ((i % n) + n) % n;
console.log([-3, -2, -1, 0, 1, 2, 3].map((i) => wrap(i, 3)));
let x = 17;
x /= 4; console.log(x);
x %= 3; console.log(x);
x **= 3; console.log(x);
console.log(2 ** 3 ** 2, (-2) ** 2, 2 ** -1, (-8) ** (1 / 3), 0 ** 0, 1 ** Infinity, NaN ** 0);
