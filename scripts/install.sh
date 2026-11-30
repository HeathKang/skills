#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_SRC_DIR="${REPO_ROOT}/skills"

MODE="install"
TARGET="antigravity"
SPECIFIC_SKILLS=()

usage() {
  cat <<'EOF'
Usage:
  ./scripts/install.sh [OPTIONS] [SKILL_NAME...]

Options:
  --target <name>   Target tool: antigravity (default), codex, claude, all
  --status          Show symlink installation status
  --uninstall       Remove installed skill symlinks
  -h, --help        Show this help message

Examples:
  ./scripts/install.sh
  ./scripts/install.sh --target codex kickoff
  ./scripts/install.sh --target all
  ./scripts/install.sh --status --target all
  ./scripts/install.sh --uninstall --target codex kickoff
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      if [[ $# -lt 2 ]]; then
        echo "Error: --target requires a value (antigravity|codex|claude|all)" >&2
        exit 1
      fi
      TARGET="$2"
      shift 2
      ;;
    --status)
      MODE="status"
      shift
      ;;
    --uninstall)
      MODE="uninstall"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "Error: Unknown option '$1'" >&2
      usage >&2
      exit 1
      ;;
    *)
      SPECIFIC_SKILLS+=("$1")
      shift
      ;;
  esac
done

resolve_targets() {
  case "$TARGET" in
    antigravity)
      echo "antigravity:${HOME}/.gemini/config/skills"
      ;;
    codex)
      echo "codex:${HOME}/.codex/skills"
      ;;
    claude)
      echo "claude:${HOME}/.claude/skills"
      ;;
    all)
      echo "antigravity:${HOME}/.gemini/config/skills"
      echo "codex:${HOME}/.codex/skills"
      echo "claude:${HOME}/.claude/skills"
      ;;
    *)
      echo "Error: Unsupported target '${TARGET}'. Use antigravity, codex, claude, or all." >&2
      exit 1
      ;;
  esac
}

discover_skills() {
  if [[ ${#SPECIFIC_SKILLS[@]} -gt 0 ]]; then
    for name in "${SPECIFIC_SKILLS[@]}"; do
      if [[ ! -f "${SKILLS_SRC_DIR}/${name}/SKILL.md" ]]; then
        echo "Error: Skill '${name}' not found at ${SKILLS_SRC_DIR}/${name}/SKILL.md" >&2
        exit 1
      fi
      echo "$name"
    done
  else
    for dir in "${SKILLS_SRC_DIR}"/*/; do
      [[ -d "$dir" ]] || continue
      if [[ -f "${dir}SKILL.md" ]]; then
        basename "$dir"
      fi
    done
  fi
}

mapfile -t TARGET_ENTRIES < <(resolve_targets)
mapfile -t SKILLS < <(discover_skills)

if [[ ${#SKILLS[@]} -eq 0 ]]; then
  echo "No skills found under ${SKILLS_SRC_DIR}"
  exit 0
fi

for entry in "${TARGET_ENTRIES[@]}"; do
  tool_name="${entry%%:*}"
  dest_root="${entry#*:}"
  echo "=== ${tool_name} (${dest_root}) ==="

  for skill in "${SKILLS[@]}"; do
    src="${SKILLS_SRC_DIR}/${skill}"
    dest="${dest_root}/${skill}"

    case "$MODE" in
      install)
        mkdir -p "$dest_root"
        if [[ -L "$dest" ]]; then
          current="$(readlink -f "$dest" || true)"
          if [[ "$current" == "$src" ]]; then
            echo "  [ok] ${skill} (already linked)"
          else
            ln -sfn "$src" "$dest"
            echo "  [updated] ${skill} -> ${src}"
          fi
        elif [[ -e "$dest" ]]; then
          echo "  [skip] ${skill}: ${dest} already exists and is not a symlink" >&2
        else
          ln -s "$src" "$dest"
          echo "  [linked] ${skill} -> ${src}"
        fi
        ;;
      uninstall)
        if [[ -L "$dest" ]]; then
          rm "$dest"
          echo "  [removed] ${skill}"
        elif [[ -e "$dest" ]]; then
          echo "  [skip] ${skill}: ${dest} is not a symlink; not removing" >&2
        else
          echo "  [absent] ${skill}"
        fi
        ;;
      status)
        if [[ -L "$dest" ]]; then
          current="$(readlink -f "$dest" || true)"
          if [[ "$current" == "$src" ]]; then
            echo "  [installed] ${skill} -> ${src}"
          else
            echo "  [conflict] ${skill} -> ${current} (expected ${src})"
          fi
        elif [[ -e "$dest" ]]; then
          echo "  [local-dir] ${skill} (${dest} exists and is not a symlink)"
        else
          echo "  [not-installed] ${skill}"
        fi
        ;;
    esac
  done
done
