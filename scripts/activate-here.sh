#!/usr/bin/env bash
# Activate predict-type + AI only in THIS repo/session.
# Usage:  source /root/predict-type/scripts/activate-here.sh

_PRED_HERE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

export PRED_TYPE_HOME="$_PRED_HERE_ROOT"
export PYTHONPATH="$PRED_TYPE_HOME:${PYTHONPATH:-}"
export PATH="$PRED_TYPE_HOME/bin:$PATH"
export PRED_AI=1

alias pred='pred'
alias p='pred'

_pred_here_loaded=1

if [[ -n "${ZSH_VERSION:-}" ]]; then
    if [[ -r /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh ]]; then
        source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh
        ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=8'
    fi
    if [[ -r /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ]]; then
        source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
    fi
    if command -v fzf >/dev/null 2>&1; then
        source /usr/share/doc/fzf/examples/key-bindings.zsh 2>/dev/null || true
    fi
    if command -v zoxide >/dev/null 2>&1; then
        eval "$(zoxide init zsh)" 2>/dev/null || true
    fi

    pred-ai-complete() {
        local suggestion
        suggestion=$(pred --top --ai "$BUFFER" 2>/dev/null)
        if [[ -n "$suggestion" ]]; then
            BUFFER="$suggestion"
            CURSOR=${#BUFFER}
            zle redisplay
        fi
    }
    zle -N pred-ai-complete
    bindkey '^ ' pred-ai-complete 2>/dev/null || true
fi

if [[ -n "${BASH_VERSION:-}" ]]; then
    if command -v fzf >/dev/null 2>&1 && [[ -r /usr/share/doc/fzf/examples/key-bindings.bash ]]; then
        source /usr/share/doc/fzf/examples/key-bindings.bash
    fi
    if command -v zoxide >/dev/null 2>&1; then
        eval "$(zoxide init bash)" 2>/dev/null || true
    fi
fi

echo "✓ predict-type active (this repo only): pred, p, Ctrl+Space in zsh for AI"