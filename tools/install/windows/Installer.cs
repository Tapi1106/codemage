using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Net;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

internal static class Installer
{
    private const string Manifest = "https://raw.githubusercontent.com/Tapi1106/codemage/main/tools/install/release.tsv";
    private const string Release = "https://github.com/Tapi1106/codemage/releases/download";
    private const string Package = "CodeMage-Windows-x86_64.zip";
    // Oficiální archivy vydavatelů: jazyky, název, složka, MB ke stažení, MB na disku, nejdelší cesta uvnitř,
    // adresa, SHA-256, program. Git potřebují projekty mimo hru ve všech jazycích. Pořadí je i pořadí stahování.
    private const string ToolList =
        "sql\tSQL (SQLite)\tsqlite-3.55.0\t5\t10\t17\thttps://sqlite.org/2026/sqlite-tools-win-x64-3550000.zip\tdc37d68b0009281e489531dbd76b078161e5d002a08056ec4f79e6e31542ebfe\tsqlite3.exe\n" +
        "python\tPython\tpython-3.14.11\t32\t113\t86\thttps://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.zip\t3cc72b5a42e613a1927f9fcf8c595760164fb488ec86db37bda4d6c6f0e75d6e\tpython.exe\n" +
        "javascript\tJavaScript (Node.js)\tnode-26.15.1\t39\t108\t125\thttps://nodejs.org/dist/v26.15.1/node-v26.15.1-win-x64.zip\td2547f11d5f9b9d227c73ae32ce7c47ea9acfdf1fe77421268909c5e0c37de1e\tnode-v26.15.1-win-x64/node.exe\n" +
        "git\tGit\tgit-2.56.1\t50\t122\t63\thttps://github.com/git-for-windows/git/releases/download/v2.56.1.windows.2/MinGit-2.56.1.2-64-bit.zip\te9a9cad9be796c049d2bf709aadb728d85615011675b8e0c67548bda66f30d28\tcmd/git.exe\n" +
        "java\tJava (OpenJDK)\tjava-25.0.5\t135\t290\t74\thttps://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_windows_hotspot_25.0.5.1_2.zip\t849d380ab0a64d9098e7d3a2de28beb73841c3b255c8284f019ccd8748c5eb5b\tjdk-25.0.5.1+2/bin/javac.exe\n" +
        "cpp c\tC++ a C (GCC)\tgcc-16.2.0\t264\t951\t111\thttps://github.com/brechtsanders/winlibs_mingw/releases/download/16.2.0posix-23.1.3-14.0.0-ucrt-r3/winlibs-x86_64-posix-seh-gcc-16.2.0-mingw-w64ucrt-14.0.0-r3.zip\t3c69305081e4a647144339a936244fcf7d3d9e558319e1ad7be2cd2886d4b6a1\tmingw64/bin/g++.exe\n" +
        "csharp\tC# (.NET)\tdotnet-10.0.405\t290\t774\t145\thttps://builds.dotnet.microsoft.com/dotnet/Sdk/10.0.405/dotnet-sdk-10.0.405-win-x64.zip\td88229e853e254122027af63a802d62bbc70e3e83779b1a7adfebb00def9c794\tdotnet.exe\n";
    private static readonly string[] FilmSizes = { "1,6", "0,6" }; // Ověřuje build_films.py.
    private static readonly string ThisExe = Assembly.GetExecutingAssembly().Location;
    private static readonly Regex Version = new Regex(@"\Av[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9][a-zA-Z0-9.-]*)?\z");
    private static readonly Regex Hash = new Regex(@"\A[a-f0-9]{64}\z");

    [STAThread]
    private static int Main(string[] args)
    {
        ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
        if (args.Length == 2 && args[0] == "--replace-launcher")
        {
            try { return ReplaceLauncher(args[1]); }
            catch (Exception error) { Console.Error.WriteLine(error.Message); return 1; }
        }
        if (args.Length == 2 && args[0] == "--tools")
        {
            try { InstallTools(ToolsRoot(), args[1].Split(','), Console.WriteLine); return 0; }
            catch (PathTooLongException error) { Console.Error.WriteLine(error.Message); return 4; }
            catch (Exception error) { Console.Error.WriteLine(error.Message); return 1; }
        }
        if (args.Length == 2 && args[0] == "--get-films")
        {
            try { InstallFilms(ToolsRoot(), new FileInfo(ThisExe).DirectoryName, args[1], false, Console.WriteLine); return 0; }
            catch (NoSpaceException error) { Console.Error.WriteLine(error.Message); return 5; }
            catch (Exception error) { Console.Error.WriteLine(error.Message); return 1; }
        }
        bool testPlay = args.Length == 2 && args[0] == "--play" && args[1] == "--test";
        if (testPlay || ((args.Length == 2 || args.Length == 3) && args[0] == "--test"))
        {
            try
            {
                string manifest = args.Length == 3 ? File.ReadAllText(args[2]) : null;
                string root = testPlay ? Path.GetDirectoryName(ThisExe) : Path.GetFullPath(args[1]);
                var game = InstallOrPlay(root, testPlay, Console.WriteLine, manifest);
                if (!testPlay) CopyLauncher(root);
                using (var process = Process.Start(GameProcess(root, game, "--headless --quit-after 8")))
                {
                    if (!process.WaitForExit(30000)) throw new IOException("Hra se při zkoušce neukončila.");
                    return process.ExitCode;
                }
            }
            catch (Exception error) { Console.Error.WriteLine(error); return 1; }
        }
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        bool play = args.Length == 1 && args[0] == "--play";
        Application.Run(new SetupWindow(play));
        return 0;
    }

