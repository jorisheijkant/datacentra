import { resultsUrl } from '@/config'

async function fetchJson(path) {
  const response = await fetch(`${resultsUrl}/${path}`)
  const isHtml = response.headers.get('content-type')?.includes('text/html')
  if (response.ok && !isHtml) {
    return response.json()
  }
  throw new Error(
    `Geen resultaten op ${resultsUrl}/${path}. Draai eerst de analyse en start met "yarn dev".`,
  )
}

export async function fetchSites() {
  const summary = await fetchJson('summary.json')
  return Object.entries(summary)
    .map(([id, site]) => ({ id, ...site }))
    .sort((first, second) => Number(first.id) - Number(second.id))
}

export async function fetchChanges(siteId) {
  const collection = await fetchJson(`${siteId}/changes.geojson`)
  return collection.features.map((feature, index) => ({ key: index, ...feature.properties }))
}

export function buildImageUrl(siteId, year) {
  return `${resultsUrl}/${siteId}/${year}.jpg`
}
