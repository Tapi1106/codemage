using Clubroom;

var commands = new Commands();

while (Console.ReadLine() is { } line)
{
    if (line.Trim() == "konec")
    {
        break;
    }

    var reply = commands.Execute(line);
    if (reply.Length > 0)
    {
        Console.WriteLine(reply);
    }
}
