import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'

const EXAMPLE_OFFER = {
  company_id: 1,
  title: 'Backend Developer (Python/FastAPI)',
  description: 'Build and maintain REST APIs with FastAPI and PostgreSQL.',
  remote_level: 2,
  salary_min: 38000,
  salary_max: 45000,
  skill_ids: [],
}

function App() {
  const [login, setLogin] = useState('')
  const [password, setPassword] = useState('')
  const [token, setToken] = useState('')
  const [offerId, setOfferId] = useState('1')
  const [body, setBody] = useState(JSON.stringify(EXAMPLE_OFFER, null, 2))
  const [result, setResult] = useState('')

  async function call(method, url, payload) {
    setResult(`${method} ${url} ...`)
    try {
      const headers = { 'Content-Type': 'application/json' }
      if (token) headers.Authorization = `Bearer ${token}`
      const res = await fetch(url, {
        method,
        headers,
        body: payload === undefined ? undefined : payload,
      })
      const text = await res.text()
      let pretty = text
      try {
        pretty = JSON.stringify(JSON.parse(text), null, 2)
      } catch {
        // Not JSON: show raw text
      }
      setResult(`${method} ${url} -> ${res.status}\n\n${pretty}`)
      return res.ok ? JSON.parse(text) : null
    } catch (err) {
      setResult(`${method} ${url} failed: ${err}`)
      return null
    }
  }

  async function handleLogin(e) {
    e.preventDefault()
    const form = new URLSearchParams({ username: login, password })
    const res = await fetch('/api/auth/login', { method: 'POST', body: form })
    const data = await res.json()
    if (res.ok) {
      setToken(data.access_token)
      setResult(`Logged in as ${data.login} (${data.role})`)
    } else {
      setResult(`Login failed -> ${res.status}\n\n${JSON.stringify(data, null, 2)}`)
    }
  }

  function link(label, onClick) {
    return (
      <a
        href="#"
        onClick={(e) => {
          e.preventDefault()
          onClick()
        }}
      >
        {label}
      </a>
    )
  }

  return (
    <main>
      <h1>Transcendance</h1>
      <p>Le frontend React est prêt pour le développement.</p>
      <a href="/docs">Documentation de l’API</a>

      <h2>Offers routes</h2>

      <form onSubmit={handleLogin}>
        <input placeholder="login" value={login} onChange={(e) => setLogin(e.target.value)} />
        <input
          type="password"
          placeholder="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button type="submit">Login</button> {token ? 'token set' : 'no token'}
      </form>

      <p>
        offer_id: <input value={offerId} onChange={(e) => setOfferId(e.target.value)} size={4} />
      </p>

      <ul>
        <li>{link('GET /api/offers/', () => call('GET', '/api/offers/'))}</li>
        <li>{link(`GET /api/offers/${offerId}`, () => call('GET', `/api/offers/${offerId}`))}</li>
        <li>
          {link(`GET /api/offers/${offerId}/similar-offers`, () =>
            call('GET', `/api/offers/${offerId}/similar-offers`),
          )}
        </li>
        <li>
          {link('POST /api/offers/ (body below, one offer or an array)', async () => {
            let parsed
            try {
              parsed = JSON.parse(body)
            } catch (err) {
              setResult(`Invalid JSON: ${err}`)
              return
            }
            const offers = Array.isArray(parsed) ? parsed : [parsed]
            const created = []
            for (const offer of offers) {
              const res = await call('POST', '/api/offers/', JSON.stringify(offer))
              if (res === null) return
              created.push(res)
            }
            setResult(`Created ${created.length} offer(s)\n\n${JSON.stringify(created, null, 2)}`)
          })}
        </li>
      </ul>

      <textarea rows={12} cols={80} value={body} onChange={(e) => setBody(e.target.value)} />

      <pre>{result}</pre>
    </main>
  )
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
