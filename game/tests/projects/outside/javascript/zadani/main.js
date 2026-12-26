const fs = require("node:fs");
const path = "expenses.json";
const expenses = new Map(fs.existsSync(path) ? JSON.parse(fs.readFileSync(path, "utf8")) : []);
for (const line of fs.readFileSync(0, "utf8").split(/\r?\n/)) {
    const [command, key, value] = line.split(" ");
    if (command === "pridej") {
        const amount = Number(value);
        if (amount <= 0) {
            console.log("chyba");
            continue;
        }
        expenses.set(key, (expenses.get(key) || 0) + amount);
        fs.writeFileSync(path, JSON.stringify([...expenses]));
    } else if (command === "soucet") {
        console.log(expenses.get(key) || 0);
    } else if (command === "celkem") {
        console.log([...expenses.values()].reduce((sum, item) => sum + item, 0));
    }
}
