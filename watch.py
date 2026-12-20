#!/usr/bin/env python3
"""Alert when Avengers: Doomsday tickets go on sale at Star Cineplex.
Usage: watch.py [YYYY-MM-DD] [--dry-run]   (--dry-run prints, no alert/state)"""
import datetime, json, pathlib, subprocess, sys, threading, time

API = "https://api.kichole.com"
MOVIE = "644a3bb9-0dca-4b45-87b4-f86c90936dc5"
ORG = "0ab00001-0000-0000-0000-000000000001"
PAGE = "https://starcineplex.com/movies/avengers-doomsday"
FAILS_BEFORE_WARNING = 6  # about an hour
args = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY = "--dry-run" in sys.argv
DATE = args[0] if args else "2026-12-25"
STATE = pathlib.Path(__file__).resolve().parent / "state.json"


def log(msg):
    print(datetime.datetime.now().strftime("%F %T"), msg, flush=True)


def get_all(paths, attempts=8):
    """Fetch paths over ONE connection; the server often drops new connections."""
    err = ""
    for n in range(attempts):
        if n:
            time.sleep(3)
        out = subprocess.run(
            ["/usr/bin/curl", "-fsS", "--fail-early", "--connect-timeout", "6", "-m", "20",
             "-w", "\\n@@END@@\\n"] + [API + p for p in paths],
            capture_output=True, text=True)
        if out.returncode:
            err = out.stderr.strip()
            continue
        try:
            data = [json.loads(x) for x in out.stdout.split("@@END@@")[:-1]]
        except ValueError as e:
            err = f"bad JSON: {e}"
            continue
        if len(data) == len(paths) and all(isinstance(d, list) for d in data):
            return data
        err = "unexpected response"
    raise RuntimeError(f"{attempts} attempts failed, last: {err}")


def push(title, body):
    """iMessage to the address in imessage-to. Returns True if Messages accepted it."""
    script = '''on run argv
tell application "Messages"
set acct to 1st account whose service type = iMessage
send (item 2 of argv) to participant (item 1 of argv) of acct
end tell
end run'''
    if not (STATE.parent / "imessage-to").exists():
        return False
    try:
        to = (STATE.parent / "imessage-to").read_text().strip()
        r = subprocess.run(
            ["/usr/bin/osascript", "-e", script, to, f"{title}\n\n{body}\n\n{PAGE}"],
            capture_output=True, text=True, timeout=120)
    except Exception as e:
        log(f"iMessage failed: {e}")
        return False
    log("iMessage handed to Messages" if r.returncode == 0 else "iMessage failed: " + r.stderr.strip())
    return r.returncode == 0


def alert(title, body):
    """Phone push in parallel with sound, banner, and a window that stays up to 10 minutes."""
    phone = threading.Thread(target=push, args=(title, body))
    phone.start()
    sound = subprocess.Popen(
        ["/bin/sh", "-c", "for i in 1 2 3 4 5; do afplay /System/Library/Sounds/Glass.aiff; done"])
    script = '''on run argv
display notification (item 2 of argv) with title (item 1 of argv)
activate
set r to display dialog (item 2 of argv) with title (item 1 of argv) buttons {"Dismiss", "Open tickets"} default button "Open tickets" giving up after 600
if button returned of r is "Open tickets" then open location (item 3 of argv)
end run'''
    r = subprocess.run(["/usr/bin/osascript", "-e", script, title, body, PAGE],
                       capture_output=True, text=True)
    sound.wait()
    phone.join()
    if r.returncode:
        log("alert window problem: " + r.stderr.strip())


def find_shows():
    venues = [v for v in get_all(["/catalog/api/venues"])[0] if v.get("ownerOrgId") == ORG]
    if not venues:
        raise RuntimeError("no Star Cineplex branches returned")
    # Query per branch: the all-branch query is capped and ignores the date.
    results = get_all([f"/inventory/api/shows?venueId={v['id']}&date={DATE}" for v in venues])
    found = {}
    for v, shows in zip(venues, results):
        for s in shows:
            if (s["movieId"] == MOVIE and s["date"] == DATE
                    and s["status"].lower() == "selling" and s["availableSeats"] > 0):
                found.setdefault(v["name"]["en"], []).append(
                    f"{s['time']} {s['format']} ({s['availableSeats']} seats)")
    return {k: sorted(x) for k, x in found.items()}


def main():
    if datetime.date.today().isoformat() > DATE and not DRY:
        return log("date has passed, nothing to do")
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    state = {"alerted": state.get("alerted", []), "fails": state.get("fails", 0)}
    try:
        shows = find_shows()
    except Exception as e:
        log(f"check failed: {e}")
        if not DRY:
            state["fails"] += 1
            STATE.write_text(json.dumps(state))
            if state["fails"] == FAILS_BEFORE_WARNING:
                alert("Doomsday watcher can't reach Star Cineplex",
                      "Checks keep failing. Please check the site yourself.")
        return
    log(f"{DATE}: " + (json.dumps(shows) if shows else "not on sale yet"))
    if DRY:
        return
    new = [b for b in shows if b not in state["alerted"]]
    state = {"alerted": state["alerted"] + new, "fails": 0}
    STATE.write_text(json.dumps(state))
    if new:
        alert(f"Avengers: Doomsday tickets are out for {DATE}!",
              "\n\n".join(b + "\n" + ", ".join(shows[b]) for b in new))


if __name__ == "__main__":
    main()
