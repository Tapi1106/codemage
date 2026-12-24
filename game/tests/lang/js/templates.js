const name = "Ada", items = ["hůl", "plášť"];
console.log(`Ahoj ${name}!`, `${1 + 1} = dva`, `${items}`, `${{}}`, `${null} ${undefined}`);
console.log(`první
druhý	tab \n třetí \` \${x} $ {y}`);
console.log(`${items.map((i) => `<${i.toUpperCase()}>`).join("")} ${`vnořený ${`ještě ${name}`}`}`);
const box = (n) => `${"*".repeat(n)}\n`.repeat(n);
console.log(box(3));
console.log(`${name.length > 2 ? `dlouhé (${name.length})` : "krátké"}`, `a${1}${2}b`, `${"}"}`, `${{ a: { b: 2 } }.a.b}`);
console.log(`${[1, [2, [3]]]}`, `${() => 1}`, `${1.50}`, `${true}`);
