import L from 'leaflet'
import { basemap } from '@/config'
import { addZoomControl } from './zoomControl'

export function createOverviewMap(element, onSelect) {
  const map = L.map(element, { zoomControl: false })
  addZoomControl(map)
  L.tileLayer(basemap.url, { attribution: basemap.attribution }).addTo(map)
  const markers = new Map()

  function showSites(sites) {
    for (const site of sites) {
      const marker = L.circleMarker([site.lat, site.lon], { radius: 7 })
      marker.bindTooltip(site.name).on('click', () => onSelect(site.id))
      markers.set(site.id, marker.addTo(map))
    }
    map.fitBounds(
      sites.map((site) => [site.lat, site.lon]),
      { padding: [20, 20] },
    )
  }

  function highlightSite(siteId) {
    for (const [id, marker] of markers) {
      marker.setStyle({ color: id === siteId ? '#d4380d' : '#1d5fa7' })
    }
  }

  return { showSites, highlightSite, remove: () => map.remove() }
}
