import L from 'leaflet'
import { addZoomControl } from './zoomControl'

const outlineStyle = { color: '#ff3b30', weight: 2, fillOpacity: 0.1 }
const selectedStyle = { color: '#ffd60a', weight: 3, fillOpacity: 0.15 }

const toLatLng = ([x, y]) => [y, x]

export function createSiteMap(element, onSelect) {
  const map = L.map(element, {
    crs: L.CRS.Simple,
    minZoom: -3,
    maxZoom: 3,
    zoomSnap: 0.25,
    zoomControl: false,
  })
  addZoomControl(map)
  const outlines = L.layerGroup().addTo(map)
  const polygons = new Map()
  let image = null

  function showArea([left, bottom, right, top], imageUrl) {
    const bounds = [toLatLng([left, bottom]), toLatLng([right, top])]
    image?.remove()
    image = L.imageOverlay(imageUrl, bounds).addTo(map)
    map.fitBounds(bounds)
  }

  function showChanges(changes) {
    outlines.clearLayers()
    polygons.clear()
    for (const change of changes) {
      const rings = change.outline_rd.map((ring) => ring.map(toLatLng))
      const polygon = L.polygon(rings, outlineStyle).on('click', () => onSelect(change.key))
      polygons.set(change.key, polygon.addTo(outlines))
    }
  }

  function selectChange(key) {
    for (const [otherKey, polygon] of polygons) {
      polygon.setStyle(otherKey === key ? selectedStyle : outlineStyle)
    }
    if (polygons.has(key)) {
      map.fitBounds(polygons.get(key).getBounds(), { maxZoom: 1, padding: [80, 80] })
    }
  }

  return {
    showArea,
    showChanges,
    selectChange,
    showImage: (imageUrl) => image?.setUrl(imageUrl),
    toggleOutlines: (isVisible) => (isVisible ? outlines.addTo(map) : outlines.remove()),
    remove: () => map.remove(),
  }
}
