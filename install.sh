#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
COMMAND_NAME="mdv"

echo "Installing Markdown CLI Viewer..."

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# Install the package
echo "Installing dependencies..."
"$VENV_DIR/bin/pip" install -q -e "$SCRIPT_DIR"

# Create the wrapper script content
WRAPPER="#!/bin/bash
\"$VENV_DIR/bin/md-viewer\" \"\$@\""

# Try /usr/local/bin first (requires sudo), fall back to ~/.local/bin
if [ -w /usr/local/bin ]; then
    TARGET="/usr/local/bin/$COMMAND_NAME"
    echo "$WRAPPER" > "$TARGET"
    chmod +x "$TARGET"
    echo "Installed $COMMAND_NAME to $TARGET"
else
    TARGET="$HOME/.local/bin/$COMMAND_NAME"
    mkdir -p "$HOME/.local/bin"
    echo "$WRAPPER" > "$TARGET"
    chmod +x "$TARGET"
    echo "Installed $COMMAND_NAME to $TARGET"

    # Check if ~/.local/bin is on PATH
    if ! echo "$PATH" | tr ':' '\n' | grep -q "$HOME/.local/bin"; then
        SHELL_RC=""
        case "$SHELL" in
            */zsh)  SHELL_RC="$HOME/.zshrc" ;;
            */bash) SHELL_RC="$HOME/.bashrc" ;;
        esac

        if [ -n "$SHELL_RC" ]; then
            if ! grep -q '.local/bin' "$SHELL_RC" 2>/dev/null; then
                echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$SHELL_RC"
                echo "Added ~/.local/bin to PATH in $SHELL_RC"
            fi
        fi

        echo "Run 'source $SHELL_RC' or open a new terminal to use $COMMAND_NAME"
    fi
fi

echo "Done! Try: $COMMAND_NAME README.md"
