import java.util.ArrayList;
import java.util.List;

class Commands {
    private final Schedule day = new Schedule();

    String execute(String line) {
        if (line.isBlank()) {
            return "";
        }
        var words = line.strip().split("\\s+");
        var arity = arity(words[0]);
        if (arity < 0) {
            return "neznamy prikaz";
        }
        if (words.length - 1 != arity) {
            return "chyba";
        }
        try {
            return run(words);
        } catch (IllegalArgumentException e) {
            // Also covers numbers that do not fit into an int.
            return "chyba";
        }
    }

    // Number of arguments, or -1 for an unknown command.
    private static int arity(String name) {
        return switch (name) {
            case "vypis", "mezery", "nejdelsi", "pocet", "pomoc" -> 0;
            case "zrus", "najdi", "prvni", "kdy" -> 1;
            case "volno", "mezi" -> 2;
            case "pridej" -> 3;
            // BEGIN CHANGE
            case "celkem" -> 0;
            case "presun" -> 3;
            // END CHANGE
            default -> -1;
        };
    }

    private String run(String[] words) {
        return switch (words[0]) {
            case "pridej" -> day.reserve(identifier(words[1]), interval(words[2], words[3]));
            case "zrus" -> day.cancel(identifier(words[1]));
            case "najdi" -> day.lookup(identifier(words[1])).map(Booking::text).orElse("neznam");
            case "vypis" -> listBookings(day.ordered());
            case "volno" -> day.available(interval(words[1], words[2])) ? "ano" : "ne";
            case "mezery" -> listSlots(day.gaps());
            case "prvni" -> first(number(words[1]));
            case "nejdelsi" -> day.longestGap().map(Slot::text).orElse("obsazeno");
            case "mezi" -> listBookings(day.between(interval(words[1], words[2])));
            case "kdy" -> day.at(number(words[1])).map(Booking::id).orElse("volno");
            case "pocet" -> String.valueOf(day.count());
            // BEGIN CHANGE
            case "presun" -> day.move(identifier(words[1]), interval(words[2], words[3]));
            case "celkem" -> String.valueOf(day.total());
            // END CHANGE
            default -> help();
        };
    }

    private String first(int minutes) {
        if (minutes == 0 || minutes > Slot.END_OF_DAY) {
            return "chyba";
        }
        return day.firstGap(minutes).map(Slot::text).orElse("obsazeno");
    }

    private static int number(String text) {
        if (!text.matches("[0-9]+")) {
            throw new IllegalArgumentException("Expected minutes");
        }
        return Integer.parseInt(text);
    }

    private static Slot interval(String start, String end) {
        return new Slot(number(start), number(end));
    }

    private static String identifier(String text) {
        if (!text.matches("[a-zA-Z0-9]+")) {
            throw new IllegalArgumentException("Bad identifier");
        }
        return text;
    }

    private static String listBookings(List<Booking> bookings) {
        var lines = new ArrayList<String>();
        for (var booking : bookings) {
            lines.add(booking.text());
        }
        return listing(lines);
    }

    private static String listSlots(List<Slot> slots) {
        var lines = new ArrayList<String>();
        for (var slot : slots) {
            lines.add(slot.text());
        }
        return listing(lines);
    }

    private static String listing(List<String> lines) {
        return lines.isEmpty() ? "prazdno" : String.join("\n", lines);
    }

    private static String help() {
        var names = new ArrayList<>(List.of("pridej", "zrus", "najdi", "vypis", "volno", "mezery",
                "prvni", "nejdelsi", "mezi", "kdy", "pocet", "pomoc"));
        // BEGIN CHANGE
        names.add("presun");
        names.add("celkem");
        // END CHANGE
        return String.join(" ", names.stream().sorted().toList());
    }
}
