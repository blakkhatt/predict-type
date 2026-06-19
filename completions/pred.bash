# bash completion for pred / predict-type
# Source this or put in /etc/bash_completion.d/

_pred_complete() {
    local cur prev words cword
    _init_completion || return

    # If we have history loaded, we can offer completions from it.
    # For speed we just complete from recent commands that start with current word.
    local hist=${HISTFILE:-$HOME/.bash_history}

    # Simple: suggest commands from history that match current prefix
    COMPREPLY=($(compgen -W "$(tail -5000 "$hist" 2>/dev/null | \
        grep -v '^#' | grep -v '^ ' | cut -d' ' -f1 | sort -u | tr '\n' ' ')" -- "$cur"))

    # Also offer files for certain subcommands (nice to have)
    if [[ "$prev" == ">" || "$prev" == ">>" || "$cur" == "~" ]]; then
        COMPREPLY+=($(compgen -f -- "$cur"))
    fi
}

complete -F _pred_complete pred predict-type
