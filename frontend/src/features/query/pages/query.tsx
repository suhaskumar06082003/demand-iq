import { useState, useRef, useEffect } from 'react'
import { api } from '../../../shared/api/client'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  source?: string
  provider?: string
  timestamp: string
}

const EXAMPLE_QUESTIONS = [
  'What is the sales performance of Thums Up in Bengaluru?',
  'Which pincodes in Karnataka have the highest untapped demand?',
  'Why is coverage low in Lucknow for snacks?',
  'Where should I expand distribution next quarter?',
  'Compare competitor performance in Hyderabad personal care',
]

export default function QueryPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: `Hello! I'm your DemandIQ AI assistant. Ask me anything about FMCG demand, gaps, competitors, or distribution across India.\n\nI can answer questions like:\n• "What is the demand gap for Amul Milk in Chennai?"\n• "Which regions have the highest opportunity value?"\n• "Why is Lucknow underperforming for snacks?"`,
      timestamp: new Date().toISOString(),
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function sendMessage(question: string) {
    if (!question.trim() || loading) return

    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: question,
      timestamp: new Date().toISOString(),
    }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const { data } = await api.post('/query/', { question })
      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.answer,
        source: data.source,
        provider: data.provider,
        timestamp: data.timestamp ?? new Date().toISOString(),
      }
      setMessages(prev => [...prev, assistantMsg])
    } catch {
      setMessages(prev => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: 'Sorry, I encountered an error processing your question. Please try again.',
          timestamp: new Date().toISOString(),
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    sendMessage(input)
  }

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 0 }}>
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 0, paddingBottom: 16 }}>
        <div className="eyebrow">AI Intelligence</div>
        <h1>Demand Query Engine</h1>
        <p>Ask any question about FMCG demand, distribution gaps, or competitive positioning across India</p>
      </div>

      <div style={{ display: 'flex', gap: 20, flex: 1, minHeight: 0 }}>
        {/* Chat Panel */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
          {/* Messages */}
          <div
            className="card"
            style={{
              flex: 1,
              overflowY: 'auto',
              padding: 20,
              display: 'flex',
              flexDirection: 'column',
              gap: 16,
              minHeight: 420,
              maxHeight: 520,
            }}
          >
            {messages.map(msg => (
              <div
                key={msg.id}
                style={{
                  display: 'flex',
                  flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
                  gap: 10,
                  alignItems: 'flex-start',
                }}
              >
                {/* Avatar */}
                <div
                  style={{
                    width: 32,
                    height: 32,
                    borderRadius: '50%',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 14,
                    flexShrink: 0,
                    background: msg.role === 'user' ? 'var(--blue-500)' : 'var(--surface-2)',
                    color: msg.role === 'user' ? '#fff' : 'var(--text-primary)',
                  }}
                >
                  {msg.role === 'user' ? 'U' : '◈'}
                </div>

                {/* Bubble */}
                <div
                  style={{
                    maxWidth: '80%',
                    padding: '10px 14px',
                    borderRadius: msg.role === 'user' ? '12px 4px 12px 12px' : '4px 12px 12px 12px',
                    background: msg.role === 'user' ? 'var(--blue-500)' : 'var(--surface-2)',
                    color: msg.role === 'user' ? '#fff' : 'var(--text-primary)',
                    fontSize: '0.875rem',
                    lineHeight: 1.7,
                    whiteSpace: 'pre-wrap',
                  }}
                >
                  {msg.content}
                  {msg.role === 'assistant' && msg.provider && (
                    <div
                      style={{
                        marginTop: 6,
                        fontSize: '0.7rem',
                        opacity: 0.55,
                        textAlign: 'right',
                      }}
                    >
                      {msg.source === 'mock' ? '⚙ mock' : `✦ ${msg.provider}`}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {/* Loading indicator */}
            {loading && (
              <div style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
                <div
                  style={{
                    width: 32, height: 32, borderRadius: '50%',
                    background: 'var(--surface-2)', display: 'flex',
                    alignItems: 'center', justifyContent: 'center', fontSize: 14,
                  }}
                >
                  ◈
                </div>
                <div
                  style={{
                    padding: '12px 16px', borderRadius: '4px 12px 12px 12px',
                    background: 'var(--surface-2)', display: 'flex', gap: 6, alignItems: 'center',
                  }}
                >
                  <div className="spinner" style={{ width: 14, height: 14 }} />
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Analysing demand data...</span>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input */}
          <form onSubmit={handleSubmit} style={{ display: 'flex', gap: 10, marginTop: 12 }}>
            <input
              className="form-input"
              style={{ flex: 1, margin: 0 }}
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="Ask about demand, gaps, competitors... (e.g. What is the gap for Lay's in Mumbai?)"
              disabled={loading}
            />
            <button
              className="btn btn-primary"
              type="submit"
              disabled={loading || !input.trim()}
              style={{ whiteSpace: 'nowrap' }}
            >
              {loading ? 'Analysing...' : 'Ask →'}
            </button>
          </form>
        </div>

        {/* Sidebar — Example Questions */}
        <div style={{ width: 280, flexShrink: 0 }}>
          <div className="card">
            <div className="card-title" style={{ marginBottom: 12 }}>Example Questions</div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {EXAMPLE_QUESTIONS.map((q, i) => (
                <button
                  key={i}
                  onClick={() => sendMessage(q)}
                  disabled={loading}
                  style={{
                    background: 'var(--surface-1)',
                    border: '1px solid var(--border)',
                    borderRadius: 8,
                    padding: '8px 12px',
                    textAlign: 'left',
                    cursor: 'pointer',
                    fontSize: '0.78rem',
                    color: 'var(--text-secondary)',
                    lineHeight: 1.4,
                    transition: 'background 0.15s',
                  }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'var(--surface-2)')}
                  onMouseLeave={e => (e.currentTarget.style.background = 'var(--surface-1)')}
                >
                  {q}
                </button>
              ))}
            </div>

            <div style={{ marginTop: 20, padding: '12px', background: 'var(--surface-1)', borderRadius: 8, border: '1px solid var(--border)' }}>
              <div style={{ fontSize: '0.75rem', color: 'var(--blue-400)', fontWeight: 600, marginBottom: 6 }}>
                Output format
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
                📍 WHERE — exact region<br />
                📊 WHAT — demand numbers<br />
                ⚠️ WHY — root causes<br />
                ✅ DO — specific actions<br />
                💰 IMPACT — revenue effect
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