    private static string UpdateBase()
    {
        string value = Environment.GetEnvironmentVariable("CODEMAGE_UPDATE_BASE");
        if (value == null) return null;
        if (!Regex.IsMatch(value, @"\Ahttp://(?:127\.0\.0\.1|localhost):[1-9][0-9]{0,4}\z") ||
            int.Parse(value.Substring(value.LastIndexOf(':') + 1)) > 65535)
            throw new IOException("Neplatná místní adresa aktualizací.");
        return value;
    }

    private static void Download(string url, string file, bool manifest = false, Action<int> percent = null)
    {
        Uri address = new Uri(url);
        bool local = address.Scheme == "http";
        var elapsed = Stopwatch.StartNew();
        int limit = manifest ? 10000 : 7200000;
        for (int i = 0; i <= 5; i++)
        {
            var request = (HttpWebRequest)WebRequest.Create(address);
            if (local) request.Proxy = null;
            request.AllowAutoRedirect = false;
            request.Timeout = Math.Min(manifest ? 10000 : 30000, Math.Max(1, limit - (int)elapsed.ElapsedMilliseconds));
            request.ReadWriteTimeout = request.Timeout;
            using (var response = (HttpWebResponse)request.GetResponse())
            {
                if ((int)response.StatusCode >= 300 && (int)response.StatusCode < 400)
                {
                    Uri next;
                    if (!Uri.TryCreate(address, response.Headers["Location"], out next) ||
                        (local ? next.Authority != address.Authority || next.Scheme != "http" : next.Scheme != "https"))
                        throw new IOException("Nepovolené přesměrování aktualizace.");
                    address = next;
                    continue;
                }
                if (response.StatusCode != HttpStatusCode.OK) break;
                using (var input = response.GetResponseStream())
                using (var output = File.Create(file))
                {
                    byte[] buffer = new byte[65536];
                    int count, shown = -1;
                    while ((count = input.Read(buffer, 0, buffer.Length)) != 0)
                    {
                        if (elapsed.ElapsedMilliseconds > limit) throw new IOException("Čas pro stažení vypršel.");
                        if (manifest && output.Length + count > 4096) throw new IOException("Seznam vydání je příliš dlouhý.");
                        output.Write(buffer, 0, count);
                        if (percent == null || response.ContentLength <= 0) continue;
                        int done = (int)(output.Length * 100 / response.ContentLength);
                        if (done != shown) percent(shown = done);
                    }
                    if (response.ContentLength >= 0 && output.Length != response.ContentLength)
                        throw new IOException("Stahování bylo přerušeno.");
                }
                return;
            }
        }
        throw new IOException("Stažení aktualizace se nezdařilo.");
    }

    private static void Extract(string url, string hash, string archive, string destination, string local = null, Action<int> percent = null)
    {
        if (local == null)
            Download(url, archive, false, percent);
        else
            archive = local;
        Verify(archive, hash, url);
        ZipFile.ExtractToDirectory(archive, destination);
    }

    private static void Verify(string file, string hash, string url)
    {
        using (var reader = File.OpenRead(file))
        using (var sha = SHA256.Create())
            if (BitConverter.ToString(sha.ComputeHash(reader)).Replace("-", "").ToLowerInvariant() != hash)
                throw new IOException("Kontrolní součet nesouhlasí: " + url);
    }

    // Zámek vznikne až po vytvoření složky. Bez naší značky se nic nemaže.
    private const string Owner = ".codemage-setup.lock";

