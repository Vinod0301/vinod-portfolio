import fallback from './data/portfolio.json'

const stringList = value => Array.isArray(value) && value.every(item => typeof item === 'string')
const objectList = (value, keys) => Array.isArray(value) && value.every(item => item && keys.every(key => typeof item[key] === 'string'))

export function isPortfolio(value) {
  const p = value?.profile
  return Boolean(p?.name && p.email && stringList(p.about) &&
    stringList(p.availability) && stringList(p.roles) &&
    (!p.highlights || objectList(p.highlights, ['title', 'text'])) &&
    Array.isArray(value.projects) && value.projects.every(project =>
      project?.title && stringList(project.bullets) && stringList(project.stack) &&
      stringList(project.diagram) && objectList(project.stats, ['value','label']) &&
      objectList(project.case_study, ['title','text'])) &&
    Array.isArray(value.skills) && value.skills.every(skill => skill?.title && stringList(skill.items)) &&
    Array.isArray(value.education) && value.education.every(school => school?.degree))
}

// Same-origin by default for the full-stack deployment; an explicit API origin
// supports a separately hosted static frontend.
export async function fetchPortfolio({ signal, baseUrl = import.meta.env?.VITE_API_BASE_URL || window.location.origin } = {}) {
  const url = new URL('/api/portfolio/', baseUrl)
  if (!['http:', 'https:'].includes(url.protocol)) throw new Error('Invalid API origin')
  const response = await fetch(url, { signal, cache: 'no-store', headers: { Accept: 'application/json' } })
  if (!response.ok) throw new Error('Unable to load portfolio: ' + response.status)
  const result = await response.json()
  if (!isPortfolio(result)) throw new Error('Invalid portfolio data')
  return {
    ...result,
    profile: { highlights: fallback.profile.highlights, ...result.profile },
    site: { ...fallback.site, ...result.site },
  }
}
export { fallback }
