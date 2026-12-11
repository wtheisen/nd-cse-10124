# CSE 10124 - Building ChatGPT

Course website for CSE 10124 at Notre Dame for Fall 2026.

## Development

```bash
npm install       # Install dependencies
npm run serve     # Dev server with live reload
npm run build     # Build to docs/
```

## Deployment

Push to `main` triggers GitHub Actions to build and deploy to GitHub Pages.

**Sheet edits publish themselves.** Every 10 minutes the workflow fetches the published sheets and the lecture-image manifest (from `wtheisen/nd-cse-10124-lectures`) and fingerprints them; if they differ from what was last deployed, it rebuilds and deploys, otherwise it stops after a few seconds. Expect a sheet edit or a new slide render on the site within about 10-15 minutes. Nothing needs installing and no token is involved. The Apps Script in `apps-script/` still works as an immediate publish, but the site no longer depends on it.

## Themed notebook previews

Notebook previews are exported with `nbconvert`, then post-processed into light
and dark variants that use the same Bluegold and Gruvbox stylesheets as the
course website. From this directory, regenerate Lab 01 with:

```bash
python3 scripts/render_notebook_preview.py \
  "../Assignments/Labs/lab01_fa26.ipynb" \
  --output-base static/labs/lab01/lab01 \
  --css-dir static/css
```

The lab page selects `lab01-light.html` or `lab01-dark.html` when the site theme
changes. Commit both generated files whenever the source notebook changes.
