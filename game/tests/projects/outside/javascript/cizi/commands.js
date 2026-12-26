"use strict";

const { Schedule, Slot, END_OF_DAY } = require("./day");

function number(text) {
    if (!/^[0-9]+$/.test(text)) {
        throw new RangeError("Expected minutes");
    }
    return Number(text);
}

function interval(start, end) {
    return new Slot(number(start), number(end));
}

function identifier(text) {
    if (!/^[a-zA-Z0-9]+$/.test(text)) {
        throw new RangeError("Bad identifier");
    }
    return text;
}

function listing(items) {
    return items.join("\n") || "prazdno";
}

class Commands {
    constructor() {
        this.day = new Schedule();
        this.actions = new Map([
            ["pridej", this.add],
            ["zrus", this.cancel],
            ["najdi", this.find],
            ["vypis", this.show],
            ["volno", this.free],
            ["mezery", this.gaps],
            ["prvni", this.first],
            ["nejdelsi", this.longest],
            ["mezi", this.between],
            ["kdy", this.at],
            ["pocet", this.count],
            ["pomoc", this.help],
            // BEGIN CHANGE
            ["presun", this.move],
            ["celkem", this.total],
            // END CHANGE
        ]);
    }

    execute(line) {
        if (!line.trim()) return "";
        const [name, ...args] = line.trim().split(/\s+/);
        const handler = this.actions.get(name);
        if (!handler) return "neznamy prikaz";

        // All command handlers use positional, required arguments.
        if (handler.length !== args.length) return "chyba";
        try {
            return handler.apply(this, args);
        } catch (error) {
            if (error instanceof RangeError) return "chyba";
            throw error;
        }
    }

    add(id, start, end) {
        return this.day.reserve(identifier(id), interval(start, end));
    }

    cancel(id) {
        return this.day.cancel(identifier(id));
    }

    find(id) {
        const booking = this.day.lookup(identifier(id));
        return booking ? booking.toString() : "neznam";
    }

    show() {
        return listing(this.day.ordered());
    }

    free(start, end) {
        const slot = interval(start, end);
        return this.day.available(slot) ? "ano" : "ne";
    }

    gaps() {
        return listing(this.day.gaps());
    }

    first(duration) {
        const minutes = number(duration);
        if (minutes === 0 || minutes > END_OF_DAY) return "chyba";
        const slot = this.day.firstGap(minutes);
        return slot ? slot.toString() : "obsazeno";
    }

    longest() {
        const slot = this.day.longestGap();
        return slot ? slot.toString() : "obsazeno";
    }

    between(start, end) {
        return listing(this.day.between(interval(start, end)));
    }

    at(token) {
        const booking = this.day.at(number(token));
        return booking ? booking.id : "volno";
    }

    count() {
        return String(this.day.count);
    }

    help() {
        return [...this.actions.keys()].sort().join(" ");
    }

    // BEGIN CHANGE
    move(id, start, end) {
        return this.day.move(identifier(id), interval(start, end));
    }

    total() {
        return String(this.day.total());
    }
    // END CHANGE
}

module.exports = Commands;
