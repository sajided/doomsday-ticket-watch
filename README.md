# Doomsday ticket watch

Alerts you on your Mac when *Avengers: Doomsday* tickets go on sale at Star Cineplex (Bangladesh). It checks every 10 minutes and alerts once per branch, with showtimes and available seats.

You get a sound, a notification and a pop-up with a link to the ticket page. An iMessage is optional. It does not buy tickets.

## Install

Needs macOS and Python 3 (`xcode-select --install` if you don't have it).

```
git clone https://github.com/sajided/doomsday-ticket-watch.git
cd doomsday-ticket-watch
./install.sh 2026-12-25
```

Use the date you want to go. To also get an iMessage, add your own phone number or Apple ID email:

```
./install.sh 2026-12-25 you@example.com
```

macOS may ask for permission to control Messages the first time it sends one. The address stays on your Mac, in `~/.doomsday-watch/imessage-to`.

To change the date, run `install.sh` again.

## Check now

```
python3 watch.py 2026-12-25 --dry-run
```

This prints the result without sending an alert.

## Good to know

- Checks only run while the Mac is awake and you are logged in. `caffeinate -is` in a terminal keeps it awake while plugged in.
- It stops checking after the date you chose.
- You get a warning if the site can't be reached for about an hour.
- Log: `~/.doomsday-watch/watch.log`

## Uninstall

```
./uninstall.sh
```

Unofficial. Not affiliated with Star Cineplex or Marvel. It reads the API used by the cinema's website, which may change or stop working, so please keep the 10-minute interval.
