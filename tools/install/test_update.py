"""Místní zkouška instalace a aktualizací bez GitHubu, bez skutečné hry a zástupců."""

import hashlib
import io
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import uuid
import zipfile

from release_local import verify_packages

HERE = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
PACKAGE = "CodeMage-Windows-x86_64.zip" if WINDOWS else "CodeMage-Linux-x86_64.tar.gz"
LAUNCHER = "CodeMage Launcher.exe" if WINDOWS else "CodeMage.sh"
FIRST, NEXT, BROKEN = ("v0.0.%d-test" % i for i in range(1, 4))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        server = self.server
        server.requests.append(self.path)
        if self.path == "/release.tsv":
            data = server.manifest
        elif self.path == f"/{server.version}/{PACKAGE}":
            data = server.archive
        elif self.path in server.files:
            data = server.files[self.path]
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if server.cut and self.path != "/release.tsv":
            data = data[:len(data) // 2]
        time.sleep(server.pause)
        if self.path == server.slow:     # pomalé připojení: půlka souboru a dlouho nic
            self.wfile.write(data[:len(data) // 2])
            self.wfile.flush()
            time.sleep(20)
            return
        self.wfile.write(data)


FILMS = {"full-uvod-11111111.ogv": b"uvod" * 5000, "full-boss-22222222.ogv": b"boss" * 9000, "small-uvod-33333333.ogv": b"maly" * 100}


def film_list(wrong=None, size=None):
    """Seznam filmů, jak ho vyrábí build_films.py."""
    rows = []
    for name, data in FILMS.items():
        checksum = "0" * 64 if name == wrong else hashlib.sha256(data).hexdigest()
        rows.append("\t".join([name.split("-")[0], name.split("-")[1], name, str(size or len(data)), checksum, "films-1"]) + "\n")
    return "".join(rows)


def fixtures(work, source):
    """Na Windows přitom ověří oba skutečné postupy balení."""
    exports = work / "exports"
    linux = exports / "linux"
    linux.mkdir(parents=True)
    for name in ("CodeMage.png", "CodeMage.pck", "libcpplite.linux.template_release.x86_64.so"):
        (linux / name).write_bytes(b"test")
    game = linux / "CodeMage.x86_64"
    game.write_bytes(b'#!/bin/sh\nprintf "%s" "$PWD" > ../ran\n')
    game.chmod(0o755)
    if WINDOWS:
        windows = exports / "windows"
        windows.mkdir()
        for name in ("CodeMage.png", "CodeMage.pck", "libcpplite.windows.template_release.x86_64.dll"):
            (windows / name).write_bytes(b"test")
        stub = work / "Stub.cs"
        stub.write_text('using System.IO; class Stub { static void Main() {'
                        'File.WriteAllText("../ran", Directory.GetCurrentDirectory()); }}')
        csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        subprocess.run([csc, "/nologo", "/target:winexe", "/out:" + str(windows / "CodeMage.exe"), stub], check=True)
        listed = work / "films.tsv"
        listed.write_text(film_list(), encoding="ascii", newline="\n")
        subprocess.run([sys.executable, HERE / "build_release.py", FIRST, exports, source], check=True,
                       env=dict(os.environ, CODEMAGE_FILMS_LIST=str(listed)))
        verify_packages(source)
        print("OK  Obsah spouštěčů v obou archivech a práva 0755")
        return source / "CodeMage-Instalator-Windows.exe"
    source.mkdir()
    installer = source / "CodeMage-Instalator-Linux.sh"
    shutil.copyfile(HERE / "linux" / installer.name, installer)
    installer.chmod(0o755)
    with tarfile.open(source / PACKAGE, "w:gz") as archive:
        archive.add(linux, "CodeMage")
        archive.add(installer, "CodeMage/launcher/CodeMage.sh")
        listed = work / "films.tsv"
        listed.write_text(film_list(), encoding="ascii", newline="\n")
        archive.add(listed, "CodeMage/launcher/films.tsv")
    return installer


def check_replacement(root, env):
    """Skutečný pomocný režim Windows nesmí nahradit soubor poškozenou kopií."""
    helper = root / FIRST / "launcher" / LAUNCHER
    target = root / LAUNCHER
    temp = root / (LAUNCHER + ".tmp-123")
    old = b"old"
    target.write_bytes(old)

    def replace():
        return subprocess.run([helper, "--replace-launcher", "123"], cwd=root, env=env, timeout=10).returncode

    temp.write_bytes(b"damaged")
    assert replace() != 0 and target.read_bytes() == old
    shutil.copyfile(helper, temp)
    with target.open("rb"):
        assert replace() != 0 and target.read_bytes() == old
    assert replace() == 0 and target.read_bytes() == helper.read_bytes()
    assert not temp.exists() and not (root / (LAUNCHER + ".bak")).exists()
    print("OK  Odmítnutí poškozené kopie, zámek a následná výměna spouštěče")


def tool_archive(folder, program, works):
    """Archiv s programem, který na --version skončí kódem 0, nebo (works=False) chybou."""
    data = io.BytesIO()
    if WINDOWS:
        source = folder / "tool.cs"
        binary = folder / "tool.exe"
        source.write_text("class Tool { static int Main() { return %d; } }" % (0 if works else 1))
        csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        subprocess.run([csc, "/nologo", "/target:winexe", "/out:" + str(binary), source], check=True)
        with zipfile.ZipFile(data, "w") as archive:
            archive.write(binary, program)
    else:
        content = b"#!/bin/sh\nexit %d\n" % (0 if works else 1)
        with tarfile.open(fileobj=data, mode="w:gz") as archive:
            info = tarfile.TarInfo(program)
            info.size, info.mode = len(content), 0o755
            archive.addfile(info, io.BytesIO(content))
    return data.getvalue()


def check_tools(root, env, server, base):
    """Nástroje jazyků: stažení hrou, opakování, chyby a dva procesy najednou."""
    helper = root / FIRST / "launcher" / LAUNCHER
    suffix = ".exe" if WINDOWS else ""
    git = root / "git-1" / ("git" + suffix)
    java = root / "java-1/jdk/bin" / ("javac" + suffix)
    node = root / "node-1" / ("node" + suffix)

    def table(**wrong):
        rows = [("java", "Java", java), ("javascript", "Node", node)]
        if WINDOWS:   # v Linuxu dodává Git správce balíčků
            rows.insert(0, ("git", "Git", git))
        lines = []
        for language, label, program in rows:
            folder = program.relative_to(root).parts[0]
            inside = program.relative_to(root / folder).as_posix()
            data = tool_archive(root.parent, inside, wrong.get("probe") != label)
            checksum = "0" * 64 if wrong.get("sum") == label else hashlib.sha256(data).hexdigest()
            sizes = ["1", "1", "999" if wrong.get("long") == label else "20"] if WINDOWS else []
            address = wrong.get("base", base) + f"/tool-{label}"
            lines.append("\t".join([language, label, folder, *sizes, address, checksum, inside]))
            server.files[f"/tool-{label}"] = data
        server.files["/tools.tsv"] = ("\n".join(lines) + "\n").encode()

    def run(languages):
        server.requests.clear()
        command = [helper] if WINDOWS else ["bash", helper]
        code = subprocess.run([*command, "--tools", languages], cwd=root, env=env, timeout=60).returncode
        assert not list(root.glob(".setup-*")), list(root.iterdir())
        return code

    table(sum="Java")
    assert run("java") == 1 and not java.exists() and not git.exists()
    print("OK  Git se bez požádání nestahuje")
    assert run("java,git") == 1 and not java.exists() and git.exists() == WINDOWS
    print("OK  Chybný součet jednoho nástroje nezastaví ostatní")
    table(probe="Java")
    assert run("java") == 1 and not java.exists()
    print("OK  Nástroj, který nejde spustit, se nepřidá")
    if WINDOWS:
        table(base="http://127.0.0.1:1")
        assert run("java") == 1 and server.requests == ["/tools.tsv"]
        print("OK  Odmítnutí cizí adresy nástroje")
        table(long="Java")
        assert run("java") == 4 and server.requests == ["/tools.tsv"]
        print("OK  Moc dlouhá cesta se pozná před stahováním")
        table(probe="Java")
        left = root / (".setup-" + uuid.uuid4().hex)
        (left / "t").mkdir(parents=True)
        (left / ".codemage-setup.lock").touch()
        with (left / "t" / "held").open("wb"):       # antivirus drží soubor
            subprocess.run([helper, "--tools", "java"], cwd=root, env=env, timeout=60)
            assert (left / ".codemage-setup.lock").exists()
        assert run("java") == 1
        print("OK  Přerušený úklid dokončí příští běh")
    table()
    java.parent.mkdir(parents=True)          # zbytek po ručním mazání
    assert run("java") == 0 and java.exists() and not node.exists()
    assert server.requests == ["/tools.tsv", "/tool-Java"], server.requests
    print("OK  Hra si stáhne chybějící jazyk")
    assert run("java") == 0 and server.requests == ["/tools.tsv"]
    print("OK  Hotový nástroj se nestahuje znovu")
    if not WINDOWS:
        assert run("java,git") == (0 if shutil.which("git") else 3)
        print("OK  Chybějící Git hlásí kód pro správce balíčků")
    server.requests.clear()
    command = [helper] if WINDOWS else ["bash", helper]
    both = [subprocess.Popen([*command, "--tools", "java,javascript"], cwd=root, env=env) for _ in range(2)]
    assert all(process.wait(60) == 0 for process in both) and node.exists()
    assert server.requests.count("/tool-Node") == 1, server.requests
    print("OK  Dva procesy najednou stáhnou jazyk jen jednou")
    server.files.clear()


def check_films(root, env, server):
    """Filmy: navázání po chybě, chybný součet, plný disk, poškozený seznam a dva procesy najednou."""
    helper = root / FIRST / "launcher" / LAUNCHER
    listed = helper.with_name("films.tsv")
    folder = root / "films"
    intro, boss, small = (folder / name for name in FILMS)

    def start(quality):
        return subprocess.Popen([*([] if WINDOWS else ["bash"]), helper, "--get-films", quality], cwd=root, env=env)

    def run(quality="full"):
        server.requests.clear()
        code = start(quality).wait(90)
        assert not list(root.glob(".setup-*")), list(root.iterdir())
        return code

    server.files = {f"/films-1/{name}": data for name, data in FILMS.items()}
    good = server.files.pop("/films-1/" + boss.name)
    assert run() == 1 and intro.read_bytes() == FILMS[intro.name] and not boss.exists()
    print("OK  Chybějící film nezastaví ostatní")
    server.files["/films-1/" + boss.name] = good
    assert run() == 0 and server.requests == ["/films-1/" + boss.name], server.requests
    assert boss.read_bytes() == good and not small.exists()
    print("OK  Další běh stáhne jen to, co chybí")
    assert run() == 0 and server.requests == []
    boss.write_bytes(b"kus")
    assert run() == 0 and boss.read_bytes() == good
    print("OK  Neúplný soubor se stáhne znovu")
    boss.unlink()
    listed.write_text(film_list(wrong=boss.name), encoding="ascii", newline="\n")
    assert run() == 1 and not boss.exists()
    print("OK  Chybný součet filmu")
    listed.write_text(film_list(size=10 ** 11 * 9), encoding="ascii", newline="\n")
    assert run() == 5 and server.requests == []
    print("OK  Plný disk se pozná před stahováním")
    listed.write_text(film_list().replace(boss.name, "../boss.ogv"), encoding="ascii", newline="\n")
    assert run() == 1 and server.requests == [] and not (root / "boss.ogv").exists()
    print("OK  Cesta mimo složku filmů se odmítne")
    listed.write_text(film_list(), encoding="ascii", newline="\n")
    assert run("nesmysl") != 0 and server.requests == []
    both = [start("small"), start("small")]
    assert all(process.wait(60) == 0 for process in both) and small.exists()
    assert server.requests.count("/films-1/" + small.name) == 1, server.requests
    print("OK  Dva procesy najednou stáhnou film jen jednou")
    for path in (intro, small):
        path.unlink()
    server.slow = "/films-1/" + intro.name
    server.requests.clear()
    first = start("full")
    while server.slow not in server.requests:
        time.sleep(0.1)
    time.sleep(0.5)
    first.kill()                         # tak hra zastaví stahování, když hráč zvolí druhou kvalitu
    begun = time.monotonic()
    assert start("small").wait(60) == 0 and small.exists() and not intro.exists()
    assert time.monotonic() - begun < 10, "druhá kvalita čekala na zastavené stahování"
    print("OK  Přepnutí kvality během stahování nečeká")
    server.slow = None
    # Hra mezitím skončila a stahování běží dál: nová volba ho zastaví po rozdělaném filmu.
    intro.unlink(missing_ok=True)
    boss.unlink(missing_ok=True)
    small.unlink()
    server.pause = 3
    server.requests.clear()
    first = start("full")
    while not server.requests:
        time.sleep(0.1)
    assert start("small").wait(60) == 0 and small.exists()
    assert first.wait(60) == 0 and intro.exists() and not boss.exists()
    print("OK  Nová volba kvality zastaví i stahování z minulého spuštění")
    server.pause = 0
    assert run() == 0 and boss.exists()
    server.files.clear()


def exercise(work, server):
    source = work / "source"
    installer = fixtures(work, source)
    root = work / "instalace s mezerami"
    profile = work / "profile"
    profile.mkdir()
    env = dict(os.environ, APPDATA=str(profile), LOCALAPPDATA=str(profile), XDG_DATA_HOME=str(profile),
               HOME=str(profile), CODEMAGE_INSTALL_ROOT=str(root))
    env.pop("CODEMAGE_MANIFEST_FILE", None)
    if WINDOWS:
        compiler = root / "gcc-16.2.0/mingw64/bin/g++.exe"
        compiler.parent.mkdir(parents=True)
        compiler.touch()
        env["PATH"] = str(Path(env["WINDIR"]) / "System32")
        assert not shutil.which("gh", path=env["PATH"])
        install = [installer, "--test", root]
        play = [root / LAUNCHER, "--play", "--test"]
    else:
        install = ["bash", installer, "--cli", "--no-menu"]
        play = ["bash", root / LAUNCHER, "--play", "--cli"]
        for command in ("curl", "g++", "bash"):
            if not shutil.which(command):
                raise RuntimeError(f"Pro místní zkoušku chybí {command}.")
    base = f"http://127.0.0.1:{server.server_port}"
    env["CODEMAGE_UPDATE_BASE"] = base
    server.archive = (source / PACKAGE).read_bytes()
    server.cut = False
    server.slow = None
    server.pause = 0
    server.requests = []
    server.files = {}

    def publish(version, checksum=None):
        server.version = version
        checksum = checksum or hashlib.sha256(server.archive).hexdigest()
        windows, linux = (checksum, "f" * 64) if WINDOWS else ("f" * 64, checksum)
        server.manifest = f"{version}\t{windows}\t{linux}\n".encode()

    def check(title, version, command=play, requests=("/release.tsv",)):
        marker = root / "ran"
        marker.unlink(missing_ok=True)
        server.requests.clear()
        subprocess.run(command, cwd=work, env=env, check=True, timeout=40)
        assert server.requests == list(requests), (title, server.requests)
        assert (root / "active.txt").read_text().strip() == version
        if WINDOWS or command == play:
            assert Path(marker.read_text(encoding="utf-8")).name == version
        assert not (root / BROKEN).exists()
        assert not [p for p in root.glob(".setup-*") if p not in kept]
        assert all(p.exists() for p in kept)
        print("OK ", title)

    kept = set()
    publish(FIRST)
    check("Čistá instalace", FIRST, install, ["/release.tsv", f"/{FIRST}/{PACKAGE}"])
    if WINDOWS:
        check_replacement(root, env)
    check_tools(root, env, server, base)
    check_films(root, env, server)
    publish(NEXT)
    env["CODEMAGE_UPDATE_BASE"] = base.replace("127.0.0.1", "localhost")
    check("Aktualizace přes localhost", NEXT, play, ["/release.tsv", f"/{NEXT}/{PACKAGE}"])
    env["CODEMAGE_UPDATE_BASE"] = base
    check("Opakované spuštění bez stahování balíčku", NEXT)
    publish(BROKEN)
    server.cut = True
    failed = ["/release.tsv", f"/{BROKEN}/{PACKAGE}"]
    check("Přerušené stahování", NEXT, play, failed)
    server.cut = False
    publish(BROKEN, "0" * 64)
    check("Chybný SHA-256", NEXT, play, failed)
    publish(BROKEN)
    server.manifest = server.manifest.replace(b"f" * 64, b"x" * 64)
    check("Neplatný součet druhé platformy", NEXT)
    publish(BROKEN)
    server.manifest = server.manifest.rstrip() + b"\textra\n"
    check("Čtvrté pole v manifestu", NEXT)
    server.manifest = b""
    check("Prázdný manifest", NEXT)
    server.manifest = b"../cizi\t" + b"0" * 64 + b"\t" + b"0" * 64
    check("Neplatná verze", NEXT)
    publish(BROKEN)
    env["CODEMAGE_UPDATE_BASE"] = base + "/cizi"
    check("Odmítnutí nepovolené adresy", NEXT, play, [])
    env["CODEMAGE_UPDATE_BASE"] = base
    publish(NEXT)

    def stage():
        folder = root / (".setup-" + uuid.uuid4().hex[:32 if WINDOWS else 8])
        folder.mkdir()
        return folder

    stale, live, foreign = stage(), stage(), stage()
    kept = {live, foreign}
    if WINDOWS:
        lock = ".codemage-setup.lock"
        (stale / lock).touch()
        with (live / lock).open("wb"):
            check("Úklid po pádu, zachování cizí a používané složky", NEXT)
        kept.remove(live)
    else:
        lock = ".codemage-setup.pid"
        (stale / lock).write_text("99999999")
        (live / lock).write_text(str(os.getpid()))
        check("Úklid po pádu, zachování cizí a používané složky", NEXT)
    assert not stale.exists()
    server.shutdown()
    server.server_close()
    check("Nedostupný server", NEXT, play, [])
    env.pop("CODEMAGE_UPDATE_BASE")
    publish("v0.0.4-test")
    (source / "release.tsv").write_bytes(server.manifest)
    check("Místní instalace vedle archivu bez sítě", server.version, install, [])


def main():
    with tempfile.TemporaryDirectory(prefix="codemage-test-") as work:
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                exercise(Path(work), server)
            finally:
                server.shutdown()


if __name__ == "__main__":
    main()
