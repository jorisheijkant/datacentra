const maxCloudPercent = 10
const maxViewingAngle = 20
const growingMonths = [4, 5, 6, 7, 8, 9]

const checks = [
  {
    isFailing: (image) => image.cloud_scene_pct > maxCloudPercent,
    describe: (image) => `${Math.round(image.cloud_scene_pct)}% bewolking in de opname`,
  },
  {
    isFailing: (image) => image.offnadir_deg > maxViewingAngle,
    describe: (image) => `schuine kijkhoek (${Math.round(image.offnadir_deg)}°)`,
  },
  {
    isFailing: (image) => !growingMonths.includes(Number(image.date.slice(5, 7))),
    describe: () => 'herfst- of winterbeeld',
  },
]

export function listWarnings(image) {
  return checks.filter((check) => check.isFailing(image)).map((check) => check.describe(image))
}
