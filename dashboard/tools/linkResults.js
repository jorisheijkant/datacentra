import { existsSync, symlinkSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const results = fileURLToPath(new URL('../../scripts/data/output', import.meta.url))
const link = fileURLToPath(new URL('../public/results', import.meta.url))

if (!existsSync(link)) {
  symlinkSync(results, link, 'junction')
}
