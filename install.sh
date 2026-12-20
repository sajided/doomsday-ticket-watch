#!/bin/bash
# Usage: ./install.sh [YYYY-MM-DD] [iMessage phone or email]
set -euo pipefail
DATE="${1:-2026-12-25}"
TO="${2:-}"
[[ "$DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "Date must be YYYY-MM-DD"; exit 1; }
PY="$(command -v python3)" || { echo "python3 not found. Run: xcode-select --install"; exit 1; }
LABEL=local.doomsday-watch
DIR="$HOME/.doomsday-watch"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"

mkdir -p "$DIR" "$HOME/Library/LaunchAgents"
cp "$(cd "$(dirname "$0")" && pwd)/watch.py" "$DIR/watch.py"
rm -f "$DIR/state.json"  # forget alerts already sent, e.g. for another date
if [ -n "$TO" ]; then
  (umask 077; printf '%s\n' "$TO" > "$DIR/imessage-to")
fi

rm -f "$PLIST"
plutil -create xml1 "$PLIST"
plutil -insert Label -string "$LABEL" "$PLIST"
plutil -insert ProgramArguments -json '[]' "$PLIST"
plutil -insert ProgramArguments.0 -string "$PY" "$PLIST"
plutil -insert ProgramArguments.1 -string "$DIR/watch.py" "$PLIST"
plutil -insert ProgramArguments.2 -string "$DATE" "$PLIST"
plutil -insert RunAtLoad -bool true "$PLIST"
plutil -insert StartInterval -integer 600 "$PLIST"
plutil -insert StandardOutPath -string "$DIR/watch.log" "$PLIST"
plutil -insert StandardErrorPath -string "$DIR/watch.log" "$PLIST"

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && sleep 2 || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Watching for $DATE tickets every 10 minutes. Log: $DIR/watch.log"
