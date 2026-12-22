import React from 'react'
import {
  ArrowUpRight, Bookmark, Boxes, Braces, CalendarDays, Check, Code2,
  Compass, Cpu, Layers3, Sparkles, Zap,
} from 'lucide-react'

export function RadarMark({ size = 38 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
      <rect width="40" height="40" rx="12" fill="#5148d9" />
      <circle cx="20" cy="20" r="12" stroke="white" strokeOpacity=".5" strokeWidth="1.5" />
      <circle cx="20" cy="20" r="7.5" stroke="white" strokeOpacity=".8" strokeWidth="1.5" />
      <path d="M20 20 29.5 10.5" stroke="white" strokeWidth="2" strokeLinecap="round" />
      <circle cx="20" cy="20" r="2.5" fill="white" />
      <circle cx="29.5" cy="10.5" r="2" fill="#b9f4ea" />
    </svg>
  )
}

export function RadarArt() {
  return (
    <svg className="radar-art" viewBox="0 0 440 240" fill="none" aria-hidden="true">
      <defs>
        <radialGradient id="radar-glow">
          <stop stopColor="#8377ff" stopOpacity=".36" />
          <stop offset="1" stopColor="#8377ff" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="radar-sweep" x1="235" y1="118" x2="333" y2="25" gradientUnits="userSpaceOnUse">
          <stop stopColor="#a79cff" stopOpacity=".38" />
          <stop offset="1" stopColor="#a79cff" stopOpacity="0" />
        </linearGradient>
      </defs>
      <circle cx="252" cy="119" r="150" fill="url(#radar-glow)" />
      {[23, 45, 68, 91, 115, 139].map((r) => (
        <circle key={r} cx="252" cy="119" r={r} stroke="#a9a0ff" strokeOpacity={r === 91 ? '.46' : '.24'} />
      ))}
      <path d="M113 119h278M252-20v278M154 21l196 196M154 217 350 21" stroke="#a9a0ff" strokeOpacity=".16" />
      <path d="M252 119 343 28A129 129 0 0 0 220  -6Z" fill="url(#radar-sweep)" />
      <path d="m252 119 76-76" stroke="#a89fff" strokeWidth="1.5" strokeLinecap="round" />
      <circle cx="252" cy="119" r="5" fill="#c6bdff" />
      <circle cx="252" cy="119" r="10" stroke="#c6bdff" strokeOpacity=".45" />
      <circle cx="188" cy="96" r="4" fill="#76e7d0" />
      <circle cx="188" cy="96" r="8" stroke="#76e7d0" strokeOpacity=".4" />
      <circle cx="315" cy="137" r="4" fill="#b7aaff" />
      <circle cx="227" cy="205" r="3" fill="#76e7d0" />
      <circle cx="327" cy="44" r="3.5" fill="#e0d9ff" />
    </svg>
  )
}

const cardStyles = [
  ['bg-indigo-50 text-indigo-600', Code2],
  ['bg-teal-50 text-teal-700', Cpu],
  ['bg-amber-50 text-amber-700', Zap],
  ['bg-violet-50 text-violet-600', Sparkles],
  ['bg-sky-50 text-sky-700', Braces],
  ['bg-rose-50 text-rose-600', Layers3],
  ['bg-emerald-50 text-emerald-700', Compass],
  ['bg-orange-50 text-orange-700', Boxes],
]

export function parseDate(value) {
  if (!value) return null
  const normalized = /(?:Z|[+-]\d\d:\d\d)$/i.test(value) ? value : `${value}Z`
  const date = new Date(normalized)
  return Number.isNaN(date.getTime()) ? null : date
}

export function formatDate(value, withTime = false) {
  const date = parseDate(value)
  if (!date) return 'Unknown date'
  return new Intl.DateTimeFormat(undefined, {
    month: 'short', day: 'numeric', ...(withTime ? { hour: 'numeric', minute: '2-digit' } : { year: 'numeric' }),
  }).format(date)
}

export function titleCase(value = '') {
  return value ? value.charAt(0).toUpperCase() + value.slice(1) : 'Unknown'
}

export function OpportunityCard({ item, onBookmark, pending }) {
  const index = [...item.id].reduce((sum, char) => sum + char.charCodeAt(0), 0) % cardStyles.length
  const [style, Icon] = cardStyles[index]
  return (
    <article className="opportunity-card">
      <div className="flex items-start justify-between gap-3">
        <div className={`card-icon ${style}`}><Icon size={22} strokeWidth={1.8} /></div>
        <button
          className={`icon-button bookmark-button ${item.saved ? 'is-saved' : ''}`}
          aria-label={`${item.saved ? 'Remove bookmark for' : 'Bookmark'} ${item.title}`}
          aria-pressed={item.saved}
          disabled={pending}
          onClick={() => onBookmark(item)}
        >
          <Bookmark size={19} fill={item.saved ? 'currentColor' : 'none'} />
        </button>
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-2">
        <span className="source-pill"><span />{titleCase(item.source)}</span>
      </div>
      <h3 className="mt-2.5 text-[17px] font-bold leading-snug tracking-[-.025em] text-ink">{item.title}</h3>
      <p className="mt-1.5 text-sm text-muted">{item.organizer || 'Unknown organizer'}</p>
      <div className="card-details">
        {[item.opportunity_type && titleCase(item.opportunity_type),
          item.attendance_mode && titleCase(item.attendance_mode), item.location].filter(Boolean).join(' · ') || 'Details unknown'}
        <span>{item.deadline ? `Deadline: ${new Intl.DateTimeFormat(undefined, {
          month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC',
        }).format(new Date(item.deadline + 'T00:00:00Z'))}` : 'Deadline unknown'}</span>
      </div>
      <div className="card-footer">
        <span className="flex items-center gap-1.5"><CalendarDays size={15} />{formatDate(item.date_found)}</span>
        <a href={item.link} target="_blank" rel="noreferrer" className="card-link">
          View <ArrowUpRight size={16} />
        </a>
      </div>
    </article>
  )
}

export function StatusBadge({ status }) {
  const styles = {
    succeeded: 'bg-emerald-50 text-emerald-700',
    failed: 'bg-rose-50 text-rose-700',
    queued: 'bg-amber-50 text-amber-700',
    running: 'bg-indigo-50 text-indigo-700',
  }
  return (
    <span className={`status-badge ${styles[status] || 'bg-slate-100 text-slate-600'}`}>
      {status === 'succeeded' ? <Check size={13} /> : <span className="status-dot" />}
      {titleCase(status)}
    </span>
  )
}
