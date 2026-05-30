import { useState } from 'react'
import Viewer3D from './components/Viewer3D'
import ChatPanel from './components/ChatPanel'
import ModelTree from './components/ModelTree'
import Toolbar from './components/Toolbar'
import ExportDialog from './components/ExportDialog'
import ProjectList from './components/ProjectList'
import { useProjectStore } from './store/projectStore'

export default function App() {
  const currentProject = useProjectStore((s) => s.currentProject)
  const theme = useProjectStore((s) => s.theme)
  const viewportMode = useProjectStore((s) => s.viewportMode)
  const [showProjects, setShowProjects] = useState(false)
  const [showExport, setShowExport] = useState(false)
  const [view, setView] = useState('perspective')

  return (
    <div data-theme={theme} style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column', background: 'var(--bg)', color: 'var(--text)' }}>
      <Toolbar
        onToggleProjects={() => setShowProjects(p => !p)}
        onExport={() => setShowExport(true)}
        onViewChange={setView}
        currentView={view}
      />
      <div style={{ flex: 1, display: 'flex', overflow: 'hidden' }}>
        {showProjects && (
          <div style={{ width: 280, borderRight: '1px solid var(--border)', overflow: 'auto', background: 'var(--surface)' }}>
            <ProjectList onSelect={() => setShowProjects(false)} />
          </div>
        )}
        <div style={{ flex: 1, position: 'relative' }}>
          <Viewer3D view={view} viewportMode={viewportMode} />
        </div>
        <div style={{ width: 350, borderLeft: '1px solid var(--border)', display: 'flex', flexDirection: 'column', background: 'var(--surface)' }}>
          <ModelTree />
          <ChatPanel />
        </div>
      </div>
      {showExport && <ExportDialog onClose={() => setShowExport(false)} />}
    </div>
  )
}
