#!/usr/bin/env bash
# ai-project-discovery installer (Git Bash / Linux / macOS)
# Usage:
#   ./install.sh                 # link skill into agent skill roots (symlink/junction, no copy)
#   ./install.sh -f              # replace old copies or incorrect links
#   ./install.sh -u              # remove links (real directory copies are not deleted without -f)
#   ./install.sh -t <dir>        # custom skill root; repeatable
#
# Default runtime installs must run from a checkout of branch main.
# Set AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE=1 only for explicit tests/exceptions.
set -euo pipefail

project="$(cd "$(dirname "$0")" && pwd)"
name='ai-project-discovery'
skill_src="$project/skill/$name"
force=0
uninstall=0
custom_roots=()

usage() {
  sed -n '2,9p' "$0"
}

while [ $# -gt 0 ]; do
  case "$1" in
    -f|--force) force=1 ;;
    -u|--uninstall) uninstall=1 ;;
    -t|--target-root)
      [ $# -ge 2 ] || { echo "missing value for $1" >&2; exit 2; }
      custom_roots+=("$2"); shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

[ -f "$skill_src/SKILL.md" ] || { echo "missing skill definition: $skill_src/SKILL.md" >&2; exit 1; }

assert_main_link_source() {
  [ "$uninstall" = 1 ] && return 0
  [ "${#custom_roots[@]}" -gt 0 ] && return 0
  if [ "${AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE:-}" = 1 ]; then
    echo "warning: non-main install source explicitly allowed by environment override" >&2
    return 0
  fi
  if git -C "$project" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    branch="$(git -C "$project" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
    if [ "$branch" != "main" ]; then
      echo "error: default runtime link source must be the primary checkout of branch main (current: ${branch:-unknown})" >&2
      echo "use the main worktree, choose copy installation for fixed versions, or set AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE=1 for an explicit test/exception" >&2
      exit 1
    fi
  fi
}

assert_main_link_source

home_dir="${USERPROFILE:-$HOME}"
appdata="${APPDATA:-$home_dir/.config}"
if [ "${#custom_roots[@]}" -gt 0 ]; then
  roots=("${custom_roots[@]}")
else
  roots=(
    "$home_dir/.agents/skills"
    "$appdata/devin/skills"
    "$home_dir/.codex/skills"
    "$home_dir/.claude/skills"
  )
fi

same_link_target() {
  local target="$1" expected="$2" actual
  actual="$(readlink "$target" 2>/dev/null || true)"
  [ -n "$actual" ] || return 1
  if command -v cygpath >/dev/null 2>&1 && [[ "$actual" =~ ^[A-Za-z]:[\\/] ]]; then
    actual="$(cygpath -u "$actual")"
  fi
  if [[ "$actual" != /* ]]; then
    actual="$(dirname "$target")/$actual"
  fi
  [ "$(cd "$actual" 2>/dev/null && pwd -P)" = "$(cd "$expected" 2>/dev/null && pwd -P)" ]
}

make_link() {
  local target="$1" src="$2"
  if command -v cmd >/dev/null 2>&1 && command -v cygpath >/dev/null 2>&1; then
    if cmd //c mklink //J "$(cygpath -w "$target")" "$(cygpath -w "$src")" >/dev/null; then
      echo "junction: $target -> $src"
      return 0
    fi
    echo "cannot create junction: $target" >&2
    return 1
  fi
  if ln -s "$src" "$target" 2>/dev/null; then
    echo "symlink: $target -> $src"
    return 0
  fi
  echo "cannot create link: $target" >&2
  return 1
}

remove_link() {
  local target="$1"
  if command -v cmd >/dev/null 2>&1 && command -v cygpath >/dev/null 2>&1 && [ ! -L "$target" ]; then
    cmd //c rmdir "$(cygpath -w "$target")" >/dev/null
  else
    rm -f "$target"
  fi
}

for root in "${roots[@]}"; do
  target="$root/$name"

  if [ "$uninstall" = 1 ]; then
    if [ ! -e "$target" ] && [ ! -L "$target" ]; then
      echo "absent: $target"
      continue
    fi
    if [ -L "$target" ]; then
      remove_link "$target"
      echo "removed link: $target"
    elif [ -d "$target" ] && [ -f "$target/SKILL.md" ] && [ "$force" = 1 ]; then
      echo "warning: removing copied skill directory because -f was specified: $target" >&2
      rm -rf "$target"
      echo "removed copy: $target"
    else
      echo "warning: skipping non-link directory (use -u -f to remove an old copy): $target" >&2
    fi
    continue
  fi

  mkdir -p "$root"

  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ -L "$target" ]; then
      if same_link_target "$target" "$skill_src"; then
        echo "already linked: $target -> $skill_src"
        continue
      fi
      if [ "$force" != 1 ]; then
        echo "warning: existing link points elsewhere, skipping (use -f to rebuild): $target" >&2
        continue
      fi
      remove_link "$target"
    elif [ -d "$target" ] && [ -f "$target/SKILL.md" ]; then
      if [ "$force" != 1 ]; then
        echo "warning: existing copied skill is not a link, skipping (use -f to replace with a link): $target" >&2
        continue
      fi
      echo "warning: replacing copied skill with a link because -f was specified: $target" >&2
      rm -rf "$target"
    else
      echo "warning: existing non-skill directory, skipping: $target" >&2
      continue
    fi
  fi

  make_link "$target" "$skill_src"
done

if [ "$uninstall" = 1 ]; then echo 'uninstall done.'; else echo 'install done.'; fi
