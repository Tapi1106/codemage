const s = "a😀b";
console.log(s.length, [...s].length, s.charCodeAt(1), s.codePointAt(1), s.indexOf("b"), s.slice(3), s.split("b"), s.at(-1));
console.log([...s], Array.from(s, (c) => c.length), "příliš".length, "příliš".toUpperCase(), "Ž".toLowerCase());
for (const c of "ž😀") console.log(c, c.length);
console.log("😀".padStart(4, "-"), "x😀y".replace("😀", "?"), "x😀y".includes("😀"), "x😀y".lastIndexOf("y"));
console.log(String.fromCharCode(72, 105), String.fromCharCode(0xd83d, 0xde00), String.fromCodePoint(128512, 65));
console.log("č" < "d", ["č", "c", "d", "z", "a"].sort(), "á" === "á");
