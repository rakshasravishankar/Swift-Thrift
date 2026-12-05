import { useEffect, useState } from 'react'
import { api, money } from '../api.js'

function Breakdown({ title, rows, showSellThrough }) {
  const max = Math.max(1, ...rows.map((r) => Math.abs(r.profit)))
  return (
    <section className="panel">
      <h2>Profit by {title}</h2>
      {rows.length === 0 && <p>No sales yet.</p>}
      {rows.map((r) => (
        <div className="row" key={r.name}>
          <div className="row-head"><span>{r.name}</span><strong>{money(r.profit)}</strong></div>
          <div className={r.profit < 0 ? 'bar loss' : 'bar'} style={{ width: `${(Math.abs(r.profit) / max) * 100}%` }} />
          <small>
            {r.sold} sold of {r.items}
            {r.median_profit !== null && ` · median ${money(r.median_profit)}`}
            {showSellThrough && ` · ${Math.round(r.sell_through * 100)}% sell-through`}
          </small>
        </div>
      ))}
    </section>
  )
}

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api('/dashboard').then(setData).catch((e) => setError(e.message)) }, [])

  if (error) return <p role="alert">{error}</p>
  if (!data) return <p>Loading…</p>
  if (!data.items) {
    return <div className="empty"><img src="/art/empty-dashboard.png" alt="" /><p>Add an item to see results.</p></div>
  }
  return (
    <>
      <div className="stats">
        <div className="panel">Net profit<strong>{money(data.profit)}</strong></div>
        <div className="panel">Cost still in inventory<strong>{money(data.unsold_cost)}</strong></div>
        <div className="panel">Items tracked<strong>{data.items}</strong></div>
      </div>
      <Breakdown title="category" rows={data.category} showSellThrough />
      <Breakdown title="source" rows={data.source} showSellThrough />
      <Breakdown title="platform" rows={data.platform} />
    </>
  )
}
