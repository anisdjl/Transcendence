import React from 'react'
import { createRoot } from 'react-dom/client'

function App() {
  return (
    <main>
      <h1>Transcendance</h1>
      <p>Le frontend React est prêt pour le développement.</p>
      <a href="/docs">Documentation de l’API</a>
    </main>
  )
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)

