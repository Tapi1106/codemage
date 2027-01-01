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
tools_only=false
films=''
films_only=false
film_sizes='1,6 0,6' # Ověřuje build_films.py.
all_languages='cpp c python javascript csharp java sql'
languages=''
target="${CODEMAGE_INSTALL_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/CodeMage}"
# Spouštěč otevřený bez parametrů přidává jazyky ke hře, u které leží.
if [[ -f "$(dirname -- "$source_script")/active.txt" ]]; then target=$(dirname -- "$source_script"); fi

# Oficiální archivy vydavatelů: jazyk, název, složka, adresa, SHA-256, program.
# Ostatní nástroje (g++, git, python3, sqlite3) dodá správce balíčků.
tool_list=$(cat <<'EOF'
javascript	JavaScript (Node.js)	node-26.15.1	https://nodejs.org/dist/v26.15.1/node-v26.15.1-linux-x64.tar.gz	1866b4e5a0116e006cdffd40c32980429760613406df18fa5e8900efd0a662cd	node-v26.15.1-linux-x64/bin/node
java	Java (OpenJDK)	java-25.0.5	https://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_linux_hotspot_25.0.5.1_2.tar.gz	760f91b22c3efc9bd1b64ff950598231be82928cc807e30691a0e7a2995a62c0	jdk-25.0.5.1+2/bin/javac
csharp	C# (.NET)	dotnet-10.0.405	https://builds.dotnet.microsoft.com/dotnet/Sdk/10.0.405/dotnet-sdk-10.0.405-linux-x64.tar.gz	503f51433c556f1e9c7dacfd2f30d0c77fa4a4d0d9fb0d80859255a15f7fd56f	dotnet
EOF
)

for argument in "$@"; do
    if [[ $languages == next ]]; then languages=${argument//,/ }; continue; fi
    if [[ $films == next ]]; then films=$argument; continue; fi
    case "$argument" in
        --tools) tools_only=true; languages=next ;;
        --languages) languages=next ;;
        --get-films) films_only=true; films=next ;;
        --films) films=next ;;
        --play) play=true; target=$(dirname -- "$source_script") ;;
        --cli) test_install=true ;;
        --no-menu) menu=false ;;
        *) printf 'Neznámý argument: %s\n' "$argument" >&2; exit 2 ;;
    esac
done

fail() {
    printf '%s\n' "$*" >&2
    if $gui; then zenity --error --title='CodeMage' --text="$*" || :; fi
    exit 1
}
[[ $languages != next ]] || fail 'Chybí jazyk.'
[[ $films =~ ^(full|small|none|)$ ]] || fail 'Kvalita filmů je full, small, nebo none.'
wants() { [[ " $languages " == *" $1 "* ]]; }
[[ $(uname -m) == x86_64 ]] || fail 'CodeMage vyžaduje Linux x86-64.'

# Vrací chybu, když se balíčky nepodařilo přidat. Co s tím, rozhoduje volající: nástroj jazyka instalaci nezastaví.
install_packages() {
    local elevated=() quiet=()
    if (( EUID != 0 )); then
        # Z nabídky aplikací není kam napsat heslo ani odpověď, okno na heslo otevře pkexec.
        if [[ ! -t 0 ]] && command -v pkexec >/dev/null; then elevated=(pkexec)
        elif command -v sudo >/dev/null; then elevated=(sudo)
        else printf 'Instalace balíčků vyžaduje sudo.\n' >&2; return 1; fi
    fi
    if command -v apt-get >/dev/null; then
        "${elevated[@]}" apt-get update || :
        "${elevated[@]}" apt-get install -y "$@"
    elif command -v dnf >/dev/null; then
        "${elevated[@]}" dnf install -y "$@"
    elif command -v pacman >/dev/null; then
        [[ -t 0 ]] || quiet=(--noconfirm)
        "${elevated[@]}" pacman -S --needed "${quiet[@]}" "$@"
    elif command -v zypper >/dev/null; then
        [[ -t 0 ]] || quiet=(--non-interactive)
        "${elevated[@]}" zypper "${quiet[@]}" install "$@"
    else
        printf 'Neznámý správce balíčků, nainstaluj ručně: %s\n' "$*" >&2
        return 1
    fi
}

