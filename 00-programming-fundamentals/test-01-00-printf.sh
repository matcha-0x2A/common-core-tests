#!/usr/bin/env bash

export CCACHE_DISABLE=1

# Usage:
#   ./test_libftprintf.sh               # tests current directory ($PWD) or libftprintf
#   ./test_libftprintf.sh /path/to/peer # tests specified directory
#   ./test_libftprintf.sh --valgrind    # tests with valgrind

REAL_SCRIPT="$(readlink -f "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "$(dirname "${REAL_SCRIPT}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET=""
VALGRIND_FLAG=""

for arg in "$@"; do
    if [ "$arg" = "--valgrind" ] || [ "$arg" = "-v" ]; then
        VALGRIND_FLAG="valgrind"
    else
        TARGET="$(cd "$arg" 2>/dev/null && pwd || echo "$arg")"
    fi
done

if [ -z "$TARGET" ]; then
    if [ "$PWD" != "$ROOT_DIR" ] && [ "$PWD" != "$SCRIPT_DIR" ] && [ "$PWD" != "${SCRIPT_DIR}/01-00-printf" ] \
       && find "$PWD" -maxdepth 2 -type f -name "*.c" -not -path '*/.*' -print -quit | grep -q .; then
        TARGET="${PWD}"
    elif [ -d "${SCRIPT_DIR}/../../programming-fundamentals/01-00-printf" ]; then
        TARGET="$(cd "${SCRIPT_DIR}/../../programming-fundamentals/01-00-printf" && pwd)"
    elif [ -d "${SCRIPT_DIR}/../../libftprintf" ]; then
        TARGET="$(cd "${SCRIPT_DIR}/../../libftprintf" && pwd)"
    elif [ -d "${SCRIPT_DIR}/../../printf" ]; then
        TARGET="$(cd "${SCRIPT_DIR}/../../printf" && pwd)"
    fi
fi

if [ -z "$TARGET" ] || [ ! -d "$TARGET" ]; then
    echo "❌ Erreur: Répertoire cible introuvable."
    echo "Usage: $0 [/chemin/vers/ft_printf] [--valgrind]"
    exit 1
fi

if ! find "$TARGET" -type f -name "*.c" -not -name "main.c" -not -path '*/.*' -print -quit | grep -q .; then
    echo "❌ Erreur: Aucun fichier .c trouvé dans '$TARGET'."
    exit 1
fi

TESTS_DIR="${SCRIPT_DIR}/01-00-printf"

echo "=== Running ft_printf Tests against: $TARGET ==="
make -C "$TESTS_DIR" PRINTF_DIR="$TARGET" $VALGRIND_FLAG
