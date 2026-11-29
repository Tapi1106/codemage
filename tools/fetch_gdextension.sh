#!/usr/bin/env bash
# Stáhne zkompilované GDExtension (cpplite) z posledního úspěšného CI běhu na větvi main do game/bin/,
# takže hru jde spustit bez kompilace C++. Vyžaduje GitHub CLI (gh) přihlášené přes `gh auth login`.
#
#   tools/fetch_gdextension.sh            # podle tohoto OS (linux / windows), debug i release
#   tools/fetch_gdextension.sh windows    # vynutit platformu
set -euo pipefail
cd "$(dirname "$0")/.."

case "${1:-}" in
  linux) os=ubuntu-latest ;;
  windows) os=windows-latest ;;
  "") case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) os=windows-latest ;; *) os=ubuntu-latest ;; esac ;;
  *) echo "Použití: $0 [linux|windows]" >&2; exit 2 ;;
esac

repo="${CODEMAGE_REPO:-Tapi1106/codemage}"
# CODEMAGE_RUN_ID: konkrétní běh CI (kontrola v CI stahuje artefakty právě běžícího buildu)
run="${CODEMAGE_RUN_ID:-$(gh run list -R "$repo" --workflow build --branch main --status success --limit 1 --json databaseId \
      -q '.[0].databaseId')}"
[ -n "$run" ] || { echo "Žádný úspěšný CI běh na main." >&2; exit 1; }
sha=$(gh run view "$run" -R "$repo" --json headSha -q .headSha)
echo "CI běh $run (commit ${sha:0:7}), platforma $os"

for target in template_debug template_release; do
  rm -rf .ci-artifacts && mkdir -p .ci-artifacts
  gh run download "$run" -R "$repo" -n "cpplite-$os-$target" -D .ci-artifacts
  find .ci-artifacts -type f \( -name '*.so' -o -name '*.dll' \) -exec cp -f {} game/bin/ \;
done
rm -rf .ci-artifacts
ls -l game/bin/
if [ "$(git rev-parse HEAD 2>/dev/null)" != "$sha" ]; then
  if ! git cat-file -e "$sha^{commit}" 2>/dev/null; then
    echo "POZOR: commit ${sha:0:7} z CI není v lokální historii (git fetch) – nejde ověřit, jestli je knihovna aktuální." >&2
  elif ! git diff --quiet "$sha" HEAD -- cpplite gdextension; then
    echo "POZOR: cpplite/gdextension se od commitu ${sha:0:7} změnily – knihovna může být starší než kód. Počkej na CI nebo zkompiluj lokálně." >&2
  fi
fi
