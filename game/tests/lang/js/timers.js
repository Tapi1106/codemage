const t = setTimeout(() => console.log("nikdy"), 5);
clearTimeout(t);
let n = 0;
const i = setInterval(() => { console.log("tik", ++n); if (n === 3) clearInterval(i); }, 100);
setTimeout((a, b) => console.log("args", a, b), 250, "x", 2);
setTimeout(function () { console.log("druhý"); setTimeout(() => console.log("vnořený"), 0); }, 1);
for (var v = 0; v < 3; v++) setTimeout(() => console.log("var", v));
for (let l = 0; l < 3; l++) setTimeout(() => console.log("let", l));
clearTimeout(undefined);
