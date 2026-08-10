#!/bin/sh
# LOCAL DEVELOPMENT ONLY. This script does not install anything from GitHub.
# It symlinks the skills in *this working tree* so edits take effect on the
# agent's next run. To simply use these skills, see "Installation" in
# README.md: `npx skills add willirath/wragentskills` or `gh skill install`.
# Symlink every skill under skills/ into ~/.claude/skills/ (Claude Code personal scope).
# Idempotent: an existing symlink is replaced, a real directory is never clobbered.
set -eu

# Resolve repo root from this script's location, regardless of CWD.
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(cd -- "$script_dir/.." && pwd)
src_dir="$repo_root/skills"
target_dir="$HOME/.claude/skills"

mkdir -p "$target_dir"

linked=0
for skill in "$src_dir"/*/; do
    [ -d "$skill" ] || continue
    name=$(basename "$skill")
    dest="$target_dir/$name"
    # Remove an existing link first. `ln -sf` alone would follow a link that
    # already points at a directory and create the new link *inside* it.
    if [ -L "$dest" ]; then
        rm -f "$dest"
    elif [ -e "$dest" ]; then
        echo "  skipped $name: $dest exists and is not a symlink" >&2
        continue
    fi
    ln -s "${skill%/}" "$dest"
    echo "  linked $name -> $dest"
    linked=$((linked + 1))
done

echo "Linked $linked skill(s) into $target_dir"
