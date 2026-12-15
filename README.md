# Mullaperiyar Dam Level

Hey all! So I've made a single-page site showing the Periyar reservoir level as animated water filling the screen. The scale is 0 to 142 ft, and the 142 ft danger level is the dashed red line. Tick marks on the right edge show 100, 120 and last year's level. The maximum height of the dam is 152 ft.

It also shows inflow and outflow (cusecs), whether the level is rising or falling, storage against full capacity, the level on the same day last year, and when the data was last checked. The page works in English, Tamil and Malayalam, and has a Share button.

## Files

- `index.html` is the whole site (no build step).
- `data.json` holds the latest reading; the page loads it on every visit.
- `scripts/update.py` reads the Periyar row from https://tnagriculture.in/ARS/home/reservoir and rewrites `data.json`.
- `.github/workflows/update.yml` runs that script twice a day on GitHub and commits the result.
- `preview.png` is the picture shown when the link is shared on WhatsApp, Telegram and similar apps.

## Questions?

I don't intend to cause any kind of issues or panic, so incase of any issues, contact me at roshanantony2051@gmail.com
