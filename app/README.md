# Mahjong Match

A relaxed, tray-style mahjong tile-matching game for phones. Plain HTML, CSS and JS, with no build step and no dependencies. It works offline as a PWA.

- Play: https://dustycharlss.github.io/mahjong-match/preview/v1/
- Source: app/ (engine in app/js/engine.js; tests in app/tests/)
- Tests: cd app && node --test tests/*.test.mjs (set SEEDS=200 for a bigger sweep)
- Build a preview: node app/tools/build.mjs . preview/v1

No ads, no purchases, no accounts, no tracking. Progress is saved in the browser (localStorage).

## Art modes
- Default: original placeholder faces (app/art/faces/*.svg, manifest app/art/faces.json).
- ?art=squid : Squid's candidate art set, copied unchanged into preview/v1/art/squid/ (not yet approved by Dustin). To make it the default later, flip ART_MODE in app/js/app.js and copy art/squid into app/art/.
