const count = Number(readline());
let total = 0; const names = [];
for (let i = 0; i < count; i++) { const [name, value] = readline().split(" "); names.push(name); total += Number(value); }
print(names, total);
let line; while ((line = readline()) !== null) print(`[${line}]`, line.length, line === "");
print(readline(), readline());
