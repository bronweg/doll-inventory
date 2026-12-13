// Fails if the locale files in src/i18n do not have exactly the same keys.
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const dir = fileURLToPath(new URL('../src/i18n/', import.meta.url))
const locales = ['en', 'he', 'ru']

function flatten(obj, prefix = '') {
  return Object.entries(obj).flatMap(([key, value]) =>
    value !== null && typeof value === 'object'
      ? flatten(value, `${prefix}${key}.`)
      : [`${prefix}${key}`],
  )
}

const keys = Object.fromEntries(
  locales.map((l) => [l, new Set(flatten(JSON.parse(readFileSync(`${dir}${l}.json`, 'utf8'))))]),
)
const all = new Set(locales.flatMap((l) => [...keys[l]]))

let failed = false
for (const l of locales) {
  const missing = [...all].filter((k) => !keys[l].has(k))
  if (missing.length) {
    failed = true
    console.error(`${l}.json is missing ${missing.length} key(s): ${missing.join(', ')}`)
  }
}
if (failed) process.exit(1)
console.log(`Locales in sync: ${locales.join(', ')} (${all.size} keys each)`)
