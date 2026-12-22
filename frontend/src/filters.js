export const emptyFilters = { type: 'all', attendance: 'all', location: '', deadline: 'all' }

export function matchesFilters(item, filters, now = new Date()) {
  if (filters.type !== 'all' && (item.opportunity_type || 'unknown') !== filters.type) return false
  if (filters.attendance !== 'all' && (item.attendance_mode || 'unknown') !== filters.attendance) return false
  if (filters.location.trim() && !(item.location || '').toLowerCase().includes(filters.location.trim().toLowerCase())) return false
  if (filters.deadline === 'all') return true
  if (filters.deadline === 'unknown') return !item.deadline
  if (!item.deadline || !/^\d{4}-\d{2}-\d{2}$/.test(item.deadline)) return false
  const today = now.toISOString().slice(0, 10)
  if (item.deadline < today) return false
  const days = filters.deadline === '7' ? 7 : filters.deadline === '30' ? 30 : null
  if (days === null) return true
  const end = new Date(now)
  end.setUTCDate(end.getUTCDate() + days - 1)
  return item.deadline <= end.toISOString().slice(0, 10)
}

export function activeFilterCount(filters) {
  return Number(filters.type !== 'all') + Number(filters.attendance !== 'all') +
    Number(Boolean(filters.location.trim())) + Number(filters.deadline !== 'all')
}
