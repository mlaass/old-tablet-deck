# old-tablet-deck

Turn an old iPad (even an **iPad 2 on iOS 9**) or an old Android tablet into a touch button deck for your PC.
No app on the tablet: it's one web page written in plain ES5 that old Safari can still run. On the PC, a small
Python script (standard library only) serves the page and runs the command behind each button.

![The deck page on a tablet, connected](screenshot.png)

## Why
Most tablet "stream deck" apps need a recent iOS (Touch Portal and Deckboard need iOS 13, Macro Deck's app needs
iOS 15.6, Elgato's needs iOS 17), and even browser clients usually need ES6. Lots of iPads in drawers are stuck below that:

| iPad | Last iOS |
|---|---|
| iPad 2, iPad (3rd gen), iPad mini (1st gen) | iOS 9.3.5 / 9.3.6 |
| iPad (4th gen) | iOS 10.3.3 |
| iPad Air (1st gen), iPad mini 2, iPad mini 3 | iOS 12.5.7 |
| iPad Air 2, iPad mini 4 | iPadOS 15.8 |

This page uses `XMLHttpRequest`, `var`, float layout and nothing newer, so it is written to run on all of them.
Not yet confirmed on every model: if it works (or doesn't) on yours, open an issue with the model and iOS version.

## Use it
1. On the PC (Windows, macOS or Linux, Python 3.8+):
   ```sh
   python server.py
   ```
   It prints a URL like `http://192.168.1.20:8765/?t=Xk3...`.
2. Open that exact URL in the tablet's browser (same Wi-Fi). In Safari: Share → Add to Home Screen for a full-screen deck.
3. Edit `deck.json` to set your buttons. Each one runs a command, given as a list (no shell):
   ```json
   {"id": "calc", "label": "=", "sub": "Calculator", "cmd": ["calc.exe"]}
   ```
   The example file has Windows commands (Notepad, Calculator, screenshot, lock PC, open a URL).

Options: `--port 9000`, `--config other.json`, `--token fixed-token` (otherwise a new random token each start).
Turn the tablet's Auto-Lock off (or use Guided Access) so the deck stays on.

## Safety
- Only the commands in `deck.json` can run. The tablet sends a button id, never a command.
- Every request needs the token from the printed URL. It is still plain HTTP on your LAN: run it on a home network you trust,
  not on public Wi-Fi, and don't port-forward it.

## Limits
This is the do-it-yourself version: buttons run programs and commands. It doesn't do mic mute with a live state light,
per-app volume sliders or OBS scenes out of the box. Those are what **[DrawerDeck](https://drawerdeck.netlify.app/?utm_source=github-own&utm_medium=content&utm_campaign=021-drawerdeck-windows-waitlist)**
is building as a Windows app for old tablets (free, with a $5 one-time Pro planned). There's a beta list on the site, and a guide to
[which old iPad runs which deck app](https://drawerdeck.netlify.app/old-ipad-control-deck-windows.html?utm_source=github-own&utm_medium=content&utm_campaign=021-drawerdeck-windows-waitlist).

## Licence
MIT. Made by Top Focus LLC.
