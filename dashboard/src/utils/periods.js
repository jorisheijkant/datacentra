export function listPeriods(site) {
  return Object.entries(site.changes).map(([label, totals]) => {
    const [from, to] = label.split('-').map(Number)
    return { label, from, to, ...totals }
  })
}

export function findLongestPeriod(periods) {
  return periods.reduce((longest, period) =>
    period.to - period.from > longest.to - longest.from ? period : longest,
  )
}

export function filterChanges(changes, period) {
  return changes
    .filter((change) => change.from === period.from && change.to === period.to)
    .sort((first, second) => second.area_m2 - first.area_m2)
}

export const formatArea = (squareMetres) => `${squareMetres.toLocaleString('nl-NL')} m²`
