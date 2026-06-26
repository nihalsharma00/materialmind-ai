import React, { createContext, useContext, useState } from 'react'

const SessionContext = createContext(null)

function generateSessionId() {
  return 'mm_' + Math.random().toString(36).slice(2) + Date.now().toString(36)
}

export function SessionProvider({ children }) {
  const [sessionId] = useState(() => {
    const stored = window.localStorage.getItem('materialmind-session-id')
    if (stored) return stored
    const fresh = generateSessionId()
    window.localStorage.setItem('materialmind-session-id', fresh)
    return fresh
  })

  return (
    <SessionContext.Provider value={{ sessionId }}>
      {children}
    </SessionContext.Provider>
  )
}

export function useSession() {
  const ctx = useContext(SessionContext)
  if (!ctx) throw new Error('useSession must be used within SessionProvider')
  return ctx
}
