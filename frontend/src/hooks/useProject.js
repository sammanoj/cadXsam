import { useCallback, useEffect } from 'react'
import { api } from '../services/api'
import { useProjectStore } from '../store/projectStore'

export function useProject() {
  const {
    projects, currentProject, messages,
    setProjects, setCurrentProject, setMessages, addMessage,
    setStlUrl, setGeneratedCode, setLoading, setError,
  } = useProjectStore()

  const loadProjects = useCallback(async () => {
    try {
      const list = await api.listProjects()
      setProjects(list)
    } catch (e) {
      setError(e.message)
    }
  }, [])

  const selectProject = useCallback(async (id) => {
    try {
      const project = await api.getProject(id)
      setCurrentProject(project)
      setMessages([])
      setStlUrl(null)
      setGeneratedCode('')
    } catch (e) {
      setError(e.message)
    }
  }, [])

  const createProject = useCallback(async (name, description = '') => {
    try {
      const project = await api.createProject(name, description)
      await loadProjects()
      await selectProject(project.id)
      return project
    } catch (e) {
      setError(e.message)
    }
  }, [])

  const deleteProject = useCallback(async (id) => {
    try {
      await api.deleteProject(id)
      if (currentProject?.id === id) {
        setCurrentProject(null)
        setMessages([])
        setStlUrl(null)
        setGeneratedCode('')
      }
      await loadProjects()
    } catch (e) {
      setError(e.message)
    }
  }, [currentProject?.id])

  const sendPrompt = useCallback(async (promptText) => {
    if (!promptText.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await api.sendPrompt(promptText, currentProject?.id)
      addMessage({
        id: res.message_id,
        prompt: res.prompt,
        generated_code: res.generated_code,
        stl_path: res.stl_url,
        error: res.error,
      })
      if (res.stl_url) setStlUrl(res.stl_url)
      if (res.generated_code) setGeneratedCode(res.generated_code)
      if (res.error) setError(res.error)
      if (res.project_id && !currentProject) {
        const project = await api.getProject(res.project_id)
        setCurrentProject(project)
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [currentProject?.id])

  useEffect(() => { loadProjects() }, [])

  return {
    projects, currentProject, messages,
    loadProjects, selectProject, createProject, deleteProject, sendPrompt,
  }
}
