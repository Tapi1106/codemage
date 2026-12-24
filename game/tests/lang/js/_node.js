// Zapíše vedle každého programu výstup ze skutečného Node: node game/tests/lang/js/_node.js
// Programy běží v přísném režimu a v čase UTC jako v CodeMage. Vstup je v souboru .in, print a readline doplní předehra.
const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

for (const file of fs.readdirSync(__dirname).filter((name) => name.endsWith(".js") && !name.startsWith("_"))) {
	const base = path.join(__dirname, file.slice(0, -3));
	const input = fs.existsSync(base + ".in") ? fs.readFileSync(base + ".in", "utf8").replaceAll("\r\n", "\n") : "";
	const lines = input === "" ? [] : input.replace(/\n$/, "").split("\n");
	const prelude = `"use strict";console.error=console.warn=console.log;const print=console.log,readline=(l=>()=>l.length?l.shift():null)(${JSON.stringify(lines)});{`;
	const run = spawnSync(process.execPath, ["-"], { input: prelude + fs.readFileSync(base + ".js", "utf8") + "\n}", encoding: "utf8", env: { ...process.env, TZ: "UTC" } });
	if (run.status !== 0) {
		console.error(`${file}: ${run.stderr}`);
		process.exitCode = 1;
	}
	fs.writeFileSync(base + ".txt", run.stdout);
}
