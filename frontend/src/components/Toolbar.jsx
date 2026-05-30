import { useProjectStore } from '../store/projectStore'

export default function Toolbar({ onToggleProjects, onExport, onViewChange, currentView }) {
  const theme = useProjectStore((s) => s.theme)
  const toggleTheme = useProjectStore((s) => s.toggleTheme)
  const viewportMode = useProjectStore((s) => s.viewportMode)
  const setViewportMode = useProjectStore((s) => s.setViewportMode)
  const measureMode = useProjectStore((s) => s.measureMode)
  const toggleMeasure = useProjectStore((s) => s.toggleMeasure)
  const isLight = theme === 'light'

  return (
    <div style={{
      display: 'flex', alignItems: 'center', gap: 8, padding: '6px 12px',
      background: 'var(--surface2)', borderBottom: '1px solid var(--border)',
      fontSize: 13, minHeight: 40,
    }}>
      <span style={{ fontWeight: 700, fontSize: 15, color: 'var(--accent)', marginRight: 12 }}>
        cadXsam
      </span>

      <button onClick={onToggleProjects} style={btnStyle}>Projects</button>

      <div style={{ width: 1, height: 20, background: 'var(--border)', margin: '0 8px' }} />

      <button
        onClick={() => onViewChange('perspective')}
        style={{ ...btnStyle, background: currentView === 'perspective' ? 'var(--accent)' : 'transparent',
                 color: currentView === 'perspective' ? '#000' : 'var(--text)' }}
      >Perspective</button>
      <button
        onClick={() => onViewChange('orthographic')}
        style={{ ...btnStyle, background: currentView === 'orthographic' ? 'var(--accent)' : 'transparent',
                 color: currentView === 'orthographic' ? '#000' : 'var(--text)' }}
      >Orthographic</button>

      <div style={{ width: 1, height: 20, background: 'var(--border)', margin: '0 8px' }} />

      <button
        onClick={() => setViewportMode(viewportMode === 'single' ? 'quad' : 'single')}
        style={{ ...btnStyle, background: viewportMode === 'quad' ? 'var(--accent)' : 'transparent',
                 color: viewportMode === 'quad' ? '#000' : 'var(--text)' }}
      >{viewportMode === 'single' ? 'Quad View' : 'Single View'}</button>

      <button
        onClick={toggleMeasure}
        style={{ ...btnStyle, background: measureMode ? 'var(--error)' : 'transparent',
                 color: measureMode ? '#fff' : 'var(--text)' }}
      >{measureMode ? 'Measuring...' : 'Measure'}</button>

      <div style={{ flex: 1 }} />

      <button
        onClick={toggleTheme}
        style={btnStyle}
        title={isLight ? 'Dark mode' : 'Light mode'}
      >{isLight ? 'Dark' : 'Light'}</button>

      <button onClick={onExport} style={btnStyle}>Export</button>
    </div>
  )
}

const btnStyle = {
  padding: '4px 12px', borderRadius: 4, border: '1px solid var(--border)',
  background: 'transparent', color: 'var(--text)', cursor: 'pointer',
  fontSize: 12, fontFamily: 'inherit',
}
