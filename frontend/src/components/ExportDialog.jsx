import { useState } from 'react'
import { useProjectStore } from '../store/projectStore'

const FORMATS = [
  { key: 'stl', label: 'STL (3D Printing)' },
  { key: 'step', label: 'STEP (CAD)' },
  { key: 'glb', label: 'GLB (Web/Viewer)' },
]

export default function ExportDialog({ onClose }) {
  const [format, setFormat] = useState('stl')
  const [exporting, setExporting] = useState(false)
  const currentProject = useProjectStore((s) => s.currentProject)
  const stlUrl = useProjectStore((s) => s.stlUrl)

  const handleExport = () => {
    if (!currentProject) return
    setExporting(true)
    const url = `/api/export/${currentProject.id}/${format}`
    const a = document.createElement('a')
    a.href = url
    a.download = `model.${format}`
    a.click()
    setTimeout(() => setExporting(false), 1000)
  }

  if (!stlUrl) {
    return (
      <div style={overlay}>
        <div style={dialog}>
          <h3 style={{ marginBottom: 16, color: '#4fc3f7' }}>Export</h3>
          <p style={{ color: '#888', fontSize: 13 }}>Generate a model first before exporting.</p>
          <button onClick={onClose} style={closeBtn}>Close</button>
        </div>
      </div>
    )
  }

  return (
    <div style={overlay}>
      <div style={dialog}>
        <h3 style={{ marginBottom: 16, color: '#4fc3f7' }}>Export Model</h3>
        {FORMATS.map((f) => (
          <label key={f.key} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 0', cursor: 'pointer', fontSize: 13 }}>
            <input
              type="radio"
              name="format"
              value={f.key}
              checked={format === f.key}
              onChange={() => setFormat(f.key)}
            />
            {f.label}
          </label>
        ))}
        <div style={{ marginTop: 16, display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
          <button onClick={onClose} style={closeBtn}>Cancel</button>
          <button onClick={handleExport} disabled={exporting} style={actionBtn}>
            {exporting ? 'Downloading...' : 'Download'}
          </button>
        </div>
      </div>
    </div>
  )
}

const overlay = {
  position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)',
  display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100,
}
const dialog = {
  background: '#16213e', borderRadius: 10, padding: 24,
  border: '1px solid #333', minWidth: 300, color: '#e0e0e0',
}
const closeBtn = {
  padding: '6px 16px', borderRadius: 6, border: '1px solid #444',
  background: 'transparent', color: '#ccc', cursor: 'pointer', fontSize: 13,
}
const actionBtn = {
  padding: '6px 16px', borderRadius: 6, border: 'none',
  background: '#4fc3f7', color: '#000', cursor: 'pointer', fontSize: 13,
}
