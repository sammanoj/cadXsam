import { useState, useRef, useEffect } from 'react'
import { useProject } from '../hooks/useProject'
import { useProjectStore } from '../store/projectStore'

export default function ChatPanel() {
  const [input, setInput] = useState('')
  const { messages, loading, error } = useProjectStore()
  const { sendPrompt } = useProject()
  const listRef = useRef(null)

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight
    }
  }, [messages])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!input.trim() || loading) return
    sendPrompt(input.trim())
    setInput('')
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', borderTop: '1px solid #333', minHeight: 0 }}>
      <div style={{ padding: '8px 12px', fontSize: 12, fontWeight: 600, color: '#888', borderBottom: '1px solid #333' }}>
        Prompt
      </div>
      <div ref={listRef} style={{ flex: 1, overflow: 'auto', padding: '8px 12px', fontSize: 13 }}>
        {messages.length === 0 && (
          <div style={{ color: '#666', fontStyle: 'italic', padding: 16, textAlign: 'center' }}>
            Describe what you want to build...
          </div>
        )}
        {messages.map((msg) => (
          <div key={msg.id} style={{ marginBottom: 12 }}>
            <div style={{ color: '#4fc3f7', marginBottom: 4 }}>
              <span style={{ fontSize: 11, color: '#666' }}>&gt;</span> {msg.prompt}
            </div>
            {msg.error && (
              <div style={{ color: '#ef5350', fontSize: 12, marginTop: 4 }}>{msg.error}</div>
            )}
          </div>
        ))}
        {loading && (
          <div style={{ color: '#888', fontStyle: 'italic', fontSize: 12 }}>
            Generating...
          </div>
        )}
        {error && !loading && (
          <div style={{ color: '#ef5350', fontSize: 12 }}>{error}</div>
        )}
      </div>
      <form onSubmit={handleSubmit} style={{ padding: '8px 12px', borderTop: '1px solid #333' }}>
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Describe a 3D model..."
          rows={2}
          disabled={loading}
          style={{
            width: '100%', resize: 'none', padding: '8px 10px', borderRadius: 6,
            border: '1px solid #444', background: '#0f3460', color: '#e0e0e0',
            fontSize: 13, fontFamily: 'inherit', outline: 'none',
          }}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          style={{
            marginTop: 6, padding: '6px 16px', borderRadius: 6, border: 'none',
            background: loading ? '#333' : '#4fc3f7', color: '#fff',
            fontSize: 13, cursor: loading ? 'default' : 'pointer', float: 'right',
          }}
        >
          {loading ? 'Generating...' : 'Generate'}
        </button>
      </form>
    </div>
  )
}
