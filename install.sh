#!/usr/bin/env bash
# Cross-platform installer for ASCII Samurai (Linux & macOS)
set -euo pipefail

REPO_URL="${ASCIISAMURAI_REPO:-https://github.com/akash0-real/ascii-samurai.git}"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 (>= 3.8) is required to run asciisamurai." >&2
    exit 1
fi

# Choose install prefix: /usr/local when root, otherwise ~/.local
if [ "${EUID:-$(id -u)}" -eq 0 ]; then
    PREFIX="${PREFIX:-/usr/local}"
else
    PREFIX="${PREFIX:-$HOME/.local}"
fi

# If running from inside the cloned repo, install directly; otherwise clone to a temp dir
if [ -f "./Makefile" ] && [ -d "./src/asciisamurai" ]; then
    SRC_DIR="."
    CLEANUP=""
else
    TMP_DIR="$(mktemp -d)"
    CLEANUP="$TMP_DIR"
    trap 'rm -rf "$CLEANUP"' EXIT
    echo "Cloning ascii-samurai..."
    git clone --depth 1 "$REPO_URL" "$TMP_DIR/ascii-samurai"
    SRC_DIR="$TMP_DIR/ascii-samurai"
fi

BINDIR="$PREFIX/bin"
LIBDIR="$PREFIX/lib/asciisamurai"

mkdir -p "$BINDIR" "$LIBDIR/asciisamurai"
cp "$SRC_DIR"/src/asciisamurai/*.py "$LIBDIR/asciisamurai/"

cat > "$BINDIR/asciisamurai" <<EOF
#!/usr/bin/env python3
import sys
sys.path.insert(0, "$LIBDIR")
from asciisamurai.cli import main
sys.exit(main())
EOF
chmod 755 "$BINDIR/asciisamurai"

echo "Successfully installed asciisamurai to $BINDIR/asciisamurai"

case ":$PATH:" in
    *":$BINDIR:"*)
        echo "Run 'asciisamurai' to start the duel!"
        ;;
    *)
        echo ""
        echo "Note: $BINDIR is not in your PATH. Add this to your ~/.bashrc or ~/.zshrc:"
        echo "  export PATH=\"$BINDIR:\$PATH\""
        ;;
esac
