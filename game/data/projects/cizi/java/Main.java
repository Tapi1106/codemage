void main() {
    var commands = new Commands();
    for (var line = IO.readln(); line != null; line = IO.readln()) {
        if (line.strip().equals("konec")) {
            break;
        }
        var reply = commands.execute(line);
        if (!reply.isEmpty()) {
            IO.println(reply);
        }
    }
}
