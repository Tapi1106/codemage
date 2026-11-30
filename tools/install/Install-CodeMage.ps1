param(
    [string]$InstallRoot = (Join-Path $env:LOCALAPPDATA 'CodeMage'),
    [switch]$NoShortcut
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$version = 'v0.1.0-playtest'
$gameUrl = "https://github.com/Tapi1106/codemage/releases/download/$version/CodeMage-Windows-x86_64.zip"
$compilerUrl = 'https://github.com/brechtsanders/winlibs_mingw/releases/download/16.2.0posix-23.1.3-14.0.0-ucrt-r3/winlibs-x86_64-posix-seh-gcc-16.2.0-mingw-w64ucrt-14.0.0-r3.zip'

function Expand-VerifiedZip($url, $hash, $archive, $destination) {
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $archive
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $hash) {
        throw "Kontrolni soucet nesouhlasi: $url"
    }
    & tar.exe -xf $archive -C $destination
    if ($LASTEXITCODE -ne 0) { throw "Archiv se nepodarilo rozbalit: $url" }
}

function Confirm-Installation($directory, $testDirectory) {
    $game = Join-Path $directory 'CodeMage.exe'
    $data = Join-Path $directory 'CodeMage.pck'
    $compiler = Join-Path $directory 'mingw64/bin/g++.exe'
    foreach ($file in @($game, $data, $compiler, (Join-Path $directory 'libcpplite.windows.template_release.x86_64.dll'))) {
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Chybi soubor: $file" }
    }
    $source = Join-Path $testDirectory 'probe.cpp'
    $program = Join-Path $testDirectory 'probe.exe'
    Set-Content -LiteralPath $source -Encoding ascii -Value '#include <concepts>', '#include <iostream>', 'static_assert(std::integral<int>);', 'int main() { std::cout << 42; }'
    $previousPath = $env:PATH
    try {
        $env:PATH = "$(Split-Path -Parent $compiler);$previousPath"
        & $compiler '-std=c++20' $source '-o' $program
        if ($LASTEXITCODE -ne 0) { throw 'Overeni prekladu C++20 selhalo.' }
        $result = & $program
        if ($LASTEXITCODE -ne 0 -or $result -ne '42') { throw 'Prelozeny program se nepodarilo spustit.' }
    } finally {
        $env:PATH = $previousPath
    }
}

if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'Tento instalator vyzaduje 64bitovy Windows pro Intel nebo AMD.' }
New-Item -ItemType Directory -Force -Path $InstallRoot | Out-Null
$root = (Resolve-Path -LiteralPath $InstallRoot).Path
$destination = Join-Path $root $version
$scratch = Join-Path $root ('.setup-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $scratch | Out-Null
try {
    if (-not (Test-Path -LiteralPath $destination)) {
        Write-Host 'Stahuji CodeMage...'
        Expand-VerifiedZip $gameUrl '57ed1527d44f8578898873eb7a9ff9c095895cbf9b87b2829a858eb866737470' (Join-Path $scratch 'game.zip') $scratch
        $gameFolder = Join-Path $scratch 'CodeMage'
        Write-Host 'Stahuji kompilator C++20 pro druhe dejstvi...'
        Expand-VerifiedZip $compilerUrl '3c69305081e4a647144339a936244fcf7d3d9e558319e1ad7be2cd2886d4b6a1' (Join-Path $scratch 'compiler.zip') $gameFolder
        Confirm-Installation $gameFolder $scratch
        Move-Item -LiteralPath $gameFolder -Destination $destination
    } else {
        Confirm-Installation $destination $scratch
    }
    $launcher = Join-Path $destination 'Hrat-CodeMage.cmd'
    @'
@echo off
setlocal
set "PATH=%~dp0mingw64\bin;%PATH%"
start "" /D "%~dp0" "%~dp0CodeMage.exe"
'@ | Set-Content -LiteralPath $launcher -Encoding ascii
    if (-not $NoShortcut) {
        $programs = [Environment]::GetFolderPath('Programs')
        $shell = New-Object -ComObject WScript.Shell
        $shortcut = $shell.CreateShortcut((Join-Path $programs 'CodeMage.lnk'))
        $shortcut.TargetPath = $launcher
        $shortcut.WorkingDirectory = $destination
        $shortcut.IconLocation = (Join-Path $destination 'CodeMage.exe')
        $shortcut.WindowStyle = 7
        $shortcut.Save()
    }
    Write-Host "Hotovo. Hru spustis pres $launcher"
} finally {
    $resolvedScratch = (Resolve-Path -LiteralPath $scratch).Path
    if ((Split-Path -Parent $resolvedScratch) -eq $root -and (Split-Path -Leaf $resolvedScratch) -like '.setup-*') {
        Remove-Item -LiteralPath $resolvedScratch -Recurse -Force
    }
}
