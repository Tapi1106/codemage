const d = new Date(2024, 1, 28, 10, 30);
console.log(d.getFullYear(), d.getMonth(), d.getDate(), d.getDay(), d.getHours(), d.getMinutes());
console.log(d.toISOString(), d, [d], JSON.stringify({ d }));
d.setDate(d.getDate() + 2); console.log(d.toISOString());
console.log(new Date("2024-03-10") - new Date("2024-03-01"), (new Date("2024-12-24") - new Date("2024-12-01")) / 864e5);
console.log(new Date("2024-02-30").getTime(), new Date("nesmysl"), new Date("x").getTime(), isNaN(new Date("x")));
console.log(new Date(0).toISOString(), new Date("2024-03-07T10:20:30Z").getTime(), Date.UTC(2020, 0, 1), new Date(2020, 11, 31).getMonth());
console.log(new Date(0).toDateString(), new Date(0).toUTCString());
const dnu = (r, m) => new Date(r, m, 0).getDate(); console.log(dnu(2024, 2), dnu(2023, 2), dnu(2024, 12));
try { new Date("x").toISOString(); } catch (e) { console.log(e.name, e.message); }
console.log(new Date("2024-01-01") < new Date("2025-01-01"), +new Date(5), typeof Date.now(), new Date(2024, 0, 1, 0, 0, 0).valueOf());
console.log(new Date("March 7, 2024 10:30").toISOString(), new Date("2024/03/07").getDate(), Date.parse("2024-03-07T12:00:00+02:00"));
console.log(new Date(99, 0).getFullYear(), new Date(2024, 0, 31, 25).toISOString(), typeof new Date(), new Date(1e20));
