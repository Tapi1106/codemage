#!/usr/bin/env bash
set -euo pipefail

manifest_url=https://raw.githubusercontent.com/Tapi1106/codemage/main/tools/install/release.tsv
release_url=https://github.com/Tapi1106/codemage/releases/download
package=CodeMage-Linux-x86_64.tar.gz
source_script=$(readlink -f -- "$0")
play=false
gui=false
menu=true
test_install=false
target="${CODEMAGE_INSTALL_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/CodeMage}"
for argument in "$@"; do
    case "$argument" in
        --play) play=true; target=$(dirname -- "$source_script") ;;
        --cli) test_install=true ;;
        --no-menu) menu=false ;;
        *) printf 'Neznámý argument: %s\n' "$argument" >&2; exit 2 ;;
    esac
done

fail() { printf '%s\n' "$*" >&2; exit 1; }
[[ $(uname -m) == x86_64 ]] || fail 'CodeMage vyžaduje Linux x86-64.'

install_packages() {
    local elevated=()
    if (( EUID != 0 )); then
        command -v sudo >/dev/null || fail 'Instalace závislostí vyžaduje sudo.'
        elevated=(sudo)
    fi
    if command -v apt-get >/dev/null; then
        "${elevated[@]}" apt-get update
        "${elevated[@]}" apt-get install -y "$@"
    elif command -v dnf >/dev/null; then
        "${elevated[@]}" dnf install -y "$@"
    elif command -v pacman >/dev/null; then
        "${elevated[@]}" pacman -S --needed "$@"
    elif command -v zypper >/dev/null; then
        "${elevated[@]}" zypper install "$@"
    else
        fail 'Tento systém potřebuje funkční C++20 kompilátor a curl.'
    fi
}

if ! $test_install && [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]]; then
    if ! $play && ! command -v zenity >/dev/null; then
        printf 'Připravuji grafické okno instalátoru.\n'
        install_packages zenity
    fi
    if command -v zenity >/dev/null; then gui=true; fi
fi

if $gui && ! $play; then
    mkdir -p -- "$(dirname -- "$target")"
    selected=$(zenity --file-selection --directory --filename="$(dirname -- "$target")/" \
        --title='CodeMage · vyber nadřazenou složku pro instalaci') || exit 0
    target="${selected%/}/CodeMage"
    if ! zenity --question --title='CodeMage' --text='Přidat CodeMage do nabídky aplikací?'; then menu=false; fi
fi

mkdir -p -- "$target"
target=$(cd -- "$target" && pwd -P)
# Zbytky po pádu poznáme podle vlastní značky. Živý proces (i znovu
# přidělené PID) má přednost před úklidem. Bez /proc raději neuklízíme.
if [[ -d /proc/$$ ]]; then
    for old in "$target"/.setup-????????; do
        owner="$old/.codemage-setup.pid"
        [[ -d $old && -O $old && ! -L $old && -f $owner && ! -L $owner ]] || continue
        pid=$(<"$owner") || continue
        if [[ $pid =~ ^[1-9][0-9]*$ && ! -d /proc/$pid ]]; then rm -rf -- "$old" || :; fi
    done