    private static void CleanStage(string stage, bool stale)
    {
        try
        {
            if ((File.GetAttributes(stage) & FileAttributes.ReparsePoint) != 0) return;
            string owner = Path.Combine(stage, Owner);
            if (stale)
            {
                if (!Regex.IsMatch(Path.GetFileName(stage), @"\A\.setup-[0-9a-f]{32}\z")) return;
                using (File.Open(owner, FileMode.Open, FileAccess.Read, FileShare.None)) { }
            }
            // Značka zmizí až poslední. Když antivirus nějaký soubor drží, příští běh složku pozná a dokončí to.
            foreach (string entry in Directory.GetFileSystemEntries(stage))
            {
                if (String.Equals(entry, owner, StringComparison.OrdinalIgnoreCase)) continue;
                if (Directory.Exists(entry)) Directory.Delete(entry, true);
                else File.Delete(entry);
            }
            Directory.Delete(stage, true);
        }
        catch (IOException) { } // Živý instalátor má značku výhradně otevřenou.
        catch (UnauthorizedAccessException) { }
    }

    private sealed class Tool
    {
        internal string[] Languages;
        internal string Label, Folder, Url, Hash, Program;
        internal int Download, Disk, Longest;

        internal bool Shared { get { return Languages[0] == "git"; } }

        // Pracovní složka přidá k cestě 43 znaků a Windows jich souboru dovolí 259.
        internal bool TooLong(string root) { return root.Length + 43 + Longest > 255; }

        internal string Path(string root) { return System.IO.Path.Combine(root, Folder, Program.Replace('/', '\\')); }

        internal bool Installed(string root) { return File.Exists(Path(root)); }
    }

    private static List<Tool> Tools(string list = ToolList)
    {
        return list.Split(new[] { '\n' }, StringSplitOptions.RemoveEmptyEntries).Select(line => line.Split('\t')).Select(f => new Tool {
            Languages = f[0].Split(' '), Label = f[1], Folder = f[2], Download = int.Parse(f[3]), Disk = int.Parse(f[4]),
            Longest = int.Parse(f[5]), Url = f[6], Hash = f[7], Program = f[8]
        }).ToList();
    }

    // Hra volá přibalenou kopii ve složce launcher. Přenosná hra má nástroje u sebe, instalovaná vedle verzí.
    private static string ToolsRoot()
    {
        var folder = new FileInfo(ThisExe).Directory;
        if (folder.Name != "launcher") throw new IOException("Nástroje stahuje jen kopie přibalená ke hře.");
        var game = folder.Parent;
        return Version.IsMatch(game.Name) && File.Exists(Path.Combine(game.Parent.FullName, "active.txt")) ?
            game.Parent.FullName : game.FullName;
    }

    // Hra i ručně spuštěné okno mohou chtít totéž, druhý proto počká na prvního.
    private static FileStream Lock(string root, string name, Action<string> status, int limit = 7200)
    {
        for (int i = 0; ; i++)
        {
            try
            {
                return new FileStream(Path.Combine(root, name), FileMode.OpenOrCreate, FileAccess.ReadWrite,
                    FileShare.None, 1, FileOptions.DeleteOnClose);
            }
            catch (IOException error) { if (error.HResult != unchecked((int)0x80070020) || i >= limit) throw; }
            catch (UnauthorizedAccessException) { if (i == 5) throw; }   // soubor, který předchozí držitel právě maže
            if (i == 1) status("Čekám, až hra dokončí stahování…");
            Thread.Sleep(1000);
        }
    }

