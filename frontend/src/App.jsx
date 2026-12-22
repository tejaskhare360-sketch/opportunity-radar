import React, { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Activity, ArrowDownUp, ArrowRight, Bookmark, CheckCircle2, ChevronRight,
  CircleAlert, Clock3, Compass, Database, LayoutDashboard, LayoutGrid, Menu,
  RefreshCw, Search, SlidersHorizontal, X,
} from 'lucide-react'
import { api } from './api'
import OpportunityFilters from './OpportunityFilters'
import { emptyFilters, matchesFilters } from './filters'
import { formatDate, OpportunityCard, RadarArt, RadarMark, StatusBadge, titleCase } from './components'

const navigation = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'opportunities', label: 'Opportunities', icon: Compass },
  { id: 'bookmarks', label: 'Bookmarks', icon: Bookmark },
  { id: 'activity', label: 'Activity', icon: Activity },
]
const pageSize = 9
const activeStatuses = new Set(['queued', 'running'])

function currentPage() {
  const hash = window.location.hash.slice(1)
  return navigation.some((entry) => entry.id === hash) ? hash : 'overview'
}

function Sidebar({ page, open, close, sources }) {
  return (
    <>
      {open && <button className="drawer-backdrop" aria-label="Close navigation" onClick={close} />}
      <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <RadarMark size={42} />
          <div className="min-w-0">
            <div className="brand-title">Opportunity Radar</div>
            <div className="brand-subtitle">Discovery workspace</div>
          </div>
          <button className="icon-button mobile-close" aria-label="Close navigation" onClick={close}><X size={20} /></button>
        </div>
        <div className="sidebar-label">Workspace</div>
        <nav className="nav-list" aria-label="Main navigation">
          {navigation.map(({ id, label, icon: Icon }) => (
            <a key={id} href={`#${id}`} onClick={close}
              className={`nav-item ${page === id ? 'nav-active' : ''}`}
              aria-label={label} title={label}
              aria-current={page === id ? 'page' : undefined}>
              <Icon size={20} strokeWidth={1.8} />
              <span>{label}</span>
              {page === id && <span className="nav-indicator" />}
            </a>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="source-panel">
            <div className="source-panel-icon"><Database size={18} /></div>
            <div className="min-w-0">
              <div className="text-sm font-bold text-ink">Source coverage</div>
              <div className="mt-1 truncate text-xs text-muted">
                {sources.length ? sources.map(titleCase).join(', ') : 'No sources discovered'}
              </div>
            </div>
          </div>
          <div className="sidebar-footer"><span className="footer-mark">OR</span> Discovery workspace</div>
        </div>
      </aside>
    </>
  )
}

function RefreshButton({ onClick, busy, disabled }) {
  return (
    <button className="refresh-button" onClick={onClick} disabled={busy || disabled}>
      <RefreshCw size={17} className={busy ? 'animate-spin' : ''} />
      {busy ? 'Refreshing…' : 'Refresh opportunities'}
    </button>
  )
}

function OverviewHero({ onRefresh, busy, disabled }) {
  return (
    <section className="overview-hero">
      <RadarArt />
      <div className="hero-content">
        <div className="hero-kicker"><span /> Discovery workspace</div>
        <h1>Opportunity overview</h1>
        <p>Track discoveries, save your favorites, and keep your feed up to date.</p>
        <RefreshButton onClick={onRefresh} busy={busy} disabled={disabled} />
      </div>
    </section>
  )
}

function StatCard({ icon: Icon, tone, label, value, caption, destination }) {
  return (
    <a href={`#${destination}`} className="stat-card">
      <div className={`stat-icon ${tone}`}><Icon size={20} strokeWidth={1.9} /></div>
      <div className="min-w-0">
        <div className="stat-label">{label}</div>
        <div className="stat-value">{value}</div>
        <div className="stat-caption">{caption}</div>
      </div>
      <ChevronRight size={16} className="stat-chevron" />
    </a>
  )
}

function Feed({ page, items, sources, onBookmark, pendingIds, loading, search, setSearch,
  source, setSource, sort, setSort, visible, setVisible, filters, setFilters }) {
  const isBookmarks = page === 'bookmarks'
  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase()
    return items.filter((item) =>
      (!isBookmarks || item.saved) &&
      (source === 'all' || item.source === source) &&
      matchesFilters(item, filters) &&
      (!query || `${item.title} ${item.organizer} ${item.source}`.toLowerCase().includes(query))
    ).sort((a, b) => {
      if (sort === 'title') return a.title.localeCompare(b.title)
      return sort === 'oldest' ? a.date_found.localeCompare(b.date_found) : b.date_found.localeCompare(a.date_found)
    })
  }, [items, isBookmarks, search, source, sort, filters])
  const types = [...new Set(items.map((item) => item.opportunity_type).filter((type) => type && type !== 'unknown'))].sort()

  return (
    <section className="feed-section">
      <div className="section-heading">
        <div>
          <div className="heading-line">
            <h2>{isBookmarks ? 'Saved opportunities' : page === 'overview' ? 'Opportunity feed' : 'All opportunities'}</h2>
            <span className="count-pill">{filtered.length}</span>
          </div>
          <p>{isBookmarks ? 'Your bookmarked opportunities in one place.' : 'Browse the latest opportunities collected from your sources.'}</p>
        </div>
      </div>
      <div className="filter-bar">
        <label className="search-field">
          <Search size={19} />
          <input value={search} onChange={(event) => { setSearch(event.target.value); setVisible(pageSize) }}
            placeholder="Search opportunities…" aria-label="Search opportunities" />
          {search && <button aria-label="Clear search" onClick={() => { setSearch(''); setVisible(pageSize) }}><X size={16} /></button>}
        </label>
        <label className="select-field">
          <SlidersHorizontal size={17} />
          <select value={source} aria-label="Filter by source" onChange={(event) => { setSource(event.target.value); setVisible(pageSize) }}>
            <option value="all">All sources</option>
            {sources.map((name) => <option key={name} value={name}>{titleCase(name)}</option>)}
          </select>
        </label>
        <label className="select-field">
          <ArrowDownUp size={17} />
          <select value={sort} aria-label="Sort opportunities" onChange={(event) => { setSort(event.target.value); setVisible(pageSize) }}>
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
            <option value="title">Title A–Z</option>
          </select>
        </label>
      </div>
      <OpportunityFilters filters={filters} types={types} onChange={(next) => { setFilters(next); setVisible(pageSize) }} />
      {loading ? <div className="empty-state"><RefreshCw size={24} className="animate-spin" /><h3>Loading opportunities</h3></div>
        : filtered.length === 0 ? (
          <div className="empty-state">
            {isBookmarks ? <Bookmark size={26} /> : <Search size={26} />}
            <h3>{isBookmarks && !items.some((item) => item.saved) ? 'No bookmarks yet' : 'No opportunities found'}</h3>
            <p>{isBookmarks && !items.some((item) => item.saved) ? 'Save an opportunity using its bookmark button.' : 'Try changing your search or filters, or refresh your feed.'}</p>
          </div>
        ) : (
          <>
            <div className="card-grid">
              {filtered.slice(0, visible).map((item) => (
                <OpportunityCard key={item.id} item={item} onBookmark={onBookmark} pending={pendingIds.has(item.id)} />
              ))}
            </div>
            {visible < filtered.length && (
              <div className="load-more">
                <button onClick={() => setVisible(visible + pageSize)}>Show more <ArrowRight size={16} /></button>
                <span>Showing {Math.min(visible, filtered.length)} of {filtered.length}</span>
              </div>
            )}
          </>
        )}
    </section>
  )
}

function ActivityView({ jobs, loading, onRefresh, busy, disabled }) {
  return (
    <section>
      <div className="page-heading">
        <div><h1>Activity</h1><p>Review refresh runs and their results.</p></div>
        <RefreshButton onClick={onRefresh} busy={busy} disabled={disabled} />
      </div>
      <div className="activity-panel">
        <div className="activity-panel-heading"><h2>Refresh history</h2><span className="count-pill">{jobs.length}</span></div>
        {loading ? <div className="empty-state">Loading activity…</div> : jobs.length === 0
          ? <div className="empty-state"><Clock3 size={26} /><h3>No refresh runs yet</h3><p>Start a refresh to see its status here.</p></div>
          : jobs.map((job) => (
            <div className="job-row" key={job.id}>
              <div className="job-icon"><Activity size={19} /></div>
              <div className="min-w-0 flex-1">
                <div className="font-bold text-ink">{formatDate(job.created_at, true)}</div>
                <div className="mt-1 text-sm text-muted">{job.sources.map(titleCase).join(', ') || 'No sources'}</div>
                {job.error && <p className="mt-2 break-words text-sm text-rose-700">{job.error}</p>}
              </div>
              <div className="job-counts">{job.found_count} found · {job.new_count} new</div>
              <StatusBadge status={job.status} />
            </div>
          ))}
      </div>
    </section>
  )
}

export default function App() {
  const [page, setPage] = useState(currentPage)
  const [drawer, setDrawer] = useState(false)
  const [items, setItems] = useState([])
  const [jobs, setJobs] = useState([])
  const [connection, setConnection] = useState('checking')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [activeJob, setActiveJob] = useState(null)
  const [starting, setStarting] = useState(false)
  const [pendingIds, setPendingIds] = useState(new Set())
  const [search, setSearch] = useState('')
  const [source, setSource] = useState('all')
  const [sort, setSort] = useState('newest')
  const [filters, setFilters] = useState(emptyFilters)
  const [visible, setVisible] = useState(pageSize)

  const load = useCallback(async () => {
    try {
      const [, listings, history] = await Promise.all([api.health(), api.opportunities(), api.jobs()])
      setItems(listings)
      setJobs(history)
      setConnection('online')
      setError('')
      const running = history.find((job) => activeStatuses.has(job.status))
      if (running) setActiveJob(running.id)
    } catch (err) {
      setConnection('offline')
      setError(`Could not load the dashboard. ${err.message}`)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load() }, [load])
  useEffect(() => {
    const change = () => {
      setPage(currentPage())
      setDrawer(false)
      setSearch('')
      setSource('all')
      setSort('newest')
      setFilters(emptyFilters)
      setVisible(pageSize)
    }
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])

  useEffect(() => {
    if (!notice) return
    const timeout = setTimeout(() => setNotice(''), 4500)
    return () => clearTimeout(timeout)
  }, [notice])

  useEffect(() => {
    if (!activeJob) return
    let cancelled = false
    let timer
    const poll = async () => {
      try {
        const job = await api.job(activeJob)
        if (cancelled) return
        setJobs((previous) => [job, ...previous.filter((entry) => entry.id !== job.id)])
        if (activeStatuses.has(job.status)) {
          timer = setTimeout(poll, 1200)
        } else {
          setActiveJob(null)
          setNotice(job.status === 'failed' ? `Refresh failed. ${job.error || 'Check activity for details.'}` : `Refresh complete. ${job.new_count} new opportunities.`)
          await load()
        }
      } catch (err) {
        if (!cancelled) {
          setActiveJob(null)
          setError(`Could not check refresh status. ${err.message}`)
        }
      }
    }
    timer = setTimeout(poll, 700)
    return () => { cancelled = true; clearTimeout(timer) }
  }, [activeJob, load])

  async function refresh() {
    setStarting(true)
    setError('')
    try {
      const job = await api.refresh()
      setJobs((previous) => [job, ...previous.filter((entry) => entry.id !== job.id)])
      setActiveJob(job.id)
    } catch (err) {
      setError(`Could not start refresh. ${err.message}`)
    } finally {
      setStarting(false)
    }
  }

  async function bookmark(item) {
    setPendingIds((previous) => new Set(previous).add(item.id))
    try {
      const updated = await api.bookmark(item.id, !item.saved)
      setItems((previous) => previous.map((entry) => entry.id === updated.id ? updated : entry))
      setNotice(updated.saved ? 'Opportunity bookmarked.' : 'Bookmark removed.')
    } catch (err) {
      setError(`Could not update bookmark. ${err.message}`)
    } finally {
      setPendingIds((previous) => { const next = new Set(previous); next.delete(item.id); return next })
    }
  }

  const sources = useMemo(() => [...new Set([...items.map((item) => item.source), ...jobs.flatMap((job) => job.sources)])].sort(), [items, jobs])
  const savedCount = items.filter((item) => item.saved).length
  const lastJob = jobs[0]
  const busy = starting || Boolean(activeJob)
  const label = navigation.find((entry) => entry.id === page).label
  const refreshProps = { onRefresh: refresh, busy, disabled: connection !== 'online' }

  return (
    <div className="app-shell">
      <Sidebar page={page} open={drawer} close={() => setDrawer(false)} sources={sources} />
      <div className="main-shell">
        <header className="topbar">
          <div className="flex min-w-0 items-center gap-3">
            <button className="icon-button menu-button" aria-label="Open navigation" onClick={() => setDrawer(true)}><Menu size={21} /></button>
            <span className="breadcrumb-root">Workspace</span><ChevronRight size={15} className="breadcrumb-chevron" />
            <span className="breadcrumb-current">{label}</span>
          </div>
          <div className={`connection-pill ${connection}`}><span />{connection === 'online' ? 'API connected' : connection === 'checking' ? 'Connecting' : 'API offline'}</div>
        </header>
        <main className="content">
          {error && <div className="error-banner" role="alert"><CircleAlert size={19} /><span className="flex-1">{error}</span>
            <button onClick={() => { setLoading(true); load() }}>Retry</button><button aria-label="Dismiss error" onClick={() => setError('')}><X size={17} /></button></div>}
          {page === 'overview' && (
            <>
              <OverviewHero {...refreshProps} />
              <div className="stats-grid">
                <StatCard icon={LayoutGrid} tone="stat-indigo" label="Total opportunities" value={loading ? '—' : items.length}
                  caption="Across all sources" destination="opportunities" />
                <StatCard icon={Bookmark} tone="stat-rose" label="Bookmarked" value={loading ? '—' : savedCount}
                  caption="Saved for later" destination="bookmarks" />
                <StatCard icon={Clock3} tone="stat-teal" label="Latest refresh" value={lastJob ? formatDate(lastJob.created_at) : 'No runs'}
                  caption={lastJob ? `${titleCase(lastJob.status)} · ${formatDate(lastJob.created_at, true)}` : 'Refresh to start tracking'} destination="activity" />
              </div>
            </>
          )}
          {(page === 'opportunities' || page === 'bookmarks') && (
            <div className="page-heading">
              <div><h1>{label}</h1><p>{page === 'bookmarks' ? 'Keep track of opportunities you want to revisit.' : 'Explore opportunities from your connected sources.'}</p></div>
              <RefreshButton onClick={refresh} busy={busy} disabled={refreshProps.disabled} />
            </div>
          )}
          {page === 'activity' ? <ActivityView jobs={jobs} loading={loading} {...refreshProps} /> : (
            <Feed {...{ page, items, sources, search, setSearch, source, setSource, sort, setSort, visible, setVisible, filters, setFilters }}
              onBookmark={bookmark} pendingIds={pendingIds} loading={loading} />
          )}
        </main>
      </div>
      {notice && <div className="toast" role="status"><CheckCircle2 size={19} />{notice}<button aria-label="Dismiss notification" onClick={() => setNotice('')}><X size={16} /></button></div>}
    </div>
  )
}
