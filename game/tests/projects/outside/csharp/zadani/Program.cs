using System.Text.Json;

var expenses = new Expenses("expenses.json");

while (Console.ReadLine() is { } line)
{
    var words = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
    if (words.Length == 0)
    {
        continue;
    }

    switch (words[0])
    {
        case "pridej":
            if (!expenses.Add(words[1], int.Parse(words[2])))
            {
                Console.WriteLine("chyba");
            }

            break;
        case "soucet":
            Console.WriteLine(expenses.Total(words[1]));
            break;
        case "celkem":
            Console.WriteLine(expenses.Total());
            break;
    }
}

sealed class Expenses
{
    private readonly string _path;
    private readonly Dictionary<string, int> _amounts = new();

    public Expenses(string path)
    {
        _path = path;
        if (File.Exists(path))
        {
            _amounts = JsonSerializer.Deserialize<Dictionary<string, int>>(File.ReadAllText(path)) ?? new();
        }
    }

    public bool Add(string category, int amount)
    {
        if (amount <= 0)
        {
            return false;
        }

        _amounts[category] = Total(category) + amount;
        File.WriteAllText(_path, JsonSerializer.Serialize(_amounts));
        return true;
    }

    public int Total(string category)
    {
        return _amounts.TryGetValue(category, out var amount) ? amount : 0;
    }

    public int Total()
    {
        return _amounts.Values.Sum();
    }
}
