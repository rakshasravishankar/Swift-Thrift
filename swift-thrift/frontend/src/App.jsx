import { useState } from 'react'
import { getToken, setToken } from './api.js'
import Dashboard from './pages/Dashboard.jsx'
import Inventory from './pages/Inventory.jsx'
import Login from './pages/Login.jsx'

export default function App() {
  const [authed, setAuthed] = useState(Boolean(getToken()))
  const [page, setPage] = useState('inventory')

  if (!authed) return <Login onLogin={() => setAuthed(true)} />

  const nav = (id, label, onClick) => (
    <button className="nav" aria-current={page === id ? 'page' : undefined} onClick={onClick}>
      <img src={`/art/nav-${id}.png`} alt="" />
      {label}
    </button>
  )

  return (
    <>
      <header>
        <img className="logo" src="/art/logo.png" alt="Thrift Flip Ledger" />
        <nav>
          {nav('inventory', 'Inventory', () => setPage('inventory'))}
          {nav('dashboard', 'Dashboard', () => setPage('dashboard'))}
          {nav('logout', 'Log out', () => { setToken(null); setAuthed(false) })}
        </nav>
      </header>
      <main>{page === 'inventory' ? <Inventory /> : <Dashboard />}</main>
    </>
  )
}
