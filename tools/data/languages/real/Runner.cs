// Běží v kontejneru: každou úlohu z /work/jobs.json přeloží Roslynem zvlášť a spustí její testy.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.Loader;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

class AssertFailed : Exception { public AssertFailed(string m) : base(m) { } }

class Throwing : TraceListener
{
    public override void Write(string m) { }
    public override void WriteLine(string m) { }
    public override void Fail(string m) => throw new AssertFailed(m);
    public override void Fail(string m, string detail) => throw new AssertFailed(m + " " + detail);
}

class Limited : StringWriter
{
    public override void Write(char value) { Guard(); base.Write(value); }
    public override void Write(string value) { Guard(); base.Write(value); }
    public override void Write(char[] buffer, int index, int count) { Guard(); base.Write(buffer, index, count); }
    void Guard() { if (GetStringBuilder().Length > 100000) throw new InvalidOperationException("výstup je příliš dlouhý"); }
}

class Runner
{
    static readonly string Log = "/work/results.jsonl", Progress = "/work/progress.txt";
    static readonly TextWriter Console_ = Console.Out;

    static int Main()
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.DefaultThreadCurrentUICulture = CultureInfo.InvariantCulture;
        Trace.Listeners.Clear();
        Trace.Listeners.Add(new Throwing());
        var jobs = JsonDocument.Parse(File.ReadAllText("/work/jobs.json")).RootElement.EnumerateArray().ToList();
        var skip = new HashSet<int>();
        var done = new HashSet<string>();
        string started = null;
        foreach (var line in File.Exists(Progress) ? File.ReadAllLines(Progress) : new string[0])
        {
            var words = line.Split(' ');
            if (words[0] == "skip") skip.Add(int.Parse(words[1]));
            if (words[0] == "start") started = words[1] + " " + words[2];
            if (words[0] == "done") { done.Add(words[1] + " " + words[2]); started = null; }
        }
        if (started != null && !done.Contains(started))   // minulý běh na tomhle testu spadl
        {
            var words = started.Split(' ');
            Record(int.Parse(words[0]), int.Parse(words[1]), new { status = "crash", error = "proces spadl (přetečený zásobník?)" });
            File.AppendAllText(Progress, "done " + started + "\nskip " + words[0] + "\n");
            skip.Add(int.Parse(words[0]));
        }

        var references = Directory.GetFiles(Directory.GetDirectories("/usr/share/dotnet/packs/Microsoft.NETCore.App.Ref")[0] + "/ref/net9.0", "*.dll")
            .Select(path => (MetadataReference)MetadataReference.CreateFromFile(path)).ToArray();
        var prolog = File.ReadAllText("/work/Game.cs");
        var pending = Enumerable.Range(0, jobs.Count).Where(j => !skip.Contains(j)
            && Enumerable.Range(0, jobs[j].GetProperty("cases").GetArrayLength()).Any(c => !done.Contains(j + " " + c))).ToList();
        var built = new (byte[] image, string error)[jobs.Count];
        Parallel.ForEach(pending, j =>
        {
            try { built[j] = Compile(jobs[j], prolog, references); }
            catch (Exception e) { built[j] = (null, e.ToString()); }
        });

