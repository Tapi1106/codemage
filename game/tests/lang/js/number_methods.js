console.log((3.14159).toFixed(2), (10).toFixed(2), (0.000001).toFixed(7), (1234.5678).toFixed(), (-1.005).toFixed(2), (0.5).toFixed(), (1.5).toFixed(), 1e-10.toFixed(2), (123.456).toFixed(10), (5e-7).toFixed(6));
console.log((0).toPrecision(3), (1234.5).toPrecision(2), (99.99).toPrecision(3), (0.00123).toPrecision(2), (5).toPrecision(5), (1e21).toPrecision(3), (-1.5).toPrecision(1));
console.log(7..toString(), (7).toString().length, (3.7).toString(10), (1000).toString(36), 12.0.toString(16));
console.log(Number("  \n 5 \t"), Number("1,5"), Number("--5"), Number("+5"), Number(false), Number([]), Number(["7"]), Number("1_000"), Number("0x"), Number("1e1000"));
console.log(0.1 + 0.2 === 0.3, Math.abs(0.1 + 0.2 - 0.3) < Number.EPSILON, 9007199254740993, 0.1 + 0.2 - 0.3, 1 - 0.9, 1e16 + 1, 123456789 * 987654321);
console.log(1 / -0, -1 / 0, 0 * -1, -5 % 5, Math.round(-0.4), JSON.stringify(-0), (-0).toFixed(1), -0 + 0, [0].includes(-0), [-0].join());
console.log(1.7976931348623157e308 * 10, 5e-324 / 2, 2 ** 1023 * 2, 1e308 + 1e308, -1e999, 2 ** -1074);
console.log(4.35 * 100, 1.1 + 2.2, 0.57 * 100, 8.2 - 0.2, 1.4 * 3, 33.33 * 3, 1.13 * 1e5, 19.99 * 3, 0.1 ** 2, 1.1 ** 10);
