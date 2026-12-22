import React, { useState } from 'react'
import { SlidersHorizontal } from 'lucide-react'
import { activeFilterCount, emptyFilters } from './filters'
import { titleCase } from './components'

export default function OpportunityFilters({ filters, onChange, types }) {
  const [open, setOpen] = useState(false)
  const count = activeFilterCount(filters)
  const update = (key, value) => onChange({ ...filters, [key]: value })
  return (
    <div className="advanced-filters">
      <button className="filter-toggle" aria-expanded={open} aria-controls="opportunity-filters"
        onClick={() => setOpen(!open)}>
        <SlidersHorizontal size={16} /> Filters {count > 0 && <span className="count-pill">{count}</span>}
      </button>
      {open && (
        <div id="opportunity-filters" className="filter-panel">
          <div className="filter-panel-heading">
            <strong>Refine opportunities</strong>
            <button onClick={() => onChange(emptyFilters)} disabled={!count}>Clear filters</button>
          </div>
          <div className="filter-options">
            <label>Opportunity type
              <select value={filters.type} onChange={(e) => update('type', e.target.value)}>
                <option value="all">All types</option>
                {types.map((type) => <option key={type} value={type}>{titleCase(type)}</option>)}
                <option value="unknown">Unknown</option>
              </select>
            </label>
            <label>Attendance
              <select value={filters.attendance} onChange={(e) => update('attendance', e.target.value)}>
                <option value="all">All formats</option>
                <option value="online">Online</option>
                <option value="offline">Offline</option>
                <option value="hybrid">Hybrid</option>
                <option value="unknown">Unknown</option>
              </select>
            </label>
            <label>Location
              <input value={filters.location} onChange={(e) => update('location', e.target.value)}
                placeholder="City or country" />
            </label>
            <label>Deadline
              <select value={filters.deadline} onChange={(e) => update('deadline', e.target.value)}>
                <option value="all">Any deadline</option>
                <option value="upcoming">Upcoming</option>
                <option value="7">Next 7 days</option>
                <option value="30">Next 30 days</option>
                <option value="unknown">Unknown</option>
              </select>
            </label>
          </div>
        </div>
      )}
    </div>
  )
}