if $tools_only || $films_only; then
    # Hra volá přibalenou kopii ve složce launcher. Přenosná hra má nástroje u sebe, instalovaná vedle verzí.
    [[ $(basename -- "$(dirname -- "$source_script")") == launcher ]] || fail 'Nástroje stahuje jen kopie přibalená ke hře.'
    target=$(dirname -- "$(dirname -- "$source_script")")
    if [[ $(basename -- "$target") == v* && -f "$(dirname -- "$target")/active.txt" ]]; then target=$(dirname -- "$target"); fi
fi

if ! $test_install && ! $tools_only && ! $films_only && [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]]; then
    if ! $play && ! command -v zenity >/dev/null; then
        printf 'Připravuji grafické okno instalátoru.\n'
        install_packages zenity || :
    fi
    if command -v zenity >/dev/null; then gui=true; fi
fi

if $gui && ! $play; then
    mkdir -p -- "$(dirname -- "$target")"
    selected=$(zenity --file-selection --directory --filename="$(dirname -- "$target")/" \
        --title='CodeMage · vyber nadřazenou složku pro instalaci') || exit 0
    target="${selected%/}/CodeMage"
    if [[ -f "${selected%/}/active.txt" ]]; then target=${selected%/}; fi
    # Nová instalace nabízí všechno, k hotové hře se přidá jen to, co hráč zaškrtne.
    tick=TRUE
    if [[ -f "$target/active.txt" ]]; then tick=FALSE; fi
    languages=$(zenity --list --checklist --title='CodeMage' --width=460 --height=380 --separator=' ' --print-column=2 --hide-column=2 \
        --text='Které jazyky se chceš učit? Další přidáš, když instalátor spustíš znovu.' --column='' --column='' --column='Jazyk' \
        $tick 'cpp c' 'C++ a C (GCC)' $tick csharp 'C# (.NET) · 232 MB' $tick java 'Java (OpenJDK) · 135 MB' \
        $tick javascript 'JavaScript (Node.js) · 61 MB' $tick python 'Python' $tick sql 'SQL (SQLite)') || exit 0
    # K hotové hře se filmy přidávají v jejím hlavním menu.
    if [[ $tick == TRUE ]]; then
        films=$(zenity --list --radiolist --title='CodeMage' --width=460 --height=260 --print-column=2 --hide-column=2 \
            --text='Filmy příběhu. Po úvodu je hra dotáhne na pozadí.' --column='' --column='' --column='Kvalita' \
            TRUE full "Plná kvalita · ${film_sizes% *} GB" FALSE small "Úsporná, pro slabší počítače · ${film_sizes#* } GB" \
            FALSE none 'Teď ne, stáhnu je později ve hře') || exit 0
    fi
    if ! zenity --question --title='CodeMage' --text='Přidat CodeMage do nabídky aplikací?'; then menu=false; fi
fi

if ! $gui && ! $play && [[ -z $languages ]]; then
    if $test_install; then languages=cpp; else languages=$all_languages; fi
fi
if ! $gui && ! $play && ! $test_install && [[ -z $films ]]; then films=full; fi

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

absent=()
absent_text=''
source_directory=$(dirname -- "$source_script")
local_archive="$source_directory/$package"
use_local=false
curl_args=(-q --proto =https --proto-redir =https --tlsv1.2 --max-redirs 5 -fsSL)
if ! $play && [[ ! -v CODEMAGE_UPDATE_BASE && -f $source_directory/release.tsv && -f $local_archive ]]; then
    use_local=true
