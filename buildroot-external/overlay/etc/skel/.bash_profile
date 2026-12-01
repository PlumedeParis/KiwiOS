# ~/.bash_profile - Kiwi OS
[ -f ~/.bashrc ] && . ~/.bashrc

# Start the graphical desktop automatically on tty1.
if [ "$(tty)" = "/dev/tty1" ] && [ -z "$WAYLAND_DISPLAY" ] && \
   [ ! -e /run/kiwi-nogui ] && [ ! -e /run/kiwi/session-failed ]; then
	exec kiwi-session
fi