fi
stage=$(mktemp -d -- "$target/.setup-XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
printf '%s\n' "$$" > "$stage/.codemage-setup.pid"

cat > "$stage/probe.cpp" <<'EOF'
#include <concepts>
static_assert(std::integral<int>);
int main() {}
EOF

probe_compiler() {
    local compiler
    for compiler in g++ clang++; do
        command -v "$compiler" >/dev/null &&
            "$compiler" -std=c++20 "$stage/probe.cpp" -o "$stage/probe" >/dev/null 2>&1 &&
            "$stage/probe" && return 0
    done
    return 1
}

source_directory=$(dirname -- "$source_script")
local_archive="$source_directory/$package"
use_local=false
curl_args=(-q --proto =https --proto-redir =https --tlsv1.2 --max-redirs 5 -fsSL)
if ! $play && [[ ! -v CODEMAGE_UPDATE_BASE && -f $source_directory/release.tsv && -f $local_archive ]]; then
    use_local=true
fi

if ! $play; then
    if ! $use_local && ! command -v curl >/dev/null; then
        install_packages curl ca-certificates
    fi
    if ! probe_compiler; then
        if $test_install && [[ -v CODEMAGE_UPDATE_BASE ]]; then fail 'Pro zkoušku chybí kompilátor C++20.'; fi
        printf 'Instaluji kompilátor C++20 pro druhé dějství…\n'
        if command -v pacman >/dev/null; then install_packages gcc
        elif command -v dnf >/dev/null || command -v zypper >/dev/null; then install_packages gcc-c++
        else install_packages g++; fi
        probe_compiler || fail 'Kompilátor C++20 neprošel zkouškou překladu.'
    fi
fi

active="$target/active.txt"
version_pattern='^v[0-9]+\.[0-9]+\.[0-9]+(-[[:alnum:]][[:alnum:].-]*)?$'
old_version=''
if [[ -f $active ]]; then old_version=$(<"$active"); fi
fetch_game() {
    local archive=$local_archive
    if ! $use_local; then
        archive="$stage/game.tar.gz"
        curl "${curl_args[@]}" --connect-timeout 10 --max-time 1800 --speed-limit 1 --speed-time 30 \
            "$release_url/$version/$package" -o "$archive" || return 1
    fi
    printf '%s  %s\n' "$linux_hash" "$archive" | sha256sum --check --status &&
    tar --force-local --extract --gzip --file "$archive" --directory "$stage" &&
    test -x "$stage/CodeMage/CodeMage.x86_64" &&
    test -s "$stage/CodeMage/CodeMage.pck" &&
    test -s "$stage/CodeMage/libcpplite.linux.template_release.x86_64.so" &&
    mv -T -- "$stage/CodeMage" "$target/$version"
}

update() {
    local base manifest file="$stage/release.tsv"
    if [[ -v CODEMAGE_UPDATE_BASE ]]; then
        base=$CODEMAGE_UPDATE_BASE
        if [[ ! $base =~ ^http://(127\.0\.0\.1|localhost):([1-9][0-9]{0,4})$ ]] || (( BASH_REMATCH[2] > 65535 )); then
            printf 'Neplatná místní adresa aktualizací.\n' >&2
            return 1
        fi
        manifest_url="$base/release.tsv"
        release_url=$base
        curl_args=(-q --proto =http --noproxy '*' -fsS)
    fi
    if [[ -n ${CODEMAGE_MANIFEST_FILE:-} && $test_install == true && ! -v CODEMAGE_UPDATE_BASE ]]; then
        file=$CODEMAGE_MANIFEST_FILE
    elif $use_local; then
        file="$source_directory/release.tsv"
    else
        curl "${curl_args[@]}" --connect-timeout 5 --max-time 10 --max-filesize 4096 \
            "$manifest_url" -o "$file" || return 1
    fi
    # read -d '' odmítne vložený NUL, regulární výraz vyžaduje právě dva tabulátory.
    local format=$'^([^\t]+)\t([a-f0-9]{64})\t([a-f0-9]{64})\r?\n?$'
    if IFS= read -r -d '' manifest < "$file" || [[ ! $manifest =~ $format ]]; then
        printf 'Seznam vydání je neplatný.\n' >&2
        return 1
    fi
    version=${BASH_REMATCH[1]}
    linux_hash=${BASH_REMATCH[3]}
    [[ $version =~ $version_pattern ]] || { printf 'Neplatná verze hry.\n' >&2; return 1; }
    if [[ ! -x "$target/$version/CodeMage.x86_64" ]]; then
        if $gui; then
            (printf '# Stahuji a ověřuji hru…\n'; fetch_game; result=$?; printf '100\n'; exit "$result") |
                zenity --progress --pulsate --auto-close --no-cancel --title='CodeMage' || return 1
        else
            fetch_game || return 1
        fi
    fi
    if [[ $old_version != "$version" ]]; then
        printf '%s\n' "$version" > "$stage/active.txt" && mv -fT -- "$stage/active.txt" "$active" || return 1
    fi
}

if ! update; then
    if $play && [[ $old_version =~ $version_pattern && -x "$target/$old_version/CodeMage.x86_64" ]]; then
        printf 'Aktualizace se nezdařila. Spouštím nainstalovanou verzi…\n' >&2
        version=$old_version
    else
        fail 'Hru se nepodařilo stáhnout nebo ověřit.'
    fi
fi

if ! $play; then
    if [[ "$source_script" != "$target/CodeMage.sh" ]]; then
        install -m 755 -- "$source_script" "$stage/CodeMage.sh"
        mv -fT -- "$stage/CodeMage.sh" "$target/CodeMage.sh"
    fi
    if $menu; then
        menu_dir="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
        mkdir -p -- "$menu_dir"
        launcher="${target//\\/\\\\}/CodeMage.sh"
        launcher="${launcher//\"/\\\"}"
        launcher="${launcher//%/%%}"
        cat > "$menu_dir/codemage.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=CodeMage
Exec="$launcher" --play
Icon=$target/CodeMage.png
Categories=Game;Education;
Terminal=false
EOF
    fi
    printf 'CodeMage je připravený. Spuštění: %s --play\n' "$target/CodeMage.sh"
    if $test_install; then exit 0; fi
fi

if [[ -f "$target/$version/CodeMage.png" ]]; then
    install -m 644 -- "$target/$version/CodeMage.png" "$target/CodeMage.png" || :
fi
rm -rf -- "$stage"
trap - EXIT
cd -- "$target/$version"
exec ./CodeMage.x86_64
