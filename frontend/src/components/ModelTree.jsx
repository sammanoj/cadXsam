import { useProjectStore } from '../store/projectStore'

export default function ModelTree() {
  const { messages, generatedCode } = useProjectStore()

  return (
    <div style={{ borderBottom: '1px solid #333', minHeight: 120, maxHeight: 200, display: 'flex', flexDirection: 'column' }}>
      <div style={{ padding: '8px 12px', fontSize: 12, fontWeight: 600, color: '#888', borderBottom: '1px solid #333' }}>
        Operations ({messages.length})
      </div>
      <div style={{ flex: 1, overflow: 'auto', padding: '4px 0' }}>
        {messages.length === 0 && (
          <div style={{ color: '#666', fontSize: 12, fontStyle: 'italic', padding: '12px 16px' }}>
            No operations yet
          </div>
        )}
        {messages.map((msg, i) => (
          <div
            key={msg.id}
            style={{
              padding: '4px 16px', fontSize: 12, cursor: 'pointer',
              borderLeft: msg.error ? '2px solid #ef5350' : '2px solid #4fc3f7',
              margin: '2px 8px', borderRadius: '0 4px 4px 0',
              background: i === messages.length - 1 ? '#1a1a3e' : 'transparent',
            }}
            title={msg.generated_code || ''}
          >
            <div style={{ color: '#ccc', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {msg.prompt}
            </div>
            {msg.error && <div style={{ color: '#ef5350', fontSize: 11 }}>{msg.error}</div>}
          </div>
        ))}
      </div>
    </div>
  )
}
