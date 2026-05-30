import { useState } from 'react'
import { useProject } from '../hooks/useProject'

export default function ProjectList({ onSelect }) {
  const { projects, currentProject, selectProject, createProject, deleteProject } = useProject()
  const [newName, setNewName] = useState('')
  const [creating, setCreating] = useState(false)

  const handleCreate = async () => {
    if (!newName.trim()) return
    await createProject(newName.trim())
    setNewName('')
    setCreating(false)
    onSelect()
  }

  const handleSelect = (id) => {
    selectProject(id)
    onSelect()
  }

  return (
    <div style={{ padding: 12 }}>
      <div style={{ fontSize: 14, fontWeight: 600, color: '#4fc3f7', marginBottom: 12 }}>
        Projects
      </div>

      {creating && (
        <div style={{ marginBottom: 12 }}>
          <input
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
            placeholder="Project name..."
            autoFocus
            style={{
              width: '100%', padding: '6px 8px', borderRadius: 4, border: '1px solid #444',
              background: '#0f3460', color: '#e0e0e0', fontSize: 12, outline: 'none',
              marginBottom: 6,
            }}
          />
          <div style={{ display: 'flex', gap: 4 }}>
            <button onClick={handleCreate} style={smBtn}>Create</button>
            <button onClick={() => setCreating(false)} style={{ ...smBtn, background: 'transparent', border: '1px solid #444' }}>Cancel</button>
          </div>
        </div>
      )}

      {!creating && (
        <button onClick={() => setCreating(true)} style={{ ...smBtn, width: '100%', marginBottom: 12 }}>
          + New Project
        </button>
      )}

      {projects.length === 0 && (
        <div style={{ color: '#666', fontSize: 12, fontStyle: 'italic' }}>No projects yet</div>
      )}

      {projects.map((p) => (
        <div
          key={p.id}
          onClick={() => handleSelect(p.id)}
          style={{
            padding: '8px 10px', borderRadius: 6, cursor: 'pointer', marginBottom: 4,
            background: currentProject?.id === p.id ? '#0f3460' : 'transparent',
            border: currentProject?.id === p.id ? '1px solid #4fc3f7' : '1px solid transparent',
            fontSize: 12,
          }}
        >
          <div style={{ color: '#e0e0e0', fontWeight: 500 }}>{p.name}</div>
          <div style={{ color: '#888', fontSize: 11 }}>{p.message_count} messages</div>
        </div>
      ))}
    </div>
  )
}

const smBtn = {
  padding: '4px 12px', borderRadius: 4, border: 'none',
  background: '#4fc3f7', color: '#000', cursor: 'pointer', fontSize: 12,
}
