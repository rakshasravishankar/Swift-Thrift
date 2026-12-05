export const getToken = () => localStorage.getItem('token')
export const setToken = (t) => (t ? localStorage.setItem('token', t) : localStorage.removeItem('token'))

export async function api(path, { method = 'GET', body, form, raw } = {}) {
  const headers = getToken() ? { Authorization: `Bearer ${getToken()}` } : {}
  if (body) headers['Content-Type'] = 'application/json'
  const res = await fetch(`/api${path}`, { method, headers, body: form ?? (body && JSON.stringify(body)) })
  if (!res.ok) {
    if (res.status === 401 && getToken()) {
      setToken(null)
      location.reload()
    }
    const { detail } = await res.json().catch(() => ({}))
    throw new Error(typeof detail === 'string' ? detail : 'Please check the form values')
  }
  if (raw) return res.blob()
  return res.status === 204 ? null : res.json()
}

export const money = (cents) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(cents / 100)

// Parses the text itself, so no floating point math touches the amount.
export function toCents(text) {
  const match = /^(\d*)(?:\.(\d{0,2}))?$/.exec(String(text).trim() || '0')
  if (!match) throw new Error(`"${text}" is not a valid amount`)
  return Number(match[1] || 0) * 100 + Number((match[2] || '').padEnd(2, '0'))
}

export const today = () => new Date().toLocaleDateString('en-CA')