    private static bool OnPath(string program)
    {
        foreach (string folder in (Environment.GetEnvironmentVariable("PATH") ?? "").Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
        {
            try { if (File.Exists(Path.Combine(folder.Trim().Trim('"'), program))) return true; }
            catch (ArgumentException) { }
        }
        return false;
    }

    // Hráčův vlastní Git stačí.
    private static bool NeedsGit(string root)
    {
        return !Tools().First(tool => tool.Shared).Installed(root) && !OnPath("git.exe");
    }

    private const string LongPath = "Složka instalace má moc dlouhou cestu. Vyber kratší, třeba C:\\Hry\\CodeMage.";

    // wanted jsou jazyky a případně git. Chyba jednoho nástroje nezastaví ostatní, hra bez nich běží dál.
    private static void InstallTools(string root, string[] wanted, Action<string> status)
    {
        string testBase = UpdateBase();
        List<Tool> tools = Tools();
        if (testBase != null)
        {
            string file = Path.GetTempFileName();
            try { Download(testBase + "/tools.tsv", file, true); tools = Tools(File.ReadAllText(file)); }
            finally { File.Delete(file); }
            if (tools.Any(tool => !tool.Url.StartsWith(testBase + "/"))) throw new IOException("Neplatná místní adresa nástroje.");
        }
        if (!tools.Any(tool => tool.Languages.Intersect(wanted).Any())) throw new IOException("Neznámý jazyk.");
        var failed = new List<string>();
        string reason = "";
        bool onlyLong = true;
        using (Lock(root, ".tools.lock", status))
        {
            var missing = tools.Where(tool => tool.Languages.Intersect(wanted).Any() && !tool.Installed(root)).ToList();
            foreach (Tool tool in missing)
            {
                string title = tool.Label + (missing.Count > 1 ? " (" + (missing.IndexOf(tool) + 1) + " z " + missing.Count + ")" : "");
                try
                {
                    // Dřív než se cokoli stáhne: rozbalení by na dlouhé cestě selhalo pokaždé znovu.
                    if (tool.TooLong(root)) throw new PathTooLongException();
                    InStage(root, stage => { InstallTool(root, stage, tool, title, status); return null; });
                }
                catch (Exception error)
                {
                    Console.Error.WriteLine(tool.Label + ": " + error.Message);
                    failed.Add(tool.Label);
                    reason = error is PathTooLongException ? LongPath : error.Message;
                    onlyLong = onlyLong && error is PathTooLongException;
                }
            }
        }
        if (failed.Count == 0) return;
        string message = "Nepodařilo se přidat: " + string.Join(", ", failed) + ". " + reason;
        if (onlyLong) throw new PathTooLongException(message);
        throw new IOException(message);
    }

    private static void InstallTool(string root, string stage, Tool tool, string title, Action<string> status)
    {
        string files = Path.Combine(stage, "t");
        status("Stahuji " + title + "…");
        Extract(tool.Url, tool.Hash, Path.Combine(stage, "t.zip"), files, null, percent => status(percent < 100 ?
            "Stahuji " + title + " · " + percent + " %" : "Rozbaluji " + title + "…"));
        string program = Path.Combine(files, tool.Program.Replace('/', '\\'));
        string bin = Path.GetDirectoryName(program);
        RunProbe(program, "--version", bin);
        if (tool.Program.EndsWith("g++.exe"))
        {
            string source = Path.Combine(stage, "probe.cpp");
            string probe = Path.Combine(stage, "probe.exe");
            File.WriteAllText(source, "#include <concepts>\nstatic_assert(std::integral<int>);\nint main() {}\n");
            RunProbe(program, "-std=c++20 \"" + source + "\" -o \"" + probe + "\"", bin);
            RunProbe(probe, "", bin);
        }
        string target = Path.Combine(root, tool.Folder);
        for (int i = 0; ; i++)
        {
            // Antivirus čerstvě rozbalené soubory chvíli drží.
            try
            {
                if (Directory.Exists(target)) Directory.Move(target, Path.Combine(stage, "old" + i));
                Directory.Move(files, target);
                return;
            }
            catch (IOException) { if (i == 10) throw; }
            catch (UnauthorizedAccessException) { if (i == 10) throw; }
            Thread.Sleep(1000);
        }
    }

    private sealed class NoSpaceException : IOException
    {
        internal NoSpaceException() : base("Na disku není dost místa pro filmy.") { }
    }

    private sealed class Film
    {
        internal string File, Hash, Release;
        internal long Size;

        internal string Path(string root) { return System.IO.Path.Combine(root, "films", File); }

        internal bool Installed(string root)
        {
            var info = new FileInfo(Path(root));
            return info.Exists && info.Length == Size;
        }
    }

    // Seznam filmů dostává hra s sebou: kvalita, film, soubor, velikost, SHA-256, vydání. Zdroj je tools/install/build_films.py.
    private static List<Film> Films(string launcher, string quality)
    {
        var films = new List<Film>();
        foreach (string line in File.ReadAllLines(Path.Combine(launcher, "films.tsv")))
        {
            string[] f = line.Split('\t');
            if (f.Length != 6 || f[0] != quality) continue;
            long size;
            if (!Regex.IsMatch(f[2], @"\A[a-z0-9_-]+\.ogv\z") || !long.TryParse(f[3], out size) || size <= 0 ||
                !Hash.IsMatch(f[4]) || !Regex.IsMatch(f[5], @"\A[a-z0-9-]+\z"))
                throw new IOException("Seznam filmů je poškozený.");
            films.Add(new Film { File = f[2], Size = size, Hash = f[4], Release = f[5] });
        }
        if (films.Count == 0) throw new IOException("Neznámá kvalita filmů.");
        return films;
    }

    // Každý film je samostatný soubor: přerušené stahování naváže dalším a chyba jednoho nezastaví ostatní.
    // onlyFirst stáhne jen úvod, zbytek si po spuštění dotáhne hra.
    private static void InstallFilms(string root, string launcher, string quality, bool onlyFirst, Action<string> status)
    {
        List<Film> films = Films(launcher, quality);
        if (onlyFirst) films = films.Take(1).ToList();
        string source = UpdateBase() ?? Release;
        int failed = 0, inRow = 0;
        string reason = "";
        // Poslední volba platí: kdo právě stahuje jinou kvalitu, po rozdělaném filmu skončí a pustí zámek.
        string wanted = Path.Combine(root, ".films.wanted");
        try { File.WriteAllText(wanted, quality); }
        catch (IOException) { }
        using (Lock(root, ".films.lock", status, int.MaxValue))
        {
            var missing = films.Where(film => !film.Installed(root)).ToList();
            long total = missing.Sum(film => film.Size), done = 0;
            long free = long.MaxValue;
            try { free = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(root))).AvailableFreeSpace; }
            catch (ArgumentException) { } // Síťová složka volné místo nehlásí.
            if (total > 0 && free < total + 200000000L) throw new NoSpaceException();
            foreach (Film film in missing)
            {
                try { if (File.ReadAllText(wanted) != quality) break; }
                catch (IOException) { }
                for (int attempt = 0; ; attempt++)
                {
                    try
                    {
                        InStage(root, stage => {
                            string file = Path.Combine(stage, "film.ogv");
                            string url = source + "/" + film.Release + "/" + film.File;
                            Download(url, file, false, percent =>
                                status("Stahuji filmy · " + (done + film.Size * percent / 100) * 100 / total + " %"));
                            Verify(file, film.Hash, url);
                            Directory.CreateDirectory(Path.Combine(root, "films"));
                            if (File.Exists(film.Path(root))) File.Delete(film.Path(root));
                            File.Move(file, film.Path(root));
                            return null;
                        });
                        inRow = 0;
                        break;
                    }
                    catch (Exception error)
                    {
                        reason = error.Message;
                        Console.Error.WriteLine(film.File + ": " + error.Message);
                        if (attempt == 0) { Thread.Sleep(2000); continue; }
                        failed++;
                        inRow++;
                        break;
                    }
                }
                done += film.Size;
                if (inRow == 3) break; // Spadlé připojení: nečekat na vypršení u všech zbylých filmů.
            }
        }
        if (failed > 0) throw new IOException("Filmy se nepodařilo stáhnout celé. " + reason);
    }

    // Hra do v0.1.41 hledá GCC od instalátoru jen v PATH. Novější si složky nástrojů přidává sama.
    private static ProcessStartInfo GameProcess(string root, string game, string arguments)
    {
        var start = new ProcessStartInfo(Path.Combine(game, "CodeMage.exe"), arguments) {
            WorkingDirectory = game, UseShellExecute = false
        };
        Tool compiler = Tools().First(tool => tool.Program.EndsWith("g++.exe"));
        if (compiler.Installed(root))
            start.EnvironmentVariables["PATH"] = Path.GetDirectoryName(compiler.Path(root)) + ";" + Environment.GetEnvironmentVariable("PATH");
        return start;
    }

    private static void RunProbe(string path, string arguments, string bin)
    {
        var start = new ProcessStartInfo(path, arguments) { UseShellExecute = false, CreateNoWindow = true };
        start.EnvironmentVariables["PATH"] = bin + ";" + Environment.GetEnvironmentVariable("PATH");
        using (var process = Process.Start(start))
        {
            if (!process.WaitForExit(60000)) { process.Kill(); throw new IOException("Zkouška nástroje vypršela: " + Path.GetFileName(path)); }
            if (process.ExitCode != 0) throw new IOException("Zkouška nástroje se nezdařila: " + Path.GetFileName(path));
        }
    }

    private static string Install(string root, bool play, Action<string> status, string manifest)
    {
        if (!Environment.Is64BitOperatingSystem)
            throw new InvalidOperationException("CodeMage vyžaduje 64bitový systém Windows.");
        return InStage(root, stage => Update(root, stage, play, status, manifest));
    }

    private static string InStage(string root, Func<string, string> work)
    {
        Directory.CreateDirectory(root);
        foreach (string old in Directory.EnumerateDirectories(root, ".setup-*")) CleanStage(old, true);
        string stage = Path.Combine(root, ".setup-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(stage);
        try
        {
            using (File.Open(Path.Combine(stage, Owner), FileMode.CreateNew, FileAccess.Write, FileShare.None))
                return work(stage);
        }
        finally { CleanStage(stage, false); }
    }

    private static System.Version Number(string tag)
    {
        Match m = Regex.Match(tag, @"\Av([0-9]{1,6})\.([0-9]{1,6})\.([0-9]{1,6})");
        return m.Success ? new System.Version(int.Parse(m.Groups[1].Value), int.Parse(m.Groups[2].Value), int.Parse(m.Groups[3].Value)) :
            new System.Version(0, 0, 0);
    }

    private static string Update(string root, string stage, bool play, Action<string> status, string manifest)
    {
        string active = Path.Combine(root, "active.txt");
        string sourceDirectory = Path.GetDirectoryName(ThisExe);
        string localManifest = Path.Combine(sourceDirectory, "release.tsv");
        string localArchive = Path.Combine(sourceDirectory, Package);
        string testBase = UpdateBase();
        bool useLocal = !play && testBase == null && File.Exists(localManifest) && File.Exists(localArchive);
        // Starší balíček vedle instalátoru nesmí vrátit novější nainstalovanou hru.
        if (useLocal && File.Exists(active) && Number(File.ReadAllText(localManifest)) < Number(File.ReadAllText(active)))
            useLocal = false;
        if (manifest == null && useLocal) manifest = File.ReadAllText(localManifest);
        if (manifest == null)
        {
            status("Kontroluji aktualizace…");
            string path = Path.Combine(stage, "release.tsv");
            Download(testBase == null ? Manifest : testBase + "/release.tsv", path, true);
            manifest = File.ReadAllText(path);
        }
        string[] fields = Regex.Replace(manifest, @"\r?\n\z", "").Split('\t');
        if (fields.Length != 3 || !Version.IsMatch(fields[0]) || !Hash.IsMatch(fields[1]) || !Hash.IsMatch(fields[2]))
            throw new IOException("Neplatný seznam vydání.");
        string game = Path.Combine(root, fields[0]);
        if (File.Exists(Path.Combine(game, "CodeMage.exe")) &&
            File.Exists(active) && File.ReadAllText(active).Trim() == fields[0]) return game;
        if (!File.Exists(Path.Combine(game, "CodeMage.exe")))
        {
            status("Stahuji a ověřuji hru…");
            string url = (testBase ?? Release) + "/" + fields[0] + "/" + Package;
            Extract(url, fields[1], Path.Combine(stage, "game.zip"), stage, useLocal ? localArchive : null,
                percent => status(percent < 100 ? "Stahuji hru · " + percent + " %" : "Rozbaluji hru…"));
            string extracted = Path.Combine(stage, "CodeMage");
            foreach (string file in new[] { "CodeMage.exe", "CodeMage.pck", "libcpplite.windows.template_release.x86_64.dll" })
                if (!File.Exists(Path.Combine(extracted, file))) throw new IOException("V balíčku chybí " + file);
            Directory.Move(extracted, game);
        }
        string marker = Path.Combine(stage, "active.txt");
        File.WriteAllText(marker, fields[0]);
        if (File.Exists(active)) File.Replace(marker, active, null);
        else File.Move(marker, active);
        return game;
    }

    // Godot na Windows při přejmenování může nejprve odstranit cíl.
    // Pomocný režim přibalené kopie proto použije systémové ReplaceFile se zálohou.
    private static int ReplaceLauncher(string pid)
    {
        if (!Regex.IsMatch(pid, @"\A[0-9]+\z")) return 1;
        var folder = new FileInfo(ThisExe).Directory;
        if (folder.Name != "launcher" || !Version.IsMatch(folder.Parent.Name)) return 1;
        string root = folder.Parent.Parent.FullName;
        if (File.ReadAllText(Path.Combine(root, "active.txt")).Trim() != folder.Parent.Name) return 1;
        string launcher = Path.Combine(root, "CodeMage Launcher.exe");
        string temp = launcher + ".tmp-" + pid;
        string backup = launcher + ".bak";
        if (!File.Exists(launcher) || !File.Exists(temp)) return 1;
        using (var sha = SHA256.Create())
        using (var source = File.OpenRead(ThisExe))
        using (var copy = File.OpenRead(temp))
            if (BitConverter.ToString(sha.ComputeHash(source)) != BitConverter.ToString(sha.ComputeHash(copy)))
                return 1;
        try { File.Replace(temp, launcher, backup); }
        catch
        {
            if (!File.Exists(launcher) && File.Exists(backup)) File.Move(backup, launcher);
            throw;
        }
        File.Delete(backup);
        return 0;
    }

    private static string CopyLauncher(string root)
    {
        string launcher = Path.Combine(root, "CodeMage Launcher.exe");
        if (!String.Equals(ThisExe, launcher, StringComparison.OrdinalIgnoreCase))
        {
            string temp = launcher + "." + Guid.NewGuid().ToString("N");
            try
            {
                File.Copy(ThisExe, temp);
                if (File.Exists(launcher)) File.Replace(temp, launcher, null);
                else File.Move(temp, launcher);
            }
            finally { File.Delete(temp); }
        }
        return launcher;
    }

    private static void Shortcut(string folder, string launcher, string name = "CodeMage", string arguments = "--play")
    {
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        dynamic link = shell.CreateShortcut(Path.Combine(folder, name + ".lnk"));
        link.TargetPath = launcher;
        link.Arguments = arguments;
        link.WorkingDirectory = Path.GetDirectoryName(launcher);
        link.IconLocation = launcher + ",0";
        link.Save();
    }

    private sealed class SetupWindow : Form
    {
        private readonly TextBox destination = new TextBox();
        private readonly Button browse = new Button();
        private readonly Button install = new Button();
        private readonly CheckBox desktop = new CheckBox();
        private readonly ComboBox films = new ComboBox();
        private readonly Label status = new Label();
        private readonly ProgressBar progress = new ProgressBar();
        private readonly List<CheckBox> languages = new List<CheckBox>();
        private readonly List<Tool> tools = Tools();
        private readonly bool play;
        private bool busy;

        internal SetupWindow(bool play)
        {
            this.play = play;
            Text = play ? "CodeMage" : "Instalace CodeMage";
            FormBorderStyle = FormBorderStyle.FixedDialog;
            StartPosition = FormStartPosition.CenterScreen;
            MaximizeBox = false;
            Icon = Icon.ExtractAssociatedIcon(ThisExe);
            Controls.Add(new Label { Text = play ? "CodeMage" : "CodeMage · obě dějství", Left = 22, Top = 18, Width = 480,
                Font = new Font(Font.FontFamily, 18, FontStyle.Bold), Height = 40 });
            Controls.Add(new Label { Text = "Složka instalace", Left = 24, Top = 65, Width = 390 });
            destination.SetBounds(24, 89, 384, 25);
            // Spouštěč otevřený bez parametrů přidává jazyky ke hře, u které leží.
            string own = Path.GetDirectoryName(ThisExe);
            destination.Text = play || File.Exists(Path.Combine(own, "active.txt")) ? own :
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "CodeMage");
            Controls.Add(destination);
            browse.Text = "Procházet…";
            browse.SetBounds(415, 86, 100, 30);
            browse.Click += delegate {
                using (var dialog = new FolderBrowserDialog())
                    if (dialog.ShowDialog(this) == DialogResult.OK)
                        destination.Text = File.Exists(Path.Combine(dialog.SelectedPath, "active.txt")) ? dialog.SelectedPath :
                            Path.Combine(dialog.SelectedPath, "CodeMage");
            };
            Controls.Add(browse);
            int top = 123;
            if (!play)
            {
                Controls.Add(new Label { Text = "Které jazyky se chceš učit? Další přidáš, když instalátor spustíš znovu.",
                    Left = 24, Top = top, Width = 490 });
                top += 24;
                foreach (Tool tool in tools.Where(t => !t.Shared).OrderBy(t => t.Label))
                {
                    var box = new CheckBox { Tag = tool };
                    box.SetBounds(24 + languages.Count % 2 * 246, top + languages.Count / 2 * 25, 242, 24);
                    box.CheckedChanged += delegate { if (!busy) status.Text = Summary(); };
                    languages.Add(box);
                    Controls.Add(box);
                }
                top += (languages.Count + 1) / 2 * 25 + 8;
                Controls.Add(new Label { Text = "Filmy příběhu", Left = 24, Top = top + 4, Width = 90 });
                films.DropDownStyle = ComboBoxStyle.DropDownList;
                films.Items.AddRange(new object[] { "Plná kvalita · " + FilmSizes[0] + " GB",
                    "Úsporná, pro slabší počítače · " + FilmSizes[1] + " GB", "Teď ne, stáhnu je později ve hře" });
                films.SelectedIndex = 0;
                films.SetBounds(118, top, 396, 25);
                films.SelectedIndexChanged += delegate { if (!busy) status.Text = Summary(); };
                Controls.Add(films);
                top += 34;
                destination.TextChanged += delegate { ShowInstalled(); };
            }
            desktop.Text = "Vytvořit zástupce na ploše";
            desktop.SetBounds(24, top, 350, 25);
            Controls.Add(desktop);
            progress.SetBounds(24, top + 35, 490, 10);
            Controls.Add(progress);
            status.SetBounds(24, top + 59, 365, 46);
            Controls.Add(status);
            install.Text = "Nainstalovat";
            install.SetBounds(392, top + 62, 122, 34);
            install.Click += delegate { Begin(false); };
            Controls.Add(install);
            ClientSize = new Size(540, top + 117);
            if (!play) ShowInstalled();
            if (play) Shown += delegate { Begin(true); };
            FormClosing += delegate(object sender, FormClosingEventArgs e) { e.Cancel = busy; };
        }

        private bool HasGame()
        {
            try { return File.Exists(Path.Combine(destination.Text, "active.txt")); }
            catch (ArgumentException) { return false; }
        }

        // Nová instalace nabízí všechno. K hotové hře se nic nepřidá, dokud si to hráč nezaškrtne.
        private void ShowInstalled()
        {
            bool game = HasGame();
            foreach (CheckBox box in languages)
            {
                var tool = (Tool)box.Tag;
                bool ready = game && tool.Installed(destination.Text);
                box.Enabled = !ready;
                box.Checked = ready || !game;
                box.Text = tool.Label + (ready ? " · hotovo" : " · " + tool.Download + " MB");
            }
            films.Enabled = !game; // K hotové hře se filmy přidávají v jejím hlavním menu.
            install.Text = game ? "Přidat" : "Nainstalovat";
            status.Text = Summary();
        }

        private string FilmQuality()
        {
            return play || HasGame() || films.SelectedIndex > 1 ? null : films.SelectedIndex == 0 ? "full" : "small";
        }

        private IEnumerable<Tool> Chosen()
        {
            return languages.Where(box => box.Enabled && box.Checked).Select(box => (Tool)box.Tag);
        }

        private bool WithGit()
        {
            try { return NeedsGit(destination.Text); }
            catch (ArgumentException) { return false; }
        }

        private string Summary()
        {
            var chosen = Chosen().ToList();
            string later = FilmQuality() == null ? "" : " Filmy po úvodu dotáhne hra na pozadí.";
            if (chosen.Count == 0)
                return HasGame() ? "Zaškrtni jazyky, které chceš přidat. Filmy přidáš v menu hry." :
                    "Nástroje jazyka si hra dotáhne sama." + later;
            bool git = WithGit();
            if (git) chosen.Add(tools.First(t => t.Shared));
            return string.Format("Nástroje jazyků{0}: stáhne se {1} MB, na disku zaberou {2:0.0} GB.{3}", git ? " a Git" : "",
                chosen.Sum(t => t.Download), chosen.Sum(t => t.Disk) / 1024.0, later);
        }

        private void Enable(bool enabled)
        {
            busy = !enabled;
            install.Enabled = browse.Enabled = desktop.Enabled = destination.Enabled = enabled;
            foreach (CheckBox box in languages) box.Enabled = enabled;
            films.Enabled = enabled;
            progress.Style = enabled ? ProgressBarStyle.Blocks : ProgressBarStyle.Marquee;
        }

        private async void Begin(bool play)
        {
            bool adding = !this.play && HasGame();
            List<Tool> picked = Chosen().ToList();
            if (picked.Count > 0 && WithGit()) picked.Add(tools.First(t => t.Shared));
            string quality = FilmQuality();
            string[] chosen = picked.SelectMany(tool => tool.Languages).ToArray();
            Enable(false);
            string result = null;
            try
            {
                if (string.IsNullOrWhiteSpace(destination.Text)) throw new IOException("Vyber cílovou složku.");
                string root = Path.GetFullPath(destination.Text);
                if (picked.Any(tool => tool.TooLong(root))) throw new IOException(LongPath);
                Action<string> report = text => Invoke(new Action(() => status.Text = text));
                string game = await Task.Run(() => InstallOrPlay(root, play, report));
                if (!play)
                {
                    string launcher = CopyLauncher(root);
                    string programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
                    Shortcut(programs, launcher);
                    Shortcut(programs, launcher, "CodeMage - jazyky", "");
                    if (desktop.Checked) Shortcut(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), launcher);
                }
                if (chosen.Length > 0)
                {
                    try { await Task.Run(() => InstallTools(root, chosen, report)); }
                    catch (Exception ex)
                    {
                        if (adding) throw;
                        MessageBox.Show(this, ex.Message + "\n\nHra je nainstalovaná a po spuštění to zkusí znovu. Jazyky můžeš přidat i tak, " +
                            "že instalátor spustíš ještě jednou.", "CodeMage", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    }
                }
                if (quality != null)
                {
                    try { await Task.Run(() => InstallFilms(root, Path.Combine(game, "launcher"), quality, true, report)); }
                    catch (Exception ex)
                    {
                        MessageBox.Show(this, ex.Message + "\n\nHra je nainstalovaná. Filmy stáhneš v jejím hlavním menu pod Filmy.",
                            "CodeMage", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    }
                }
                if (adding) result = "Hotovo. Jestli hra běží, spusť ji znovu.";
                else
                {
                    Process.Start(GameProcess(root, game, ""));
                    busy = false;
                    Close();
                }
            }
            catch (Exception ex) { result = ex.Message; }
            finally
            {
                busy = false;
                if (!IsDisposed)
                {
                    Enable(true);
                    if (!this.play) ShowInstalled();
                    if (result != null) status.Text = result;
                }
            }
        }
    }

    private static string InstallOrPlay(string root, bool play, Action<string> status, string manifest = null)
    {
        try { return Install(root, play, status, manifest); }
        catch (Exception ex)
        {
            if (!play)
            {
                if (ex is WebException) throw new IOException("Stažení se nezdařilo. Zkontroluj připojení k internetu.", ex);
                throw;
            }
            status("Aktualizace se nezdařila. Spouštím nainstalovanou verzi…");
            string active = Path.Combine(root, "active.txt");
            if (!File.Exists(active)) throw;
            string old = File.ReadAllText(active).Trim();
            if (Version.IsMatch(old) && File.Exists(Path.Combine(root, old, "CodeMage.exe"))) return Path.Combine(root, old);
            throw;
        }
    }
}