        foreach (var j in pending)
        {
            var (image, error) = built[j];
            if (error != null)
            {
                File.AppendAllText(Log, JsonSerializer.Serialize(new { job = j, compile = error }) + "\n");
                File.AppendAllText(Progress, "skip " + j + "\n");
                continue;
            }
            var cases = jobs[j].GetProperty("cases").EnumerateArray().ToList();
            for (var c = 0; c < cases.Count; c++)
            {
                if (done.Contains(j + " " + c)) continue;
                File.AppendAllText(Progress, "start " + j + " " + c + "\n");
                var result = jobs[j].GetProperty("kind").GetString() == "compile" ? new { status = "ok" } : Test(jobs[j], c, cases[c], image);
                Record(j, c, result ?? new { status = "timeout" });
                File.AppendAllText(Progress, "done " + j + " " + c + "\n");
                if (result == null)   // zaseknuté vlákno nejde ukončit, proto celý proces
                {
                    File.AppendAllText(Progress, "skip " + j + "\n");
                    Environment.Exit(3);
                }
            }
        }
        return 0;
    }

    static void Record(int job, int test, object result)
    {
        var fields = new Dictionary<string, object> { ["job"] = job, ["case"] = test };
        foreach (var p in result.GetType().GetProperties()) fields[p.Name] = p.GetValue(result);
        File.AppendAllText(Log, JsonSerializer.Serialize(fields) + "\n");
    }

    static (byte[], string) Compile(JsonElement job, string prolog, MetadataReference[] references)
    {
        var options = CSharpParseOptions.Default.WithLanguageVersion(LanguageVersion.CSharp13).WithPreprocessorSymbols("DEBUG", "TRACE");
        var kind = job.GetProperty("kind").GetString();
        var code = job.GetProperty("code").GetString();
        if (kind != "program")
            code = Wrap(CSharpSyntaxTree.ParseText(code, options).GetCompilationUnitRoot(), job.GetProperty("members").GetString());
        var trees = new[] { CSharpSyntaxTree.ParseText(prolog, options, "Game.cs"), CSharpSyntaxTree.ParseText(code, options, "reseni.cs") };
        var compilation = CSharpCompilation.Create("Reseni", trees, references,
            new CSharpCompilationOptions(kind == "program" ? OutputKind.ConsoleApplication : OutputKind.DynamicallyLinkedLibrary,
                nullableContextOptions: NullableContextOptions.Disable));
        var stream = new MemoryStream();
        var emitted = compilation.Emit(stream);
        if (emitted.Success) return (stream.ToArray(), null);
        var errors = emitted.Diagnostics.Where(d => d.Severity == DiagnosticSeverity.Error).Take(5).Select(d =>
        {
            var line = d.Location.SourceTree == null ? "" : d.Location.SourceTree.GetText().Lines[d.Location.GetLineSpan().StartLinePosition.Line].ToString().Trim();
            return d.Id + ": " + d.GetMessage() + (line == "" ? "" : "  « " + line + " »");
        });
        return (null, string.Join("\n", errors));
    }

    // Funkce a proměnné mimo třídu patří do třídy __Q, typy zůstávají vně.
    static string Wrap(CompilationUnitSyntax unit, string harness)
    {
        var head = new StringBuilder();
        var types = new StringBuilder();
        var members = new StringBuilder();
        var statements = new StringBuilder();
        foreach (var u in unit.Usings) head.AppendLine(u.ToString());
        foreach (var member in unit.Members)
        {
            if (member is GlobalStatementSyntax global)
            {
                if (global.Statement is LocalFunctionStatementSyntax || global.Statement is LocalDeclarationStatementSyntax)
                    members.AppendLine(global.Statement.ToFullString());
                else statements.AppendLine(global.Statement.ToFullString());
            }
            else if (member is MethodDeclarationSyntax || member is FieldDeclarationSyntax) members.AppendLine(member.ToFullString());
            else types.AppendLine(member.ToFullString());
        }
        return head + "public class __Q\n{\n" + members + "public void __Top()\n{\n" + statements + "}\n" + harness + "\n}\n" + types;
    }

    // Null = časový limit.
    static object Test(JsonElement job, int number, JsonElement test, byte[] image)
    {
        var context = new AssemblyLoadContext("test", isCollectible: true);   // nové statické proměnné pro každý test
        var output = new Limited { NewLine = "\n" };
        object value = null;
        Exception failure = null;
        var thread = new Thread(() =>
        {
            try
            {
                var assembly = context.LoadFromStream(new MemoryStream(image));
                if (job.GetProperty("kind").GetString() == "program")
                {
                    var entry = assembly.EntryPoint;
                    value = entry.Invoke(null, entry.GetParameters().Length == 0 ? null : new object[] { new string[0] });
                    if (value is Task task) { task.GetAwaiter().GetResult(); value = null; }
                }
                else
                {
                    var type = assembly.GetType("__Q");
                    var self = Activator.CreateInstance(type);
                    type.GetMethod("__Top").Invoke(self, null);
                    value = type.GetMethod("__t" + number).Invoke(self, null);
                }
                value = Plain(value, 0);
            }
            catch (Exception e) { failure = e; }
        }) { IsBackground = true };
        Console.SetIn(new StringReader(test.GetProperty("stdin").GetString()));
        Console.SetOut(output);
        thread.Start();
        var finished = thread.Join(3000);
        Console.SetOut(Console_);
        if (!finished) return null;
        context.Unload();
        if (failure != null)
        {
            while (failure is TargetInvocationException || failure is TypeInitializationException) failure = failure.InnerException;
            return new { status = "error", error = failure.GetType().Name + ": " + failure.Message, stdout = output.ToString() };
        }
        return new { status = "ok", value, stdout = output.ToString() };
    }

    static object Plain(object v, int depth)
    {
        if (depth > 32) throw new InvalidOperationException("výsledek je příliš hluboký");
        if (v == null || v is bool || v is string) return v;
        if (v is char ch) return ch.ToString();
        if (v is Enum) return Convert.ToInt64(v);
        if (v is double d) return double.IsFinite(d) ? d : d.ToString();
        if (v is float f) return float.IsFinite(f) ? (double)f : f.ToString();
        if (v.GetType().IsPrimitive || v is decimal) return v;
        if (v is IDictionary map)
        {
            var result = new Dictionary<string, object>();
            foreach (DictionaryEntry e in map) result[Convert.ToString(e.Key, CultureInfo.InvariantCulture)] = Plain(e.Value, depth + 1);
            return result;
        }
        if (v is IEnumerable list) return list.Cast<object>().Select(x => Plain(x, depth + 1)).ToList();
        var type = v.GetType();
        var game = type.Namespace == "CodeMageGame";
        const BindingFlags own = BindingFlags.Instance | BindingFlags.Public;
        var members = new Dictionary<string, object>();
        foreach (var p in type.GetProperties(own).Where(p => p.GetIndexParameters().Length == 0 && p.CanRead))
            members[game ? p.Name.ToLowerInvariant() : p.Name] = Plain(p.GetValue(v), depth + 1);
        foreach (var field in type.GetFields(own)) members[field.Name] = Plain(field.GetValue(v), depth + 1);
        if (members.Count == 0)
            foreach (var field in type.GetFields(BindingFlags.Instance | BindingFlags.NonPublic))
                members[field.Name] = Plain(field.GetValue(v), depth + 1);
        return members;
    }
}