fi
# Starší balíček vedle instalátoru nesmí vrátit novější nainstalovanou hru.
if $use_local && [[ -f $target/active.txt ]]; then
    IFS=$'\t' read -r local_version _ < "$source_directory/release.tsv" || :
    newest=$(printf '%s\n' "$(<"$target/active.txt")" "$local_version" | sort -V | tail -n 1)
    if [[ $newest != "$local_version" ]]; then use_local=false; fi
fi

if ! $play && ! $tools_only && ! $films_only; then
    if ! $use_local && ! command -v curl >/dev/null; then
        install_packages curl ca-certificates || fail 'Ke stažení hry chybí curl a nepodařilo se ho nainstalovat.'
    fi
    # Chybějící balíček jazyka instalaci nezastaví, hra bez něj běží. Co chybí, se hráč dozví na konci.
    packages=()
    if [[ -n ${languages// } ]]; then
        command -v git >/dev/null || packages+=(git)
        if wants python && ! command -v python3 >/dev/null; then
            if command -v pacman >/dev/null; then packages+=(python); else packages+=(python3); fi
        fi
        if wants sql && ! command -v sqlite3 >/dev/null; then
            if command -v dnf >/dev/null || command -v pacman >/dev/null; then packages+=(sqlite); else packages+=(sqlite3); fi
        fi
    fi
    if { wants cpp || wants c; } && ! probe_compiler; then
        if $test_install && [[ -v CODEMAGE_UPDATE_BASE ]]; then fail 'Pro zkoušku chybí kompilátor C++20.'; fi
        if command -v pacman >/dev/null; then packages+=(gcc)
        elif command -v dnf >/dev/null || command -v zypper >/dev/null; then packages+=(gcc-c++)
        else packages+=(g++); fi
    fi
    if (( ${#packages[@]} )) && ! { $test_install && [[ -v CODEMAGE_UPDATE_BASE ]]; }; then
        printf 'Instaluji balíčky: %s\n' "${packages[*]}"
        install_packages "${packages[@]}" || :
    fi
    if [[ -n ${languages// } ]] && ! command -v git >/dev/null; then absent+=(Git); fi
    if wants python && ! command -v python3 >/dev/null; then absent+=(Python); fi
    if wants sql && ! command -v sqlite3 >/dev/null; then absent+=(SQLite); fi
    if { wants cpp || wants c; } && ! probe_compiler; then absent+=('kompilátor C++20'); fi
    if (( ${#absent[@]} )); then
        absent_text=$(printf '%s, ' "${absent[@]}")
        absent_text="Nepodařilo se nainstalovat: ${absent_text%, }."
        printf '%s\n' "$absent_text" >&2
    fi
fi

# Stáhne, ověří a vyzkouší nástroje vybraných jazyků. Chyba jednoho nezastaví ostatní.
install_tools() {
    local list=$tool_list failed='' language label folder url hash program work
    local -a arguments=("${curl_args[@]}")
    wants javascript || wants java || wants csharp || return 0
    if [[ -v CODEMAGE_UPDATE_BASE ]]; then
        [[ $CODEMAGE_UPDATE_BASE =~ ^http://(127\.0\.0\.1|localhost):[1-9][0-9]{0,4}$ ]] || return 1
        arguments=(-q --proto =http --noproxy '*' -fsS)
        list=$(curl "${arguments[@]}" --max-time 10 --max-filesize 4096 "$CODEMAGE_UPDATE_BASE/tools.tsv") || return 1
    fi
    # Hra i ručně spuštěný instalátor mohou chtít totéž, druhý počká na prvního.
    exec 9> "$target/.tools.lock"
    if command -v flock >/dev/null; then flock 9; fi
    while IFS=$'\t' read -r language label folder url hash program; do
        if [[ -z $language ]] || ! wants "$language" || [[ -x "$target/$folder/$program" ]]; then continue; fi
        printf 'Stahuji %s…\n' "$label"
        work=$(mktemp -d -- "$stage/tool-XXXXXXXX") && mkdir -- "$work/files"
        if curl "${arguments[@]}" --connect-timeout 10 --max-time 7200 --speed-limit 1 --speed-time 30 "$url" -o "$work/tool.tar.gz" &&
            printf '%s  %s\n' "$hash" "$work/tool.tar.gz" | sha256sum --check --status &&
            tar --force-local --extract --gzip --no-same-owner --file "$work/tool.tar.gz" --directory "$work/files" &&
            "$work/files/$program" --version >/dev/null 2>&1 < /dev/null &&
            { [[ ! -e "$target/$folder" ]] || mv -T -- "$target/$folder" "$work/old"; } &&
            mv -T -- "$work/files" "$target/$folder"
        then :; else failed+="${failed:+, }$label"; fi
    done <<< "$list"
    exec 9>&-
    if [[ -n $failed ]]; then printf 'Nepodařilo se stáhnout: %s.\n' "$failed" >&2; return 1; fi
}

# Stáhne filmy podle seznamu přibaleného ke hře: $1 složka launcher, $2 kvalita, $3 kolik jich chybějících nejvýš.
# Každý film je samostatný soubor, přerušené stahování tak naváže dalším. Kód 5 znamená plný disk.
# Běží přímo v procesu, který hra spustila: když ho při změně kvality zastaví, hned se uvolní i zámek.
get_films() {
    local list=$1/films.tsv wanted=$2 limit=$3 source=$release_url
    local quality id name size hash release free need=0 failed=0 row=0 count=0 work
    local -a arguments=("${curl_args[@]}") missing=()
    if [[ -v CODEMAGE_UPDATE_BASE ]]; then
        [[ $CODEMAGE_UPDATE_BASE =~ ^http://(127\.0\.0\.1|localhost):[1-9][0-9]{0,4}$ ]] || return 1
        arguments=(-q --proto =http --noproxy '*' -fsS)
        source=$CODEMAGE_UPDATE_BASE
    fi
    [[ -f $list ]] || return 1
    # Poslední volba platí: kdo právě stahuje jinou kvalitu, po rozdělaném filmu skončí a pustí zámek.
    printf '%s\n' "$wanted" > "$target/.films.wanted"
    exec 8> "$target/.films.lock"
    if command -v flock >/dev/null; then flock 8; fi
    while IFS=$'\t' read -r quality id name size hash release; do
        [[ $quality == "$wanted" ]] || continue
        if [[ ! $name =~ ^[a-z0-9_-]+\.ogv$ || ! $size =~ ^[1-9][0-9]{0,11}$ || ! $hash =~ ^[a-f0-9]{64}$ || ! $release =~ ^[a-z0-9-]+$ ]]; then
            printf 'Seznam filmů je poškozený.\n' >&2
            return 1
        fi
        count=$((count + 1))
        if (( count > limit )); then break; fi
        if [[ -f $target/films/$name && $(stat -c %s -- "$target/films/$name") == "$size" ]]; then continue; fi
        missing+=("$name $size $hash $release")
        need=$((need + size))
    done < "$list"
    (( count > 0 )) || return 1
    free=$(df -PB1 -- "$target" | awk 'NR == 2 { print $4 }') || free=''
    if (( need > 0 )) && [[ $free =~ ^[0-9]+$ ]] && (( free < need + 200000000 )); then
        printf 'Na disku není dost místa pro filmy.\n' >&2
        return 5
    fi
    mkdir -p -- "$target/films"
    for work in "${missing[@]}"; do
        if [[ $(cat -- "$target/.films.wanted" 2>/dev/null) != "$wanted" ]]; then break; fi
        read -r name size hash release <<< "$work"
        printf 'Stahuji %s…\n' "$name"
        if curl "${arguments[@]}" --retry 1 --connect-timeout 10 --max-time 7200 --speed-limit 1 --speed-time 30 \
                "$source/$release/$name" -o "$stage/film.ogv" 8>&- &&
            printf '%s  %s\n' "$hash" "$stage/film.ogv" | sha256sum --check --status &&
            mv -fT -- "$stage/film.ogv" "$target/films/$name"
        then row=0
        else
            failed=$((failed + 1)); row=$((row + 1))
            # Spadlé připojení: nečekat na vypršení u všech zbylých filmů.
            if (( row == 3 )); then break; fi
        fi
    done
    if (( failed )); then printf 'Filmy se nepodařilo stáhnout celé.\n' >&2; return 1; fi
}

if $films_only; then
    [[ $films == full || $films == small ]] || fail 'Kvalita filmů je full, nebo small.'
    result=0
    get_films "$(dirname -- "$source_script")" "$films" 999 || result=$?
    exit "$result"
fi

if $tools_only; then
    install_tools || exit 1
    # Zbytek patří správci balíčků a ten chce heslo. Kód 3 řekne hře, ať hráče pošle k instalátoru.
    if wants git && ! command -v git >/dev/null; then exit 3; fi
    if wants python && ! command -v python3 >/dev/null; then exit 3; fi
    if wants sql && ! command -v sqlite3 >/dev/null; then exit 3; fi
    if wants cpp && ! command -v g++ >/dev/null && ! command -v clang++ >/dev/null; then exit 3; fi
    if wants c && ! command -v gcc >/dev/null && ! command -v clang >/dev/null; then exit 3; fi
    exit 0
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
        fail 'Hru se nepodařilo stáhnout nebo ověřit. Zkontroluj připojení k internetu.'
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
Actions=languages;

[Desktop Action languages]
Name=Přidat jazyky
Name[en]=Add languages
Exec="$launcher"
EOF
    fi
    printf 'CodeMage je připravený. Spuštění: %s --play\n' "$target/CodeMage.sh"
    problem=''
    if $gui; then
        (printf '# Stahuji a ověřuji nástroje jazyků…\n'; install_tools 2> "$stage/problem" || :; printf '100\n') |
            zenity --progress --pulsate --auto-close --no-cancel --title='CodeMage' || :
        problem=$(<"$stage/problem")
        problem+="${problem:+ }$absent_text"
        if [[ -n $problem ]]; then
            zenity --warning --title='CodeMage' \
                --text="$problem Hra je nainstalovaná. Chybějící nástroje přidáš, když instalátor spustíš znovu." || :
        fi
    else
        install_tools || problem=yes
    fi
    # Jen úvod, zbytek si po spuštění dotáhne hra.
    if [[ -z $old_version && ( $films == full || $films == small ) ]]; then
        if $gui; then
            (printf '# Stahuji úvodní film…\n'; get_films "$target/$version/launcher" "$films" 1 2> "$stage/problem" || printf 'yes\n' >> "$stage/problem"; printf '100\n') |
                zenity --progress --pulsate --auto-close --no-cancel --title='CodeMage' || :
            if [[ -s $stage/problem ]]; then
                zenity --warning --title='CodeMage' --text='Filmy se nepodařilo stáhnout. Stáhneš je v hlavním menu hry pod Filmy.' || :
            fi
        else
            get_films "$target/$version/launcher" "$films" 1 || printf 'Filmy stáhneš v hlavním menu hry pod Filmy.\n' >&2
        fi
    fi
    if $test_install; then exit 0; fi
    # Ke hře, která už tu byla, se jen přidávaly jazyky.
    if [[ -n $old_version ]]; then
        if $gui && [[ -z $problem ]]; then zenity --info --title='CodeMage' --text='Hotovo. Jestli hra běží, spusť ji znovu.' || :; fi
        exit 0
    fi
fi

if [[ -f "$target/$version/CodeMage.png" ]]; then
    install -m 644 -- "$target/$version/CodeMage.png" "$target/CodeMage.png" || :
fi
rm -rf -- "$stage"
trap - EXIT
cd -- "$target/$version"
# Hra nesmí zdědit zámek filmů, sama by pak na něj při stahování čekala.
exec ./CodeMage.x86_64 8>&-
