import { useEffect, useRef, useCallback } from 'react'
import { useProjectStore } from '../store/projectStore'

export function useWebSocket() {
  const wsRef = useRef(null)
  const { currentProject, addMessage, setStlUrl, setGeneratedCode, setLoading, setError } = useProjectStore()

  const connect = useCallback(() => {
    if (!currentProject) return
    const ws = new WebSocket(`ws://${window.location.host}/ws/${currentProject.id}`)
    wsRef.current = ws

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      addMessage(data)
      if (data.stl_url) setStlUrl(data.stl_url)
      if (data.generated_code) setGeneratedCode(data.generated_code)
      if (data.error) setError(data.error)
      setLoading(false)
    }

    ws.onclose = () => {
      wsRef.current = null
    }

    ws.onerror = () => {
      setError('WebSocket connection failed')
      setLoading(false)
    }
  }, [currentProject?.id])

  useEffect(() => {
    connect()
    return () => {
      if (wsRef.current) wsRef.current.close()
    }
  }, [connect])

  const send = useCallback((prompt) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      setLoading(true)
      setError(null)
      wsRef.current.send(JSON.stringify({ prompt }))
    }
  }, [])

  return { send, connected: wsRef.current?.readyState === WebSocket.OPEN }
}
