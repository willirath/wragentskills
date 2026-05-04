#!/bin/sh
# Symlink every skill under skills/ into ~/.agents/skills/ (Codex CLI user scope).
# Idempotent: ln -sf replaces stale links.
set -eu

script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(cd -- "$script_dir/.." && pwd)
src_dir="$repo_root/skills"
target_dir="$HOME/.agents/skills"

mkdir -p "$target_dir"

linked=0
for skill in "$src_dir"/*/; do
    [ -d "$skill" ] || continue
    name=$(basename "$skill")
    ln -sf "$skill" "$target_dir/$name"
    echo "  linked $name -> $target_dir/$name"
    linked=$((linked + 1))
done

echo "Linked $linked skill(s) into $target_dir"
