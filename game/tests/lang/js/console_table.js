console.table([{ jmeno: "Ema", hp: 10 }, { jmeno: "Jan", hp: 7, mana: 3 }]);
console.table([[1, 2], [3, 4]]); console.table([1, "a", null]); console.table({ a: { x: 1 }, b: { x: 2 } });
console.table([{ a: 1, b: 2 }], ["b"]); console.table(new Map([["k", 1]])); console.table("text"); console.table([{ v: [1, 2], o: { z: 1 } }]);
console.group("Skupina"); console.log("uvnitř\ndruhý řádek"); console.group(); console.info({ a: 1 }); console.groupEnd(); console.warn("varování"); console.groupEnd(); console.error("chyba", 5);
console.count(); console.count("x"); console.count(); console.countReset(); console.count(); console.assert(1 === 2, "nesedí", 5); console.assert(true, "ne"); console.dir({ a: { b: { c: {} } } }, { depth: 0 });
console.log("%s má %d let a %i, %f, %o %%", "Ema", 12.5, 12.5, "3.5", 1, "navíc"); console.debug("ladění");
