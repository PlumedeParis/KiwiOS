# ~/.bashrc - Kiwi OS
[ -z "$PS1" ] && return
export PATH="$HOME/.local/bin:$PATH"
export EDITOR=nano
HISTCONTROL=ignoredups:erasedups
HISTSIZE=5000
shopt -s histappend checkwinsize
alias ls='ls --color=auto'
alias ll='ls -lh'
alias la='ls -lhA'
alias grep='grep --color=auto'

# Prompt: user@host in muted gray, directory in the accent colour.
# Colours come from the Kiwi design tokens.
[ -r /usr/share/kiwi/theme/tokens.sh ] && . /usr/share/kiwi/theme/tokens.sh
_m="\[\e[38;2;${KIWI_DARK_FG_MUTED:-139;146;156}m\]"
_a="\[\e[38;2;${KIWI_DARK_ACCENT_TEXT:-111;155;255}m\]"
_r="\[\e[0m\]"
PS1="${_m}\u@\h${_r} ${_a}\w${_r} \$ "
unset _m _a _r
