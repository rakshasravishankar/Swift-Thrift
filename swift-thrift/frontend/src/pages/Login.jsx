import { useState } from 'react'
import { api, setToken } from '../api.js'

export default function Login({ onLogin }) {
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    const mode = e.nativeEvent.submitter.value
    try {
      const body = Object.fromEntries(new FormData(e.target))
      setToken((await api(`/${mode}`, { method: 'POST', body })).token)
      onLogin()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <main className="login">
      <img className="logo" src="/art/logo.png" alt="Thrift Flip Ledger" />
      <img className="hero" src="/art/login-hero.png" alt="" />
      <form className="panel" onSubmit={submit}>
        <label>Email<input name="email" type="email" required /></label>
        <label>Password (8+ characters)<input name="password" type="password" minLength="8" required /></label>
        {error && <p role="alert">{error}</p>}
        <button value="login">Log in</button>
        <button value="register" className="secondary">Create account</button>
      </form>
    </main>
  )
}
