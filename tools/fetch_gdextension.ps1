# Stáhne zkompilované GDExtension (cpplite) z posledního úspěšného CI běhu na větvi main do game\bin\,
# takže hru jde na Windows spustit bez kompilace C++. Vyžaduje GitHub CLI (gh) přihlášené přes `gh auth login`.
#
#   powershell -ExecutionPolicy Bypass -File tools\fetch_gdextension.ps1            # Windows (výchozí)
#   powershell -ExecutionPolicy Bypass -File tools\fetch_gdextension.ps1 -Platform linux
param([ValidateSet("windows", "linux")][string]$Platform = "windows")
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$os = if ($Platform -eq "windows") { "windows-latest" } else { "ubuntu-latest" }
$repo = if ($env:CODEMAGE_REPO) { $env:CODEMAGE_REPO } else { "Tapi1106/codemage" }
# CODEMAGE_RUN_ID: konkrétní běh CI (kontrola v CI stahuje artefakty právě běžícího buildu)
$run = if ($env:CODEMAGE_RUN_ID) { $env:CODEMAGE_RUN_ID } else {
    gh run list -R $repo --workflow build --branch main --status success --limit 1 --json databaseId -q ".[0].databaseId"
}
if (-not $run) { throw "Žádný úspěšný CI běh na main." }
$sha = gh run view $run -R $repo --json headSha -q .headSha
Write-Host "CI běh $run (commit $($sha.Substring(0,7))), platforma $os"

foreach ($target in @("template_debug", "template_release")) {
    if (Test-Path .ci-artifacts) { Remove-Item -Recurse -Force .ci-artifacts }
    New-Item -ItemType Directory .ci-artifacts | Out-Null
    gh run download $run -R $repo -n "cpplite-$os-$target" -D .ci-artifacts
    if ($LASTEXITCODE -ne 0) { throw "Stažení artefaktu cpplite-$os-$target selhalo." }
    Get-ChildItem .ci-artifacts -Recurse -Include *.dll, *.so | Copy-Item -Destination game\bin -Force
}
Remove-Item -Recurse -Force .ci-artifacts
Get-ChildItem game\bin

$head = git rev-parse HEAD
if ($head -ne $sha) {
    git cat-file -e "$sha^{commit}" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Commit $($sha.Substring(0,7)) z CI není v lokální historii (git fetch) – nejde ověřit, jestli je knihovna aktuální."
    } else {
        git diff --quiet $sha HEAD -- cpplite gdextension
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "cpplite/gdextension se od commitu $($sha.Substring(0,7)) změnily – knihovna může být starší než kód. Počkej na CI nebo zkompiluj lokálně."
        }
    }
}
exit 0
