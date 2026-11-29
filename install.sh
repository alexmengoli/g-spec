#!/bin/sh
set -eu

fail() {
    printf 'g-spec installation failed: %s\n' "$*" >&2
    exit 1
}

[ "$#" -le 1 ] || fail 'Usage: sh install.sh [destination]'
source_dir=
if [ -f "$0" ]; then
    source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || fail 'Cannot locate the installer.'
fi
downloaded=no
if [ -z "$source_dir" ] || [ ! -f "$source_dir/VERSION" ]; then
    releases=https://github.com/alexmengoli/g-spec/releases
    command -v unzip >/dev/null || fail 'unzip is required to extract the release.'
    latest=$(curl -fsSL -o /dev/null -w '%{url_effective}' "$releases/latest") ||
        fail 'Could not find the latest GitHub release.'
    tag=${latest##*/}
    printf '%s\n' "$tag" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+$' ||
        fail "Invalid GitHub release version: $tag"

    download_dir=$(mktemp -d) || fail 'Could not create a temporary directory.'
    trap 'rm -rf -- "$download_dir"' 0
    trap 'exit 1' HUP INT TERM
    package=g-spec-$tag
    curl -fsSL "$releases/download/$tag/$package.zip" -o "$download_dir/release.zip" ||
        fail "Could not download $package.zip."
    unzip -q "$download_dir/release.zip" -d "$download_dir" || fail 'Could not extract the release.'
    source_dir=$download_dir/$package
    downloaded=yes
fi
[ -f "$source_dir/VERSION" ] || fail 'The release is missing its VERSION file.'
version=$(cat "$source_dir/VERSION") || fail 'Cannot read the release version.'
[ -n "$version" ] || fail 'The release version is empty.'
[ "$downloaded" = no ] || [ "$version" = "$tag" ] || fail "Expected release $tag, found $version."
destination=${1:-.}
# Make relative paths safe to pass to system commands, including names beginning with a dash.
case $destination in /*) ;; *) destination=./$destination ;; esac
mkdir -p "$destination" || fail "Cannot create destination: $destination"
cd "$destination" || fail "Cannot open destination: $destination"

check_directory() {
    if [ -L "$1" ] || { [ -e "$1" ] && [ ! -d "$1" ]; }; then
        fail "Expected a regular directory: $1"
    fi
}

install_file() (
    if [ -L "$2" ] || { [ -e "$2" ] && [ ! -f "$2" ]; }; then
        fail "Expected a regular file: $2"
    fi
    [ "$mode" = copy ] || exit 0
    temporary=$(mktemp "${2%/*}/.g-spec-install.XXXXXX") || fail "Cannot stage $2"
    trap 'rm -f "$temporary"' 0
    cp -p "$1" "$temporary" && mv -f "$temporary" "$2" || fail "Cannot write $2"
)

install_tree() (
    [ -d "$1" ] || fail "Missing release directory: $1"
    check_directory "$2"
    if [ "$mode" = copy ]; then
        mkdir -p "$2" || fail "Cannot create directory: $2"
    fi
    for entry in "$1"/*; do
        if [ -d "$entry" ]; then
            install_tree "$entry" "$2/${entry##*/}"
        elif [ -f "$entry" ]; then
            install_file "$entry" "$2/${entry##*/}"
        fi
    done
)

install_release() {
    for directory in .agents .agents/skills .g-spec .g-spec/framework; do
        check_directory "$directory"
    done
    for skill in init discover graybox asset refine status change; do
        skill_dir=g-spec-$skill
        [ -f "$source_dir/skills/$skill_dir/SKILL.md" ] || fail "Missing release skill: $skill_dir"
        [ ! -d ".agents/skills/$skill_dir" ] || existing=yes
        install_tree "$source_dir/skills/$skill_dir" ".agents/skills/$skill_dir"
    done
    install_tree "$source_dir/templates" .g-spec/framework/templates
    install_tree "$source_dir/tools" .g-spec/framework/tools
    if [ -d "$source_dir/migrations" ]; then
        install_tree "$source_dir/migrations" .g-spec/framework/migrations
    fi
    for file in README.md GUIDE.md LICENSE VERSION; do
        [ -f "$source_dir/$file" ] || fail "Missing release file: $file"
        install_file "$source_dir/$file" ".g-spec/framework/$file"
    done
}

existing=no
[ ! -d .g-spec/framework ] || existing=yes
mode=check
install_release
if [ "$existing" = yes ]; then
    printf 'Existing g-spec installation found. Replace shipped files with %s? [y/N] ' "$version"
    answer=
    if [ "$downloaded" = no ] || [ -t 0 ]; then
        read -r answer || answer=
    elif ( : </dev/tty ) 2>/dev/null; then
        read -r answer </dev/tty || answer=
    fi
    if [ "$answer" != y ] && [ "$answer" != Y ]; then
        printf 'Installation cancelled.\n'
        exit 0
    fi
fi

mode=copy
install_release
printf 'Installed g-spec %s in %s.\n' "$version" "$(pwd)"
if [ "$existing" = no ]; then
    printf 'Open the game folder in your coding agent. Invoke $g-spec-init or ask it to follow .agents/skills/g-spec-init/SKILL.md.\n'
elif [ -d "$source_dir/migrations" ]; then
    printf 'For an initialized project, follow the migration steps under .g-spec/framework/migrations/.\n'
fi
