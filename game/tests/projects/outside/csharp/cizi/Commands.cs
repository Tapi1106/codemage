#nullable enable
using System.Globalization;
using System.Text.RegularExpressions;

namespace Clubroom;

/// <summary>Reads one command line and answers with the text to print.</summary>
public sealed class Commands
{
    private static readonly Regex IdPattern = new("^[a-zA-Z0-9]+$");

    private readonly Schedule _day = new();
    private readonly Dictionary<string, Command> _commands;

    public Commands()
    {
        _commands = new()
        {
            ["pridej"] = new(3, args => Add(args[0], args[1], args[2])),
            ["zrus"] = new(1, args => Cancel(args[0])),
            ["najdi"] = new(1, args => Find(args[0])),
            ["vypis"] = new(0, _ => Show()),
            ["volno"] = new(2, args => Free(args[0], args[1])),
            ["mezery"] = new(0, _ => Gaps()),
            ["prvni"] = new(1, args => First(args[0])),
            ["nejdelsi"] = new(0, _ => Longest()),
            ["mezi"] = new(2, args => Between(args[0], args[1])),
            ["kdy"] = new(1, args => At(args[0])),
            ["pocet"] = new(0, _ => Count()),
            ["pomoc"] = new(0, _ => Help()),
            // BEGIN CHANGE
            ["presun"] = new(3, args => Move(args[0], args[1], args[2])),
            ["celkem"] = new(0, _ => Total()),
            // END CHANGE
        };
    }

    public string Execute(string line)
    {
        var words = line.Split(default(char[]), StringSplitOptions.RemoveEmptyEntries);
        if (words.Length == 0)
        {
            return "";
        }

        if (!_commands.TryGetValue(words[0], out var command))
        {
            return "neznamy prikaz";
        }

        // All command handlers use positional, required arguments.
        var args = words[1..];
        if (args.Length != command.Arity)
        {
            return "chyba";
        }

        try
        {
            return command.Run(args);
        }
        catch (ArgumentException)
        {
            return "chyba";
        }
    }

    private string Add(string id, string start, string end)
    {
        return _day.Reserve(ParseId(id), ParseSlot(start, end));
    }

    private string Cancel(string id)
    {
        return _day.Cancel(ParseId(id));
    }

    private string Find(string id)
    {
        var booking = _day.Lookup(ParseId(id));
        return booking?.ToString() ?? "neznam";
    }

    private string Show()
    {
        return Listing(_day.Ordered());
    }

    private string Free(string start, string end)
    {
        var slot = ParseSlot(start, end);
        return _day.IsAvailable(slot) ? "ano" : "ne";
    }

    private string Gaps()
    {
        return Listing(_day.Gaps());
    }

    private string First(string duration)
    {
        var minutes = ParseMinutes(duration);
        if (minutes == 0 || minutes > Schedule.EndOfDay)
        {
            return "chyba";
        }

        var slot = _day.FirstGap(minutes);
        return slot?.ToString() ?? "obsazeno";
    }

    private string Longest()
    {
        var slot = _day.LongestGap();
        return slot?.ToString() ?? "obsazeno";
    }

    private string Between(string start, string end)
    {
        return Listing(_day.Between(ParseSlot(start, end)));
    }

    private string At(string token)
    {
        var booking = _day.At(ParseMinutes(token));
        return booking?.Id ?? "volno";
    }

    private string Count()
    {
        return _day.Count.ToString();
    }

    private string Help()
    {
        return string.Join(" ", _commands.Keys.OrderBy(name => name, StringComparer.Ordinal));
    }

    // BEGIN CHANGE
    private string Move(string id, string start, string end)
    {
        return _day.Move(ParseId(id), ParseSlot(start, end));
    }

    private string Total()
    {
        return _day.TotalMinutes().ToString();
    }
    // END CHANGE

    private static int ParseMinutes(string text)
    {
        if (!int.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out var minutes))
        {
            throw new ArgumentException("Expected minutes", nameof(text));
        }

        return minutes;
    }

    private static Slot ParseSlot(string start, string end)
    {
        return new Slot(ParseMinutes(start), ParseMinutes(end));
    }

    private static string ParseId(string text)
    {
        return IdPattern.IsMatch(text) ? text : throw new ArgumentException("Bad identifier", nameof(text));
    }

    private static string Listing<T>(IEnumerable<T> items)
    {
        var text = string.Join("\n", items);
        return text.Length > 0 ? text : "prazdno";
    }

    private sealed record Command(int Arity, Func<string[], string> Run);
}
