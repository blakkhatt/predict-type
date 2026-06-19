#!/usr/bin/env bash
#
# install.sh - Install pred / predict-type + shell integrations
#
# Usage:
#   curl -fsSL ... | bash
#   or
#   ./scripts/install.sh [--user|--system]
#
# Features:
#   - Installs the Python CLI to ~/.local/bin (or /usr/local/bin)
#   - Creates symlinks for both "pred" and "predict-type"
#   - Updates .bashrc and .zshrc with aliases + fzf/zoxide hints
#   - Optional system package suggestions (fzf, zoxide)
#   - Safe: never overwrites without backup
#

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_SCRIPT_DIR="$REPO_ROOT/bin"

INSTALL_MODE="${1:-user}"   # user | system
DEST_DIR=""
RC_FILES=()

if [[ "$INSTALL_MODE" == "system" ]]; then
    DEST_DIR="/usr/local/bin"
    echo "Installing system-wide to $DEST_DIR (requires sudo)..."
else
    DEST_DIR="${HOME}/.local/bin"
    mkdir -p "$DEST_DIR"
    echo "Installing for current user to $DEST_DIR..."
fi

# --- Install the Python scripts ---
echo "→ Copying CLI scripts..."

for name in pred predict-type; do
    src="$PYTHON_SCRIPT_DIR/$name"
    dst="$DEST_DIR/$name"

    if [[ -f "$dst" && ! "$dst" -ef "$src" ]]; then
        backup="${dst}.bak.$(date +%s)"
        cp "$dst" "$backup"
        echo "   Backed up existing $name to $backup"
    fi

    cp "$src" "$dst"
    chmod +x "$dst"
    echo "   Installed $dst"
done

# Ensure DEST_DIR is in PATH for the current session (user mode)
if [[ "$INSTALL_MODE" != "system" ]]; then
    case ":$PATH:" in
        *":$DEST_DIR:"*) ;;
        *) export PATH="$DEST_DIR:$PATH" ;;
    esac
fi

# --- Detect shells and prepare RC updates ---
if [[ -n "${BASH_VERSION:-}" ]]; then
    RC_FILES+=("$HOME/.bashrc")
fi
if [[ -n "${ZSH_VERSION:-}" || -f "$HOME/.zshrc" ]]; then
    RC_FILES+=("$HOME/.zshrc")
fi

[[ ${#RC_FILES[@]} -eq 0 ]] && RC_FILES=("$HOME/.bashrc" "$HOME/.zshrc")

add_to_rc() {
    local rc="$1"
    local marker="# >>> pred (predict-type) >>>"
    local end_marker="# <<< pred (predict-type) <<<"

    # Create file if it doesn't exist
    touch "$rc"

    if grep -q "$marker" "$rc" 2>/dev/null; then
        echo "   $rc already has pred config (skipping)"
        return
    fi

    cat >> "$rc" << EOF

$marker
export PATH="\$HOME/.local/bin:\$PATH"

# pred - fast command predictor
alias pred='pred'
alias p='pred'

# fzf fuzzy history search (Ctrl-R) + file search (Ctrl-T)
if command -v fzf >/dev/null 2>&1; then
    if [[ -r /usr/share/doc/fzf/examples/key-bindings.bash ]]; then
        source /usr/share/doc/fzf/examples/key-bindings.bash
    fi
    if [[ -r /usr/share/doc/fzf/examples/key-bindings.zsh ]]; then
        source /usr/share/doc/fzf/examples/key-bindings.zsh 2>/dev/null || true
    fi
fi

# zoxide - smart cd (z <partial>)
if command -v zoxide >/dev/null 2>&1; then
    eval "\$(zoxide init \$(basename "\$SHELL" 2>/dev/null || echo bash))" 2>/dev/null || true
fi

# Optional: nice defaults
export FZF_DEFAULT_OPTS="--height 40% --layout=reverse --border --info=inline"
$end_marker
EOF

    echo "   Updated $rc"
}

echo
echo "→ Configuring shell integrations..."
for rc in "${RC_FILES[@]}"; do
    add_to_rc "$rc"
done

# --- Optional: helpful system packages notice ---
echo
if ! command -v fzf >/dev/null 2>&1 || ! command -v zoxide >/dev/null 2>&1; then
    echo "Recommended (big productivity boost):"
    echo "  sudo apt update && sudo apt install -y fzf zoxide"
    echo "  # or on macOS: brew install fzf zoxide"
fi

echo
echo "✅ Installation complete!"
echo
echo "Restart your shell or run:"
echo "  source ~/.bashrc     # (or ~/.zshrc)"
echo
echo "Then try:"
echo "  pred"
echo "  pred 'git co'"
echo "  p 'apt ins'"
echo
echo "For the best experience also install zsh + autosuggestions:"
echo "  sudo apt install -y zsh zsh-autosuggestions zsh-syntax-highlighting"
echo "  zsh"
echo
echo "Full docs: https://github.com/YOUR_USERNAME/predict-type"
