const d = new Date(Date.UTC(2024, 8, 5));
for (const locale of ["cs", "en-GB"])
  for (const weekday of [undefined, "long"]) for (const year of [undefined, "numeric"]) for (const month of ["numeric", "2-digit", "long", "short"]) for (const day of [undefined, "numeric", "2-digit"])
    if (day || !weekday) console.log(weekday, day, month, year, "=", d.toLocaleDateString(locale, { weekday, day, month, year }));
