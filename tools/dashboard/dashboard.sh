#!/bin/sh
set -eu

case ${1:-} in
    --help|-h) printf 'Usage: sh dashboard.sh [--once]\n'; exit 0 ;;
    ''|--once) [ "$#" -le 1 ] || exit 2 ;;
    *) printf 'Usage: sh dashboard.sh [--once]\n' >&2; exit 2 ;;
esac

root=$(pwd -P)
project=
while :; do
    if [ -e "$root/.git" ]; then
        project=$root
        break
    fi
    if [ -z "$project" ] && { [ -d "$root/.g-spec" ] || [ -d "$root/specs" ]; }; then
        project=$root
    fi
    [ "$root" != / ] || break
    root=${root%/*}
    root=${root:-/}
done
[ -n "$project" ] || { printf 'No Git repository or g-spec project found.\n' >&2; exit 1; }
cd "$project"

terminal=no
colors=no
if [ -t 1 ] && [ "${TERM:-dumb}" != dumb ]; then
    terminal=yes
    [ -n "${NO_COLOR:-}" ] || colors=yes
fi

snapshot() {
    if [ -d specs ]; then
        find specs -type f -name '*.md' | LC_ALL=C sort
    fi | LC_ALL=C awk -v columns="$1" -v colors="$colors" '
    function trim(text) {
        sub(/^[[:space:]]+/, "", text)
        sub(/[[:space:]]+$/, "", text)
        return text
    }
    function clean(text) {
        gsub(/[[:space:]]+/, " ", text)
        gsub(/[[:cntrl:]]/, "", text)
        return trim(text)
    }
    function scalar(text, quote, index_, char_, value) {
        text = trim(text)
        quote = substr(text, 1, 1)
        if (quote != "\"" && quote != single) {
            sub(/(^|[[:space:]]+)#.*/, "", text)
            return text
        }
        for (index_ = 2; index_ <= length(text); index_++) {
            char_ = substr(text, index_, 1)
            if (quote == "\"" && char_ == "\\") {
                char_ = substr(text, ++index_, 1)
                if (char_ ~ /^[nrt]$/) char_ = " "
            } else if (char_ == quote) {
                if (quote != single || substr(text, index_ + 1, 1) != quote)
                    return trim(substr(text, index_ + 1)) ~ /^(#.*)?$/ ? value : ""
                index_++
            }
            value = value char_
        }
        return ""
    }
    function metadata(path, line, field, block, raw, closed, result) {
        for (field in data) delete data[field]
        result = (getline line < path)
        sub(/^\357\273\277/, "", line)
        if (result != 1 || line !~ /^---[[:space:]]*$/) return "Missing YAML front matter."
        while ((getline line < path) == 1) {
            if (line ~ /^---[[:space:]]*$/) { closed = 1; break }
            if (block != "" && line ~ /^[[:blank:]]/) {
                data[block] = data[block] " " trim(line)
                continue
            }
            if (line ~ /^[[:space:]]*$/) continue
            block = ""
            if (line !~ /^(id|title|design|graybox|refinement):/) continue
            field = substr(line, 1, index(line, ":") - 1)
            if (field in data) return "Duplicate " field " field."
            raw = trim(substr(line, index(line, ":") + 1))
            if (raw ~ /^[>|][+-]?([[:space:]]+#.*)?$/) {
                data[field] = ""
                block = field
            } else data[field] = scalar(raw)
        }
        return closed ? "" : "Unclosed YAML front matter."
    }
    function paint(text, style) {
        return colors == "yes" ? esc "[" style "m" text esc "[0m" : text
    }
    function state(value, width, text) {
        text = sprintf("%-*s", width, labels[value])
        return (value in styles) ? paint(text, styles[value]) : text
    }
    function split_at(text, width, part, index_, byte) {
        if (length(text) <= width) return text
        part = substr(text, 1, width)
        for (index_ = length(part); index_ > 1; index_--) {
            if (substr(part, index_, 1) == " ") return substr(part, 1, index_ - 1)
        }
        while (substr(text, width + 1, 1) ~ /[\200-\277]/) width--
        return width > 0 ? substr(text, 1, width) : part
    }
    function row(file, title, design, graybox, refinement, file_part, title_part, first, indent, name_width) {
        indent = "  "
        name_width = file_width - length(indent)
        first = 1
        do {
            file_part = split_at(file, name_width)
            title_part = split_at(title, title_width)
            printf "%s%-*s  %-*s", indent, name_width, file_part, title_width, title_part
            if (first) printf "  %s  %s  %s", state(design, 8), state(graybox, 11), state(refinement, 11)
            printf "\n"
            first = 0
            file = substr(file, length(file_part) + 1)
            title = trim(substr(title, length(title_part) + 1))
        } while (file != "" || title != "")
    }
    function group(folder, item) {
        print paint(folder == "." ? "specs/" : clean(folder) "/", "1;38;2;191;128;255")
        for (item = 1; item <= count[folder]; item++) {
            row(files[folder, item], titles[folder, item], designs[folder, item], grayboxes[folder, item], refinements[folder, item])
        }
    }
    function progress(total, done) { return total ? (done + 0) "/" total : "N/A" }
    BEGIN {
        single = sprintf("%c", 39)
        esc = sprintf("%c", 27)
        if (columns < 66) columns = 66
        file_width = int(columns / 4)
        if (file_width > 32) file_width = 32
        title_width = columns - file_width - 38
        labels["draft"] = "Draft"; labels["approved"] = "Approved"
        labels["pending"] = "Pending"; labels["in_progress"] = "In progress"
        labels["in_review"] = "In review"; labels["completed"] = "Completed"
        labels["stale"] = "Stale"; labels["not_applicable"] = "N/A"
        labels["invalid"] = "Invalid"; labels["-"] = "-"
        implementation = "^(pending|in_progress|in_review|completed|stale|not_applicable)$"
        styles["approved"] = styles["completed"] = "1;32"
        styles["in_progress"] = "36"; styles["in_review"] = "33"
        styles["stale"] = styles["invalid"] = "31"
        styles["draft"] = styles["pending"] = styles["not_applicable"] = "2"
    }
    {
        path = $0
        relative = substr(path, 7)
        file = relative; sub(/^.*\//, "", file)
        folder = relative == file ? "." : substr(relative, 1, length(relative) - length(file) - 1)
        if (!(folder in count)) order[++groups] = folder
        item = ++count[folder]
        files[folder, item] = clean(file)
        problem = metadata(path)
        close(path)
        expected = relative; sub(/\.md$/, "", expected)
        title = clean(data["title"])
        if (problem == "" && (data["id"] != expected || expected !~ /^[a-z0-9]+(-[a-z0-9]+)*(\/[a-z0-9]+(-[a-z0-9]+)*)*$/))
            problem = "Expected a canonical ID matching " clean(expected) "."
        if (problem == "" && title == "") problem = "Expected a non-empty title."
        if (problem == "" && data["design"] !~ /^(draft|approved)$/) problem = "Invalid or missing design state."
        if (problem == "" && data["graybox"] !~ implementation) problem = "Invalid or missing graybox state."
        if (problem == "" && data["refinement"] !~ implementation) problem = "Invalid or missing refinement state."
        if (problem != "") {
            invalid++
            titles[folder, item] = problem
            designs[folder, item] = "invalid"
            grayboxes[folder, item] = refinements[folder, item] = "-"
        } else {
            valid++
            approved += (data["design"] == "approved")
            gray_total += (data["graybox"] != "not_applicable")
            gray_done += (data["graybox"] == "completed")
            final_total += (data["refinement"] != "not_applicable")
            final_done += (data["refinement"] == "completed")
            titles[folder, item] = title
            designs[folder, item] = data["design"]
            grayboxes[folder, item] = data["graybox"]
            refinements[folder, item] = data["refinement"]
        }
    }
    END {
        print paint(" G-SPEC / SPEC DASHBOARD  |  LIVE ", "1;37;48;2;128;0;255")
        printf "Design %s  |  Graybox %s  |  Refinement %s", progress(valid, approved), progress(gray_total, gray_done), progress(final_total, final_done)
        if (invalid) printf "  |  Invalid files: %d", invalid
        if (!groups) printf "  |  No specs found"
        printf "\n\n"
        print paint(sprintf("%-*s  %-*s  %-8s  %-11s  %s", file_width, "File", title_width, "Title", "Design", "Graybox", "Refinement"), "1;38;2;191;128;255")
        if ("." in count) group(".")
        for (index_ = 1; index_ <= groups; index_++) if (order[index_] != ".") group(order[index_])
    }'
}

trap 'exit 130' INT
trap 'exit 0' HUP TERM
previous=
while :; do
    width=${COLUMNS:-80}
    if [ "$terminal" = yes ] && size=$(stty size 2>/dev/null); then
        width=${size##* }
    fi
    current=$(snapshot "$width")
    if [ "$current" != "$previous" ]; then
        if [ "$terminal" = yes ] && [ "${1:-}" != --once ]; then
            printf '\033[H\033[2J'
        fi
        printf '%s\n' "$current"
        previous=$current
    fi
    [ "${1:-}" != --once ] || break
    sleep 1
done