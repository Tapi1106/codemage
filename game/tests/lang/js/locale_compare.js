const slova = ["zebra", "čáp", "chata", "cibule", "had", "ibis", "šnek", "sova", "řeka", "ruka", "žába", "Adam", "auto", "ányz", "dům", "ďábel", "úl", "ucho", "éra", "eso", "ňadro", "nos"];
console.log([...slova].sort((a, b) => a.localeCompare(b, "cs")).join(" "));
console.log([...slova].sort().join(" "));
console.log([...slova].sort(new Intl.Collator("cs").compare).join(" "));
console.log("a".localeCompare("b"), "b".localeCompare("a"), "a".localeCompare("a"), "a".localeCompare("A"), "a".localeCompare("á", "cs"), "č".localeCompare("d", "cs"));
console.log(["10", "9", "2", "1"].sort((a, b) => a.localeCompare(b, undefined, { numeric: true })), "a".localeCompare("Á", "cs", { sensitivity: "base" }));
const lide = [{ j: "Žižka", v: 3 }, { j: "Černý", v: 2 }, { j: "Chalupa", v: 5 }, { j: "Cimrman", v: 1 }, { j: "Hus", v: 9 }];
console.log(lide.sort((a, b) => a.j.localeCompare(b.j, "cs")).map(x => x.j));
console.log("résumé".localeCompare("resume", "en"), "a b".localeCompare("ab", "cs"), "a-b".localeCompare("ab", "cs"), "Zeď".localeCompare("zem", "cs"));
