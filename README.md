# Mullaperiyar Dam Level

A single-page site showing the Periyar reservoir level as animated water filling the screen. The scale is 0 to 142 ft, and the 142 ft danger level is the dashed red line.

## Files

- `index.html` is the whole site (no build step).
- `data.json` holds the latest reading; the page loads it on every visit.
- `scripts/update.py` reads the Periyar row from https://tnagriculture.in/ARS/home/reservoir and rewrites `data.json`.
- `.github/workflows/update.yml` runs that script twice a day on GitHub and commits the result.

## Put it online (free)

1. Create a GitHub repository and push these files to it.
2. Settings > Pages > deploy from the `main` branch, root folder.
3. Actions tab > "Update dam level" > Run workflow once, to confirm it can reach the source site.

After that it refreshes itself every day.
