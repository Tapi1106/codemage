console.log(x, typeof f, typeof g);
var x = 5; var x = 6;
var g = function () { return 1; };
function f() { return typeof vnitrni; var vnitrni = 1; }
console.log(x, f(), g());
if (true) { var ven = "ano"; }
console.log(ven);
for (var i = 0; i < 3; i++) {}
console.log(i);
var fns = []; for (var k = 0; k < 3; k++) fns.push(() => k);
console.log(fns.map(f => f()));
(function () { var x = "uvnitř"; console.log(x); })();
console.log(x);
function obal() { function dvakrat() { return 1; }
function dvakrat() { return 2; } return dvakrat(); }
console.log(obal());
