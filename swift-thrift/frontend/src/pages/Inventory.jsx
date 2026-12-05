import { useEffect, useState } from 'react'
import { api, money, toCents, today } from '../api.js'

const CATEGORIES = ['clothing', 'shoes', 'electronics', 'home', 'books', 'other']
const PLATFORMS = ['eBay', 'Poshmark', 'Mercari', 'Depop', 'Local', 'Other']
const MONEY_FIELDS = [
  ['price', 'Sale price'], ['fees', 'Platform fees'], ['shipping_charged', 'Shipping charged'],
  ['shipping_paid', 'Shipping paid'], ['supplies', 'Supplies'],
]
const values = (form) => Object.fromEntries(new FormData(form))
const Money = ({ label, ...props }) => <label>{label}<input inputMode="decimal" placeholder="0.00" {...props} /></label>

export default function Inventory() {
  const [items, setItems] = useState(null)
  const [selling, setSelling] = useState(null)
  const [filter, setFilter] = useState('all')
  const [error, setError] = useState('')

  const load = async () => setItems(await api('/items'))
  useEffect(() => { load().catch((e) => setError(e.message)) }, [])

  // Runs an action, shows any error, then refreshes the list.
  async function run(action) {
    setError('')
    try {
      await action()
      await load()
      return true
    } catch (e) {
      setError(e.message)
      return false
    }
  }

  async function addItem(e) {
    e.preventDefault()
    const form = e.target
    const v = values(form)
    if (await run(() => api('/items', { method: 'POST', body: { ...v, cost: toCents(v.cost) } }))) form.reset()
  }

  function recordSale(e, id) {
    e.preventDefault()
    const body = values(e.target)
    run(async () => {
      for (const [key] of MONEY_FIELDS) body[key] = toCents(body[key])
      await api(`/items/${id}/sale`, { method: 'POST', body })
      setSelling(null)
    })
  }

  function upload(path, input) {
    const form = new FormData()
    form.append('file', input.files[0])
    input.value = ''
    run(() => api(path, { method: 'POST', form }))
  }

  const exportCsv = () => run(async () => {
    const url = URL.createObjectURL(await api('/export.csv', { raw: true }))
    Object.assign(document.createElement('a'), { href: url, download: 'ledger.csv' }).click()
    URL.revokeObjectURL(url)
  })

  const shown = items?.filter((i) => filter === 'all' || i.status === filter)

  return (
    <>
      <form className="panel grid" onSubmit={addItem}>
        <label>Item name<input name="name" required maxLength="200" /></label>
        <label>Category<select name="category">{CATEGORIES.map((c) => <option key={c}>{c}</option>)}</select></label>
        <label>Source<input name="source" required maxLength="100" placeholder="Goodwill" /></label>
        <Money label="Cost" name="cost" required />
        <label>Bought on<input name="acquired" type="date" defaultValue={today()} required /></label>
        <button>Add item</button>
      </form>

      <div className="toolbar">
        <label>Show<select value={filter} onChange={(e) => setFilter(e.target.value)}>
          {['all', 'bought', 'listed', 'sold', 'returned'].map((s) => <option key={s}>{s}</option>)}
        </select></label>
        <label>Import CSV<input type="file" accept=".csv" onChange={(e) => upload('/import', e.target)} /></label>
        <button className="secondary" onClick={exportCsv}>Export CSV</button>
      </div>
      {error && <p role="alert">{error}</p>}

      {shown?.length === 0 && (
        <div className="empty"><img src="/art/empty-inventory.png" alt="" /><p>No items here yet.</p></div>
      )}
      <ul className="cards">
        {shown?.map((item) => (
          <li className="panel" key={item.id}>
            <img className="photo" src={item.photo ?? '/art/photo-placeholder.png'} alt="" />
            <h2><img src={`/art/cat-${item.category}.png`} alt={item.category} />{item.name}</h2>
            <img className="badge" src={`/art/status-${item.status}.png`} alt={item.status} />
            <p>{item.source} · cost {money(item.cost)}</p>
            {item.profit !== null && <p><strong>Profit {money(item.profit)}</strong></p>}
            <label>Photo<input type="file" accept="image/png,image/jpeg"
              onChange={(e) => upload(`/items/${item.id}/photo`, e.target)} /></label>

            {item.status === 'bought' && (
              <button className="secondary" onClick={() => run(() => api(`/items/${item.id}/list`, { method: 'POST' }))}>
                Mark listed
              </button>
            )}
            {!item.sale && selling !== item.id && <button onClick={() => setSelling(item.id)}>Record sale</button>}
            {selling === item.id && (
              <form onSubmit={(e) => recordSale(e, item.id)}>
                <label>Platform<select name="platform">{PLATFORMS.map((p) => <option key={p}>{p}</option>)}</select></label>
                {MONEY_FIELDS.map(([name, label]) => <Money key={name} name={name} label={label} required={name === 'price'} />)}
                <label>Sold on<input name="sold" type="date" defaultValue={today()} min={item.acquired} required /></label>
                <button>Save sale</button>
                <button type="button" className="secondary" onClick={() => setSelling(null)}>Cancel</button>
              </form>
            )}
            {item.status === 'sold' && (
              <button className="secondary" onClick={() => confirm('Mark as returned?') &&
                run(() => api(`/items/${item.id}/return`, { method: 'POST' }))}>Mark returned</button>
            )}
            <button className="secondary" onClick={() => confirm(`Delete ${item.name}?`) &&
              run(() => api(`/items/${item.id}`, { method: 'DELETE' }))}>Delete</button>
          </li>
        ))}
      </ul>
    </>
  )
}
