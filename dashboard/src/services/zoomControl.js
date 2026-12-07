import L from 'leaflet'

export function addZoomControl(map) {
  L.control.zoom({ zoomInTitle: 'Inzoomen', zoomOutTitle: 'Uitzoomen' }).addTo(map)
}
