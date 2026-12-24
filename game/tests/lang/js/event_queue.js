console.log("začátek");
setTimeout(() => console.log("100"), 100);
setTimeout(() => console.log("0 první"), 0);
setTimeout(() => console.log("1"), 1);
queueMicrotask(() => { console.log("mikro 1"); queueMicrotask(() => console.log("mikro z mikra")); });
queueMicrotask(() => console.log("mikro 2"));
setTimeout((a, b) => console.log("argumenty", a, b), 20, 7, "x");
const cancelled = setTimeout(() => console.log("nikdy"), 5);
clearTimeout(cancelled); clearTimeout(undefined);
setTimeout(() => { console.log("50"); setTimeout(() => console.log("50+10"), 10); queueMicrotask(() => console.log("mikro po 50")); }, 50);
for (let i = 0; i < 3; i++) setTimeout(() => console.log("cyklus", i), 30);
let ticks = 0;
const tick = () => { if (++ticks < 4) setTimeout(tick, 200); else console.log("ticks", ticks); };
tick();
setTimeout(function () { console.log("text delay"); }, "40");
console.log("konec programu");
try { setTimeout(5, 1); } catch (e) { console.log(e.name, e.message); }
