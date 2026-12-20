#!/bin/bash
launchctl bootout "gui/$(id -u)/local.doomsday-watch" 2>/dev/null
rm -f "$HOME/Library/LaunchAgents/local.doomsday-watch.plist"
rm -rf "$HOME/.doomsday-watch"
echo "Removed."
