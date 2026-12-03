using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using System.Windows.Forms;

internal static class Installer
{
    private const string Repository = "Tapi1106/codemage";
    private const string CompilerUrl = "https://github.com/brechtsanders/winlibs_mingw/releases/download/16.2.0posix-23.1.3-14.0.0-ucrt-r3/winlibs-x86_64-posix-seh-gcc-16.2.0-mingw-w64ucrt-14.0.0-r3.zip";
    private const string CompilerHash = "3c69305081e4a647144339a936244fcf7d3d9e558319e1ad7be2cd2886d4b6a1";
    private const string CompilerDirectory = "gcc-16.2.0";
    private static readonly string ThisExe = Assembly.GetExecutingAssembly().Location;
    private static readonly Regex Version = new Regex(@"\Av[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9][a-zA-Z0-9.-]*)?\z");
    private static readonly Regex Hash = new Regex(@"\A[a-f0-9]{64}\z");

    [STAThread]
    private static int Main(string[] args)
    {
        ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
        if ((args.Length == 2 || args.Length == 3) && args[0] == "--test")
        {
            try
            {
                string manifest = args.Length == 3 ? File.ReadAllText(args[2]) : null;
                var game = Install(args[1], Console.WriteLine, manifest);
                using (var process = Process.Start(GameProcess(args[1], game, "--headless --quit-after 8")))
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

    private sealed class DownloadClient : WebClient
    {
        protected override WebRequest GetWebRequest(Uri address)
        {
            WebRequest request = base.GetWebRequest(address);
            request.Timeout = 10000;
            return request;
        }
    }

    private static void Extract(string url, string hash, string archive, string destination, string local = null)
    {
        if (local == null)
            using (var client = new DownloadClient()) client.DownloadFile(url, archive);
        else
            archive = local;
        string actual;
        using (var reader = File.OpenRead(archive))
        using (var sha = SHA256.Create())
            actual = BitConverter.ToString(sha.ComputeHash(reader)).Replace("-", "").ToLowerInvariant();
        if (actual != hash) throw new IOException("Kontrolní součet nesouhlasí: " + url);
        ZipFile.ExtractToDirectory(archive, destination);
    }

    private static string GitHub(string arguments)
    {
        var start = new ProcessStartInfo("gh.exe", arguments) {
            UseShellExecute = false, CreateNoWindow = true,
            RedirectStandardOutput = true, RedirectStandardError = true
        };
        start.EnvironmentVariables["GH_PROMPT_DISABLED"] = "1";
        const string access = "Aktualizace vyžaduje přístup k CodeMage a přihlášení přes gh auth login.";
        try
        {
            using (var process = Process.Start(start))
            {
                var output = process.StandardOutput.ReadToEndAsync();
                process.ErrorDataReceived += delegate { };
                process.BeginErrorReadLine();
                if (!process.WaitForExit(300000))
                {
                    process.Kill();
                    throw new IOException("Stažení aktualizace z GitHubu vypršelo.");
                }
                if (process.ExitCode != 0) throw new IOException(access);
                return output.GetAwaiter().GetResult();
            }
        }
        catch (System.ComponentModel.Win32Exception error) { throw new IOException(access, error); }
    }

    private static string CompilerBin(string root)
    {
        return Path.Combine(root, CompilerDirectory, "mingw64", "bin");
    }

    private static ProcessStartInfo GameProcess(string root, string game, string arguments)
    {
        var start = new ProcessStartInfo(Path.Combine(game, "CodeMage.exe"), arguments) {
            WorkingDirectory = game, UseShellExecute = false
        };
        start.EnvironmentVariables["PATH"] = CompilerBin(root) + ";" + Environment.GetEnvironmentVariable("PATH");
        return start;
    }

    private static void RunProbe(string path, string arguments, string bin)
    {
        var start = new ProcessStartInfo(path, arguments) { UseShellExecute = false, CreateNoWindow = true };
        start.EnvironmentVariables["PATH"] = bin + ";" + Environment.GetEnvironmentVariable("PATH");
        using (var process = Process.Start(start))
        {
            if (!process.WaitForExit(60000)) { process.Kill(); throw new IOException("Ověření C++20 vypršelo."); }
            if (process.ExitCode != 0) throw new IOException("Ověření C++20 se nezdařilo.");
        }
    }

    private static string Install(string root, Action<string> status, string manifest = null)
    {
        if (!Environment.Is64BitOperatingSystem)
            throw new InvalidOperationException("CodeMage vyžaduje 64bitový systém Windows.");
        root = Path.GetFullPath(root);
        Directory.CreateDirectory(root);
        string active = Path.Combine(root, "active.txt");
        string sourceDirectory = Path.GetDirectoryName(ThisExe);
        string localManifest = Path.Combine(sourceDirectory, "release.tsv");
        string localArchive = Path.Combine(sourceDirectory, "CodeMage-Windows-x86_64.zip");
        bool useLocal = File.Exists(localManifest) && File.Exists(localArchive);
        if (manifest == null && useLocal) manifest = File.ReadAllText(localManifest);
        if (manifest == null)
        {
            status("Kontroluji aktualizace…");
            try { manifest = GitHub("api repos/" + Repository + "/contents/tools/install/release.tsv -H Accept:application/vnd.github.raw+json"); }
            catch (IOException)
            {
                if (!File.Exists(active)) throw;
                string old = File.ReadAllText(active).Trim();
                if (Version.IsMatch(old) && File.Exists(Path.Combine(root, old, "CodeMage.exe")) &&
                    File.Exists(Path.Combine(CompilerBin(root), "g++.exe"))) return Path.Combine(root, old);
                throw;
            }
        }
        string[] fields = manifest.Trim().Split('\t');
        if (fields.Length != 3 || !Version.IsMatch(fields[0]) || !Hash.IsMatch(fields[1]))
            throw new IOException("Neplatný seznam vydání.");
        string game = Path.Combine(root, fields[0]);
        string compiler = Path.Combine(CompilerBin(root), "g++.exe");
        if (File.Exists(Path.Combine(game, "CodeMage.exe")) && File.Exists(compiler) &&
            File.Exists(active) && File.ReadAllText(active).Trim() == fields[0]) return game;
        string stage = Path.Combine(root, ".setup-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(stage);
        try
        {
            if (!File.Exists(compiler))
            {
                status("Stahuji a ověřuji kompilátor C++20…");
                string compilerStage = Path.Combine(stage, "toolchain");
                Extract(CompilerUrl, CompilerHash, Path.Combine(stage, "compiler.zip"), compilerStage);
                string bin = Path.Combine(compilerStage, "mingw64", "bin");
                string source = Path.Combine(stage, "probe.cpp");
                string program = Path.Combine(stage, "probe.exe");
                File.WriteAllText(source, "#include <concepts>\nstatic_assert(std::integral<int>);\nint main() {}\n");
                RunProbe(Path.Combine(bin, "g++.exe"), "-std=c++20 \"" + source + "\" -o \"" + program + "\"", bin);
                RunProbe(program, "", bin);
                Directory.Move(compilerStage, Path.Combine(root, CompilerDirectory));
            }
            if (!File.Exists(Path.Combine(game, "CodeMage.exe")))
            {
                status("Stahuji a ověřuji hru…");
                string archive = useLocal ? localArchive : Path.Combine(stage, "game.zip");
                if (!useLocal)
                    GitHub("release download " + fields[0] + " --repo " + Repository +
                        " --pattern CodeMage-Windows-x86_64.zip --output \"" + archive + "\"");
                Extract(null, fields[1], archive, stage, archive);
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
        finally
        {
            string resolved = Path.GetFullPath(stage);
            if (Path.GetDirectoryName(resolved) == root &&
                Directory.Exists(resolved) && (File.GetAttributes(resolved) & FileAttributes.ReparsePoint) == 0)
                Directory.Delete(resolved, true);
        }
    }

    private static void Shortcut(string folder, string launcher)
    {
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        dynamic link = shell.CreateShortcut(Path.Combine(folder, "CodeMage.lnk"));
        link.TargetPath = launcher;
        link.Arguments = "--play";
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
        private readonly Label status = new Label();
        private readonly ProgressBar progress = new ProgressBar();
        private bool busy;

        internal SetupWindow(bool play)
        {
            Text = play ? "CodeMage" : "Instalace CodeMage";
            ClientSize = new Size(540, 240);
            FormBorderStyle = FormBorderStyle.FixedDialog;
            StartPosition = FormStartPosition.CenterScreen;
            MaximizeBox = false;
            Icon = Icon.ExtractAssociatedIcon(ThisExe);
            Controls.Add(new Label { Text = play ? "CodeMage" : "CodeMage · obě dějství", Left = 22, Top = 18, Width = 480,
                Font = new Font(Font.FontFamily, 18, FontStyle.Bold), Height = 40 });
            Controls.Add(new Label { Text = "Složka instalace", Left = 24, Top = 65, Width = 390 });
            destination.SetBounds(24, 89, 384, 25);
            destination.Text = play ? Path.GetDirectoryName(ThisExe) :
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "CodeMage");
            Controls.Add(destination);
            browse.Text = "Procházet…";
            browse.SetBounds(415, 86, 100, 30);
            browse.Click += delegate {
                using (var dialog = new FolderBrowserDialog())
                    if (dialog.ShowDialog(this) == DialogResult.OK)
                        destination.Text = Path.Combine(dialog.SelectedPath, "CodeMage");
            };
            Controls.Add(browse);
            desktop.Text = "Vytvořit zástupce na ploše";
            desktop.SetBounds(24, 123, 350, 25);
            Controls.Add(desktop);
            progress.SetBounds(24, 158, 490, 10);
            Controls.Add(progress);
            status.SetBounds(24, 182, 365, 46);
            status.Text = "Instalace stáhne hru a kompilátor C++20.";
            Controls.Add(status);
            install.Text = "Nainstalovat";
            install.SetBounds(392, 185, 122, 34);
            install.Click += delegate { Begin(false); };
            Controls.Add(install);
            if (play) Shown += delegate { Begin(true); };
            FormClosing += delegate(object sender, FormClosingEventArgs e) { e.Cancel = busy; };
        }

        private async void Begin(bool play)
        {
            busy = true;
            install.Enabled = browse.Enabled = desktop.Enabled = destination.Enabled = false;
            progress.Style = ProgressBarStyle.Marquee;
            try
            {
                if (string.IsNullOrWhiteSpace(destination.Text)) throw new IOException("Vyber cílovou složku.");
                string root = Path.GetFullPath(destination.Text);
                string game = await Task.Run(() => InstallOrPlay(root, play, text => Invoke(new Action(() => status.Text = text))));
                if (!play)
                {
                    string launcher = Path.Combine(root, "CodeMage Launcher.exe");
                    if (!String.Equals(ThisExe, launcher, StringComparison.OrdinalIgnoreCase)) File.Copy(ThisExe, launcher, true);
                    Shortcut(Environment.GetFolderPath(Environment.SpecialFolder.Programs), launcher);
                    if (desktop.Checked) Shortcut(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), launcher);
                }
                Process.Start(GameProcess(root, game, ""));
                busy = false;
                Close();
            }
            catch (Exception ex) { status.Text = ex.Message; }
            finally
            {
                busy = false;
                if (!IsDisposed)
                {
                    progress.Style = ProgressBarStyle.Blocks;
                    install.Enabled = browse.Enabled = desktop.Enabled = destination.Enabled = true;
                }
            }
        }
    }

    private static string InstallOrPlay(string root, bool play, Action<string> status)
    {
        try { return Install(root, status); }
        catch (Exception ex)
        {
            if (!play || !(ex is IOException || ex is WebException)) throw;
            string active = Path.Combine(root, "active.txt");
            if (!File.Exists(active)) throw;
            string old = File.ReadAllText(active).Trim();
            if (Version.IsMatch(old) && File.Exists(Path.Combine(root, old, "CodeMage.exe")) &&
                File.Exists(Path.Combine(CompilerBin(root), "g++.exe"))) return Path.Combine(root, old);
            throw;
        }
    }
}
