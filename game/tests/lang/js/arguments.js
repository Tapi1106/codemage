function soucet() { let s = 0; for (let i = 0; i < arguments.length; i++) s += arguments[i]; return s; }
console.log(soucet(1, 2, 3), soucet());
function vypis() { console.log(arguments, Array.from(arguments), [...arguments].join("-"), Array.isArray(arguments), arguments.length); }
vypis(1, "a", null);
function max() { return Math.max.apply(null, arguments); }
console.log(max(3, 9, 4));
function pole() { return Array.prototype.slice.call(arguments, 1); }
console.log(pole(1, 2, 3), Object.prototype.toString.call(arguments_()));
function arguments_() { return arguments; }
const o = { m() { return (() => arguments[0])(); } };
console.log(o.m("šipka"));
