export function formatLabel(value, fallback = '') {
  if (value === null || value === undefined || value === '') {
    return fallback
  }

  const normalized = String(value)
    .replace(/[_-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()

  if (!normalized) {
    return fallback
  }

  return normalized.charAt(0).toUpperCase() + normalized.slice(1)
}
