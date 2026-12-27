#!/usr/bin/env bash
set -euo pipefail

# Video Edit Lab 1-Line Installer
# Installs skills/ (including the skills/video-edit-lab/SKILL.md router), styles/, and scripts/
# into Claude Code, Cursor, Codex, or a custom directory.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="video-edit-lab"

MODE="install"
TARGETS=()
CUSTOM_DIR=""
USE_ALL=0

usage() {
  cat <<'EOF'
Video Edit Lab Installer

Usage:
  ./install.sh --claude              Install to ~/.claude/skills/video-edit-lab
  ./install.sh --cursor              Install to ~/.cursor/skills/video-edit-lab
  ./install.sh --codex               Install to ~/.codex/skills/video-edit-lab
  ./install.sh --all                 Install to all detected targets (or all three if none exist yet)
  ./install.sh --dir <path>          Install to a custom target directory
  ./install.sh --uninstall [flags]   Remove Video Edit Lab from the selected target(s)
  ./install.sh --help                Show this help message

Examples:
  ./install.sh --claude
  ./install.sh --cursor --codex
  ./install.sh --all
  ./install.sh --dir /tmp/my-skills/video-edit-lab
  ./install.sh --uninstall --claude
EOF
}

if [[ $# -eq 0 ]]; then
  usage
  exit 1
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude)
      TARGETS+=("${HOME}/.claude/skills/${SKILL_NAME}")
      shift
      ;;
    --cursor)
      TARGETS+=("${HOME}/.cursor/skills/${SKILL_NAME}")
      shift
      ;;
    --codex)
      TARGETS+=("${HOME}/.codex/skills/${SKILL_NAME}")
      shift
      ;;
    --all)
      USE_ALL=1
      shift
      ;;
    --dir)
      if [[ $# -lt 2 || -z "$2" ]]; then
        echo "Error: --dir requires a path argument." >&2
        exit 1
      fi
      CUSTOM_DIR="$2"
      TARGETS+=("${CUSTOM_DIR}")
      shift 2
      ;;
    --uninstall)
      MODE="uninstall"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: Unknown option '$1'. Run ./install.sh --help for usage." >&2
      exit 1
      ;;
  esac
done

if [[ "${USE_ALL}" -eq 1 ]]; then
  DETECTED=()
  [[ -d "${HOME}/.claude" ]] && DETECTED+=("${HOME}/.claude/skills/${SKILL_NAME}")
  [[ -d "${HOME}/.cursor" ]] && DETECTED+=("${HOME}/.cursor/skills/${SKILL_NAME}")
  [[ -d "${HOME}/.codex" ]] && DETECTED+=("${HOME}/.codex/skills/${SKILL_NAME}")

  if [[ ${#DETECTED[@]} -eq 0 ]]; then
    TARGETS+=(
      "${HOME}/.claude/skills/${SKILL_NAME}"
      "${HOME}/.cursor/skills/${SKILL_NAME}"
      "${HOME}/.codex/skills/${SKILL_NAME}"
    )
  else
    TARGETS+=("${DETECTED[@]}")
  fi
fi

if [[ ${#TARGETS[@]} -eq 0 ]]; then
  echo "Error: No target specified. Pass --claude, --cursor, --codex, --all, or --dir <path>." >&2
  exit 1
fi

# Deduplicate targets while preserving order
UNIQUE_TARGETS=()
for t in "${TARGETS[@]}"; do
  DUP=0
  for u in "${UNIQUE_TARGETS[@]:-}"; do
    if [[ "$u" == "$t" ]]; then
      DUP=1
      break
    fi
  done
  [[ "$DUP" -eq 0 ]] && UNIQUE_TARGETS+=("$t")
done

verify_repo_sources() {
  for req in "skills/video-edit-lab/SKILL.md" "skills" "styles" "scripts"; do
    if [[ ! -e "${SCRIPT_DIR}/${req}" ]]; then
      echo "Error: Missing required source '${req}' in ${SCRIPT_DIR}" >&2
      exit 1
    fi
  done
}

install_to_target() {
  local dest="$1"
  mkdir -p "${dest}"

  # Clean only Video Edit Lab managed entries inside dest (never touch unrelated parent/sibling files)
  rm -rf "${dest}/SKILL.md" "${dest}/skills" "${dest}/styles" "${dest}/scripts"

  # Install the entry point in the named skill directory. Keep repo discovery nested.
  cp "${SCRIPT_DIR}/skills/video-edit-lab/SKILL.md" "${dest}/SKILL.md"
  cp -R "${SCRIPT_DIR}/skills" "${dest}/skills"
  cp -R "${SCRIPT_DIR}/styles" "${dest}/styles"
  cp -R "${SCRIPT_DIR}/scripts" "${dest}/scripts"

  local skill_count style_count script_count
  skill_count="$(find "${dest}/skills" -mindepth 2 -maxdepth 2 -name "SKILL.md" | wc -l | tr -d ' ')"
  style_count="$(find "${dest}/styles" -mindepth 2 -maxdepth 2 -name "style.json" | wc -l | tr -d ' ')"
  script_count="$(find "${dest}/scripts" -maxdepth 1 -name "*.py" | wc -l | tr -d ' ')"

  echo "[OK] Installed Video Edit Lab -> ${dest}"
  echo "     Loaded: ${skill_count} skills (including the video-edit-lab router), ${style_count} style cards, ${script_count} Python scripts"
}

uninstall_from_target() {
  local dest="$1"
  if [[ ! -d "${dest}" ]]; then
    echo "[SKIP] Not installed at ${dest}"
    return
  fi

  # Safety check: only remove Video Edit Lab managed files, then rmdir if empty
  rm -rf "${dest}/SKILL.md" "${dest}/skills" "${dest}/styles" "${dest}/scripts"
  if [[ -z "$(ls -A "${dest}")" ]]; then
    rmdir "${dest}"
  fi
  echo "[OK] Uninstalled Video Edit Lab from ${dest}"
}

if [[ "${MODE}" == "install" ]]; then
  verify_repo_sources
  for dest in "${UNIQUE_TARGETS[@]}"; do
    install_to_target "${dest}"
  done
  echo ""
  echo "Done. Open your AI assistant and ask for any edit or Style Card by name (e.g. 'tech-hype-montage')."
else
  for dest in "${UNIQUE_TARGETS[@]}"; do
    uninstall_from_target "${dest}"
  done
fi
