# Dashboard

Local research tool to check the detected changes against the satellite images.

## Running

Run the analysis in `../scripts` first, then:

```sh
yarn install
yarn dev
```

`yarn dev` links `../scripts/data/output` to `public/results`. Settings are in `.env.example`.

## Structure

- `src/services/resultsSource.js`: the only place that knows where results come from.
- `src/services/overviewMap.js`, `siteMap.js`: the only places that use Leaflet.
- `src/utils/imageQuality.js`: when an image gets a warning.

The site view is drawn in RD New metres, the grid of the images, so outlines line up exactly.

`src/components/InfoText.vue` explains the method to users. It repeats settings from `../scripts/variables/config.py`, so update both together.

## Before publishing

`yarn build` copies the linked satellite images into `dist/`. Check the Satellietdataportaal licence terms before sharing that folder.
