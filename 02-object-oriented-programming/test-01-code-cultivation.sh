#!/usr/bin/env bash
# ==============================================================================
# Runner for 02-object-oriented-programming / 01-code-cultivation (Flake8 + Mypy)
# Usage:
#   ./test-01-code-cultivation.sh [/path/to/01-code-cultivation] [--strict]
# ==============================================================================
set -e

REAL_SCRIPT="$(readlink -f "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "$(dirname "${REAL_SCRIPT}")" && pwd)"
SUBJECT="01-code-cultivation"
TARGET=""
STRICT=0

for arg in "$@"; do
    case "$arg" in
        --strict)
            STRICT=1
            ;;
        *)
            if [ -d "$arg" ]; then
                TARGET="$(cd "$arg" 2>/dev/null && pwd || echo "$arg")"
            fi
            ;;
    esac
done

if [ -z "$TARGET" ]; then
    if [ -f "${PWD}/dist.files" ]; then
        TARGET="${PWD}"
    elif [ -d "${SCRIPT_DIR}/../../object-oriented-programming/${SUBJECT}" ]; then
        TARGET="$(cd "${SCRIPT_DIR}/../../object-oriented-programming/${SUBJECT}" && pwd)"
    fi
fi

if [ -z "$TARGET" ] || [ ! -d "$TARGET" ]; then
    echo "❌ Erreur: Répertoire cible pour ${SUBJECT} introuvable."
    echo "Usage: $0 [/chemin/vers/${SUBJECT}] [--strict]"
    exit 1
fi

echo "================================================="
echo "  CHECK SUITE: ${SUBJECT}"
echo "  Target: ${TARGET}"
echo "================================================="

echo ""
echo "--- 🔍 Étape 1 : Vérification Flake8 ---"
FLAKE8_BIN=$(command -v flake8 || echo "${HOME}/.local/bin/flake8")
if [ -x "${FLAKE8_BIN}" ] || command -v "${FLAKE8_BIN}" &>/dev/null; then
    "${FLAKE8_BIN}" --count --show-source --statistics "${TARGET}"
    echo "✅ Flake8: 100% Conforme (0 erreur)"
else
    echo "⚠️ Flake8 non trouvé, étape ignorée."
fi

echo ""
echo "--- 🔎 Étape 2 : Vérification Mypy ($( [ "$STRICT" -eq 1 ] && echo 'strict' || echo 'standard' )) ---"
MYPY_BIN=$(command -v mypy || echo "${HOME}/.local/bin/mypy")
if [ -x "${MYPY_BIN}" ] || command -v "${MYPY_BIN}" &>/dev/null; then
    MYPY_ARGS=("--cache-dir=/tmp/.mypy_cache")
    if [ "$STRICT" -eq 1 ]; then
        MYPY_ARGS+=("--strict")
    fi
    "${MYPY_BIN}" "${MYPY_ARGS[@]}" "${TARGET}"
    echo "✅ Mypy: 100% Conforme (0 erreur)"
else
    echo "⚠️ Mypy non trouvé, étape ignorée."
fi

echo ""
echo "================================================="
echo "✅ VALIDATION FLAKE8 + MYPY POUR ${SUBJECT} RÉUSSIE !"
echo "================================================="
