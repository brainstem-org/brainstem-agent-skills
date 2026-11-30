#!/usr/bin/env bash
# Copy the BrainSTEM skills into an agent's skills directory.
#
#   tools/install.sh claude            # ~/.claude/skills        (Claude Code, all projects)
#   tools/install.sh claude --project  # ./.claude/skills        (Claude Code, current project)
#   tools/install.sh codex             # ~/.agents/skills        (Codex, all projects)
#   tools/install.sh codex --project   # ./.agents/skills        (Codex, current repository)
#   tools/install.sh <directory>       # any directory that holds <skill>/SKILL.md folders
#
# Existing brainstem-* skill folders in the target are replaced; nothing else is touched.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
usage="usage: tools/install.sh claude|codex|<directory> [--project]"
target="${1:-}"
scope="${2:-}"

if [ "$target" = "-h" ] || [ "$target" = "--help" ]; then
  echo "$usage"
  exit 0
fi
if [ -z "$target" ] || [ "$#" -gt 2 ]; then
  echo "$usage" >&2
  exit 2
fi

case "$target" in
  claude) base=".claude/skills" ;;
  codex) base=".agents/skills" ;;
  *) base="" ;;
esac

if [ -n "$base" ]; then
  case "$scope" in
    "") dest="$HOME/$base" ;;
    --project) dest="$PWD/$base" ;;
    *) echo "$usage" >&2; exit 2 ;;
  esac
else
  if [ -n "$scope" ]; then echo "$usage" >&2; exit 2; fi
  dest="$target"
fi

mkdir -p "$dest"
for skill in "$repo"/skills/*/; do
  name="$(basename "$skill")"
  [ -f "$skill/SKILL.md" ] || continue
  rm -rf "${dest:?}/$name"
  cp -R "$skill" "$dest/$name"
  echo "installed $name -> $dest/$name"
done
