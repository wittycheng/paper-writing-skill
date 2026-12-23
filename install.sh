#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="paper-writing"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="${SCRIPT_DIR}/.agents/skills/${SKILL_NAME}"

AGY_DIR="${HOME}/.gemini/config/skills"
CODEX_DIR="${HOME}/.codex/skills"

INSTALL_AGY=1
INSTALL_CODEX=1
PROJECT_DIR=""
UNINSTALL=0
DRY_RUN=0
FORCE=0

usage() {
  cat <<EOF
Usage: ./install.sh [options]

Symlink the '${SKILL_NAME}' skill from this repository into Antigravity (agy)
and OpenAI Codex (codex), or into a specific paper project's .agents/skills/.

Options:
  --agy-only         Install/uninstall for Antigravity (~/.gemini/config/skills) only
  --codex-only       Install/uninstall for Codex (~/.codex/skills) only
  --project <dir>    Install/uninstall into <dir>/.agents/skills instead of global dirs
  --uninstall        Remove symlinks that point to this repository
  --dry-run          Show actions without modifying the filesystem
  --force            Replace an existing conflicting file/symlink/directory
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --agy-only)
      INSTALL_AGY=1
      INSTALL_CODEX=0
      shift
      ;;
    --codex-only)
      INSTALL_AGY=0
      INSTALL_CODEX=1
      shift
      ;;
    --project)
      if [[ $# -lt 2 ]]; then
        echo "Error: --project requires a directory argument." >&2
        exit 2
      fi
      PROJECT_DIR="$2"
      INSTALL_AGY=0
      INSTALL_CODEX=0
      shift 2
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown option '$1'" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ ! -f "${SKILL_SRC}/SKILL.md" ]]; then
  echo "Error: skill source not found at ${SKILL_SRC}/SKILL.md" >&2
  exit 1
fi

run_cmd() {
  if [[ "${DRY_RUN}" -eq 1 ]]; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

install_target() {
  local label="$1"
  local parent_dir="$2"
  local dest="${parent_dir}/${SKILL_NAME}"

  if [[ "${UNINSTALL}" -eq 1 ]]; then
    if [[ -L "${dest}" ]]; then
      local current_target
      current_target="$(readlink "${dest}")"
      if [[ "${current_target}" == "${SKILL_SRC}" ]]; then
        echo "Removing ${label} symlink: ${dest}"
        run_cmd rm "${dest}"
      else
        echo "Skipping ${label}: ${dest} points elsewhere (${current_target})"
      fi
    elif [[ -e "${dest}" ]]; then
      echo "Skipping ${label}: ${dest} is not a symlink managed by this repo"
    else
      echo "Already absent (${label}): ${dest}"
    fi
    return
  fi

  if [[ -L "${dest}" ]]; then
    local current_target
    current_target="$(readlink "${dest}")"
    if [[ "${current_target}" == "${SKILL_SRC}" ]]; then
      echo "Already linked (${label}): ${dest} -> ${SKILL_SRC}"
      return
    fi
    if [[ "${FORCE}" -eq 1 ]]; then
      echo "Replacing symlink (${label}): ${dest}"
      run_cmd rm "${dest}"
    else
      echo "Conflict (${label}): ${dest} already points to ${current_target}. Re-run with --force to replace." >&2
      exit 1
    fi
  elif [[ -e "${dest}" ]]; then
    if [[ "${FORCE}" -eq 1 ]]; then
      echo "Replacing existing path (${label}): ${dest}"
      run_cmd rm -rf "${dest}"
    else
      echo "Conflict (${label}): ${dest} already exists and is not a symlink. Re-run with --force to replace." >&2
      exit 1
    fi
  fi

  run_cmd mkdir -p "${parent_dir}"
  echo "Linking (${label}): ${dest} -> ${SKILL_SRC}"
  run_cmd ln -s "${SKILL_SRC}" "${dest}"
}

if [[ -n "${PROJECT_DIR}" ]]; then
  ABS_PROJECT="$(cd "${PROJECT_DIR}" && pwd)"
  install_target "project" "${ABS_PROJECT}/.agents/skills"
else
  if [[ "${INSTALL_AGY}" -eq 1 ]]; then
    install_target "Antigravity (agy)" "${AGY_DIR}"
  fi
  if [[ "${INSTALL_CODEX}" -eq 1 ]]; then
    install_target "Codex (codex)" "${CODEX_DIR}"
  fi
fi
