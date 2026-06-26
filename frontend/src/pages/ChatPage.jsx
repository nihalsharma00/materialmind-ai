import React, { useState, useRef, useEffect, useCallback } from 'react'
import { Send, Sparkles, History } from 'lucide-react'
import ChatMessage from '../components/chat/ChatMessage.jsx'
import ChatHistoryPanel from '../components/chat/ChatHistoryPanel.jsx'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import { chatApi } from '../api/client.js'
import { useSession } from '../context/SessionContext.jsx'

const SUGGESTED_PROMPTS = [
  'I want to manufacture a bicycle frame',
  'Compare Aluminum 6061 and Titanium Grade 5',
  'What material should I use for a phone case?',
  'Which materials are best for marine hardware?',
]

const WELCOME_MESSAGE = {
  role: 'assistant',
  content:
    "Hi, I'm MaterialMind AI. Ask me about material selection for a product, compare engineering properties between materials, or get manufacturing recommendations. Try one of the suggestions below to get started.",
  referencedMaterials: [],
}

const ACTIVE_CONVERSATION_KEY = 'materialmind-active-conversation-id'

export default function ChatPage() {
  const { sessionId } = useSession()
  const [messages, setMessages] = useState([WELCOME_MESSAGE])
  const [conversationId, setConversationId] = useState(null)
  const [conversations, setConversations] = useState([])
  const [historyOpen, setHistoryOpen] = useState(false)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [initializing, setInitializing] = useState(true)
  const [error, setError] = useState(null)
  const scrollRef = useRef(null)

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const refreshConversationList = useCallback(() => {
    chatApi.listConversations(sessionId).then(({ data }) => setConversations(data.items)).catch(() => {})
  }, [sessionId])

  // On mount: reopen the last active conversation (if it still exists),
  // otherwise fall back to the most recent one, otherwise start fresh.
  useEffect(() => {
    let cancelled = false

    async function init() {
      try {
        const { data } = await chatApi.listConversations(sessionId)
        if (cancelled) return
        setConversations(data.items)

        const savedId = window.localStorage.getItem(ACTIVE_CONVERSATION_KEY)
        const savedIdNum = savedId ? parseInt(savedId, 10) : null
        const targetId = data.items.find((c) => c.id === savedIdNum)
          ? savedIdNum
          : data.items[0]?.id ?? null

        if (targetId) {
          await loadConversation(targetId, { silent: true })
        }
      } catch {
        // backend unreachable on first load - just show the welcome screen
      } finally {
        if (!cancelled) setInitializing(false)
      }
    }

    init()
    return () => { cancelled = true }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId])

  async function loadConversation(id, { silent } = {}) {
    if (!silent) setHistoryOpen(false)
    try {
      const { data } = await chatApi.getConversation(id)
      const loaded = data.messages.map((m) => ({
        role: m.role,
        content: m.content,
        referencedMaterials: m.referenced_materials || [],
      }))
      setMessages(loaded.length > 0 ? loaded : [WELCOME_MESSAGE])
      setConversationId(id)
      window.localStorage.setItem(ACTIVE_CONVERSATION_KEY, String(id))
    } catch {
      startNewChat()
    }
  }

  function startNewChat() {
    setMessages([WELCOME_MESSAGE])
    setConversationId(null)
    setHistoryOpen(false)
    window.localStorage.removeItem(ACTIVE_CONVERSATION_KEY)
  }

  async function handleDeleteConversation(id) {
    try {
      await chatApi.deleteConversation(id)
      setConversations((prev) => prev.filter((c) => c.id !== id))
      if (id === conversationId) startNewChat()
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleSend(text) {
    const messageText = (text ?? input).trim()
    if (!messageText || loading) return

    const newUserMessage = { role: 'user', content: messageText, referencedMaterials: [] }
    const history = messages.map((m) => ({ role: m.role, content: m.content }))

    setMessages((prev) => [...prev, newUserMessage])
    setInput('')
    setLoading(true)
    setError(null)

    try {
      const { data } = await chatApi.send(messageText, sessionId, history, conversationId)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.reply, referencedMaterials: data.referenced_materials || [] },
      ])
      if (data.conversation_id !== conversationId) {
        setConversationId(data.conversation_id)
        window.localStorage.setItem(ACTIVE_CONVERSATION_KEY, String(data.conversation_id))
      }
      refreshConversationList()
    } catch (err) {
      setError(err.message)
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: "Sorry, I couldn't process that request. Please check that the backend server is running and try again.",
          referencedMaterials: [],
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="relative flex h-full">
      <div className="mx-auto flex h-full w-full max-w-3xl flex-col">
        <div className="flex items-center justify-end px-4 pt-3">
          <button
            onClick={() => setHistoryOpen((o) => !o)}
            className="btn-ghost text-xs"
          >
            <History size={14} />
            History {conversations.length > 0 && `(${conversations.length})`}
          </button>
        </div>

        <div className="flex-1 overflow-y-auto scrollbar-thin px-4 py-4 space-y-5">
          {initializing ? (
            <LoadingSpinner label="Loading conversation…" className="py-16" />
          ) : (
            <>
              {messages.map((msg, i) => (
                <ChatMessage key={i} role={msg.role} content={msg.content} referencedMaterials={msg.referencedMaterials} />
              ))}
              {loading && (
                <div className="flex gap-3">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-brand-700 text-white">
                    <Sparkles size={16} />
                  </div>
                  <div className="rounded-2xl rounded-tl-sm bg-slate-100 dark:bg-slate-800 px-4 py-3">
                    <LoadingSpinner label="Thinking…" size={16} />
                  </div>
                </div>
              )}
              {messages.length === 1 && messages[0] === WELCOME_MESSAGE && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2">
                  {SUGGESTED_PROMPTS.map((prompt) => (
                    <button
                      key={prompt}
                      onClick={() => handleSend(prompt)}
                      className="text-left rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-850 px-4 py-3 text-sm text-slate-600 dark:text-slate-300 hover:border-brand-400 hover:bg-brand-50 dark:hover:bg-brand-950 transition-colors duration-150"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              )}
            </>
          )}
          <div ref={scrollRef} />
        </div>

        {error && (
          <div className="px-4 pb-2">
            <p className="text-xs text-rose-600 dark:text-rose-400">{error}</p>
          </div>
        )}

        <div className="border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-925 px-4 py-4">
          <div className="flex items-end gap-2 rounded-2xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 px-3 py-2 focus-within:ring-2 focus-within:ring-brand-500 focus-within:border-brand-500 transition-shadow">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask about materials, comparisons, or a product you want to build…"
              rows={1}
              className="flex-1 resize-none bg-transparent text-sm py-1.5 outline-none placeholder:text-slate-400 dark:placeholder:text-slate-500 max-h-32"
            />
            <button
              onClick={() => handleSend()}
              disabled={loading || !input.trim()}
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-brand-600 text-white hover:bg-brand-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
              aria-label="Send message"
            >
              <Send size={16} />
            </button>
          </div>
          <p className="mt-2 text-center text-[11px] text-slate-400 dark:text-slate-500">
            Conversations are saved automatically and survive page refreshes.
          </p>
        </div>
      </div>

      <ChatHistoryPanel
        open={historyOpen}
        onClose={() => setHistoryOpen(false)}
        conversations={conversations}
        activeId={conversationId}
        onSelect={loadConversation}
        onNew={startNewChat}
        onDelete={handleDeleteConversation}
      />
    </div>
  )
}
