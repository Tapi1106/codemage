// Výpis čísel: celá bez tečky, desetinná nejkratším zápisem, který dá stejné číslo.
console.log(3, 3.0, 0.1 + 0.2, 1 / 3, 100 / 3, 2 / 3);
console.log(1e21, 1e20, 123456789012345680000, 1e-6, 1e-7, 0.000001234, 1.5e-10);
console.log(5e-324, 1.7976931348623157e308, 4.35, 1.005, 0.1, 100.0);
console.log(NaN, Infinity, -Infinity, -0, 0, [-0], String(-0), `${-0}`);
console.log(9007199254740991, 9007199254740992 + 1, 2 ** 53, 2 ** 64, 2 ** 0.5);
console.log(0xff, 0b1010, 0o17, 1_000_000, .5, 5., 1e3);
console.log((25).toString(2), (255).toString(16), (-255).toString(36), (0).toString(2));
console.log((1.005).toFixed(2), (1.45).toFixed(1), (2.5).toFixed(0), (-1.5).toFixed(0), (1e21).toFixed(2), (0).toFixed(2), (-0.0001).toFixed(2));
console.log((123.456).toPrecision(4), (0.00001).toPrecision(1), (123456).toPrecision(2), (1.25).toPrecision(2), (1e-7).toPrecision(3));
console.log(1.0.toString(), (1e21).toString(), 1.10, 12.50);
console.log(0.1 * 3, 0.7 + 0.1, 0.2 + 0.7, 4.1 * 100, 1.1 * 1.1, 3 * 1.1);
console.log(Number.MAX_SAFE_INTEGER, Number.EPSILON, Number.MIN_VALUE, Number.MAX_VALUE);
