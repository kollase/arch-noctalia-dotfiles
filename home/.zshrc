# Lightweight interactive setup for Foot. No plugin framework or background daemon.
export EDITOR=nvim VISUAL=nvim PAGER=less LESS='-FRX'
typeset -U path PATH
path=("$HOME/.local/bin" $path)
if [[ -z ${SSH_AUTH_SOCK:-} ]]; then
    export SSH_AUTH_SOCK="${XDG_RUNTIME_DIR:-/run/user/$UID}/ssh-agent.socket"
fi

# Private persistent history, shared with other open Zsh terminals.
HISTFILE="${XDG_STATE_HOME:-$HOME/.local/state}/zsh/history"
[[ -d ${HISTFILE:h} ]] || (umask 077; mkdir -p -- "${HISTFILE:h}")
HISTSIZE=20000
SAVEHIST=50000
setopt append_history share_history hist_ignore_dups hist_ignore_space hist_reduce_blanks
setopt interactive_comments auto_cd no_beep

alias ls='ls --color=auto'
alias grep='grep --color=auto'
alias ll='eza -lah --group-directories-first'
alias k=kubectl
alias kctx=kubectx
alias kns=kubens
alias lg=lazygit
alias v=nvim

# Generate kubectl's large completion only after its binary changes.
_zsh_cache="${XDG_CACHE_HOME:-$HOME/.cache}/zsh"
[[ -d $_zsh_cache/completions ]] || (umask 077; mkdir -p -- "$_zsh_cache/completions")
fpath=("$_zsh_cache/completions" $fpath)
if [[ -x /usr/bin/kubectl && /usr/bin/kubectl -nt "$_zsh_cache/completions/_kubectl" ]]; then
    if kubectl completion zsh >| "$_zsh_cache/completions/_kubectl.tmp"; then
        mv -f -- "$_zsh_cache/completions/_kubectl.tmp" "$_zsh_cache/completions/_kubectl"
    else
        rm -f -- "$_zsh_cache/completions/_kubectl.tmp"
    fi
fi
autoload -Uz compinit
compinit -d "$_zsh_cache/zcompdump"
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-z}={A-Z}'
zstyle ':completion:*' group-name ''
zstyle ':completion:*:descriptions' format '%F{blue}%d%f'
zstyle ':completion:*' list-colors ''
compdef k=kubectl

bindkey -e
[[ -z ${terminfo[khome]} ]] || bindkey "${terminfo[khome]}" beginning-of-line
[[ -z ${terminfo[kend]} ]] || bindkey "${terminfo[kend]}" end-of-line
bindkey '^[[1;5D' backward-word
bindkey '^[[1;5C' forward-word
if [[ -o zle ]]; then
    [[ ! -r /usr/share/fzf/completion.zsh ]] || source /usr/share/fzf/completion.zsh
    [[ ! -r /usr/share/fzf/key-bindings.zsh ]] || source /usr/share/fzf/key-bindings.zsh
fi
export FZF_DEFAULT_OPTS='--height=40% --layout=reverse --border=rounded'

# Native prompt. Git branch only; no full worktree scan and no cluster queries.
autoload -Uz vcs_info add-zsh-hook
zstyle ':vcs_info:*' enable git
zstyle ':vcs_info:*' check-for-changes false
zstyle ':vcs_info:git:*' formats ' %F{magenta}(%b)%f'
zstyle ':vcs_info:git:*' actionformats ' %F{magenta}(%b|%a)%f'
add-zsh-hook precmd vcs_info
setopt prompt_subst
PROMPT=$'\n''%B%F{blue}%3~%f%b${vcs_info_msg_0_} %(?.%F{green}.%F{red})❯%f '

ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=8'
ZSH_AUTOSUGGEST_STRATEGY=(history)
ZSH_AUTOSUGGEST_USE_ASYNC=1
[[ ! -r /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh ]] || source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh

# A small local greeting only in top-level Foot shells, never in SSH or tmux.
if [[ -t 1 && $TERM == foot* && -z ${SSH_CONNECTION:-} && -z ${TMUX:-} && -z ${LAPTOP_FOOT_GREETING:-} ]]; then
    export LAPTOP_FOOT_GREETING=1
    print
    fastfetch
fi

# Syntax highlighting must be loaded after the other widgets.
[[ ! -r /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ]] || source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
unset _zsh_cache
