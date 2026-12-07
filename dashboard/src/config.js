const environment = import.meta.env

export const resultsUrl = environment.VITE_RESULTS_URL ?? '/results'

export const basemap = {
  url:
    environment.VITE_BASEMAP_URL ??
    'https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/standaard/EPSG:3857/{z}/{x}/{y}.png',
  attribution: environment.VITE_BASEMAP_ATTRIBUTION ?? 'Kaartgegevens © Kadaster',
}
