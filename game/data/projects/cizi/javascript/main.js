"use strict";

const { createInterface } = require("node:readline");
const Commands = require("./commands");

async function run(input, output) {
    const commands = new Commands();
    const lines = createInterface({ input, crlfDelay: Infinity });
    for await (const line of lines) {
        if (line.trim() === "konec") break;
        const reply = commands.execute(line);
        if (reply) output.write(reply + "\n");
    }
}

if (require.main === module) {
    run(process.stdin, process.stdout).catch(error => {
        console.error(error.message);
        process.exitCode = 1;
    });
}

module.exports = run;
