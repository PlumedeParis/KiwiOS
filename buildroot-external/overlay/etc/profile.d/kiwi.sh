# Kiwi OS shell defaults
export PAGER=less
[ -r /etc/kiwi/boot.conf ] && . /etc/kiwi/boot.conf && export LANG="${LANG:-$KIWI_LANG}"
