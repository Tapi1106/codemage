static class ExpensesTests
{
    public static void Run()
    {
        var path = Path.Combine(Path.GetTempPath(), Path.GetRandomFileName());
        try
        {
            var expenses = new Expenses(path);
            Check(expenses.Add("vlak", 9), "positive amount");
            Check(!expenses.Add("vlak", 0), "zero amount");
            Check(new Expenses(path).Total() == 9, "total after restart");
        }
        finally
        {
            File.Delete(path);
        }
    }

    private static void Check(bool ok, string what)
    {
        if (!ok)
        {
            throw new InvalidOperationException(what);
        }
    }
}
