#!/usr/bin/env bash
set -euo pipefail

repository=Tapi1106/codemage
export GH_PROMPT_DISABLED=1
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
stage=$(mktemp -d -- "$target/.setup-XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT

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

if ! $play; then
    if ! command -v curl >/dev/null; then install_packages curl ca-certificates; fi
    if ! probe_compiler; then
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
source_directory=$(dirname -- "$source_script")
local_archive="$source_directory/CodeMage-Linux-x86_64.tar.gz"
if [[ -n ${CODEMAGE_MANIFEST_FILE:-} && $test_install == true ]]; then
    manifest=$(<"$CODEMAGE_MANIFEST_FILE")
elif [[ -f $source_directory/release.tsv && -f $local_archive ]]; then
    manifest=$(<"$source_directory/release.tsv")
elif ! manifest=$(gh api "repos/$repository/contents/tools/install/release.tsv" \
    -H 'Accept: application/vnd.github.raw+json' 2>/dev/null); then
    [[ $old_version =~ $version_pattern && -x "$target/$old_version/CodeMage.x86_64" ]] ||
        fail 'Aktualizace vyžaduje přístup k CodeMage a přihlášení přes gh auth login.'
    manifest=''
fi

version=$old_version
if [[ -n $manifest ]]; then
    IFS=$'\t' read -r version windows_hash linux_hash <<< "$manifest"
    [[ $version =~ $version_pattern && $linux_hash =~ ^[a-f0-9]{64}$ ]] || fail 'Seznam vydání je neplatný.'
    if [[ ! -x "$target/$version/CodeMage.x86_64" ]]; then
        fetch_game() {
            local archive=$local_archive
            if [[ ! -f $source_directory/release.tsv || ! -f $archive ]]; then
                archive="$stage/game.tar.gz"
                gh release download "$version" --repo "$repository" \
                    --pattern CodeMage-Linux-x86_64.tar.gz --output "$archive" || return 1
            fi
            printf '%s  %s\n' "$linux_hash" "$archive" | sha256sum --check --status &&
            tar --extract --gzip --file "$archive" --directory "$stage" &&
            test -x "$stage/CodeMage/CodeMage.x86_64" &&
            test -s "$stage/CodeMage/CodeMage.pck" &&
            test -s "$stage/CodeMage/libcpplite.linux.template_release.x86_64.so" &&
            mv -T -- "$stage/CodeMage" "$target/$version"
        }
        installed=false
        if $gui; then
            if (printf '# Stahuji a ověřuji hru…\n'; fetch_game; result=$?; printf '100\n'; exit "$result") |
               zenity --progress --pulsate --auto-close --no-cancel --title='CodeMage'; then installed=true; fi
        elif fetch_game; then installed=true
        fi
        if ! $installed; then
            [[ $old_version =~ $version_pattern && -x "$target/$old_version/CodeMage.x86_64" ]] ||
                fail 'Hru se nepodařilo stáhnout nebo ověřit.'
            version=$old_version
        fi
    fi
    printf '%s\n' "$version" > "$stage/active.txt"
    mv -fT -- "$stage/active.txt" "$active"
fi

if ! $play; then
    if [[ "$source_script" != "$target/CodeMage.sh" ]]; then install -m 755 -- "$source_script" "$target/CodeMage.sh"; fi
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
    install -m 644 -- "$target/$version/CodeMage.png" "$target/CodeMage.png"
fi
rm -rf -- "$stage"
trap - EXIT
cd -- "$target/$version"
exec ./CodeMage.x86_64
