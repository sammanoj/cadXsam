import { Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { Canvas, useLoader, useThree } from '@react-three/fiber'
import { OrbitControls, PerspectiveCamera, OrthographicCamera, Line } from '@react-three/drei'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader'
import * as THREE from 'three'
import { useProjectStore } from '../store/projectStore'

function Model({ url, ghost }) {
  if (!url) return null
  const geom = useLoader(STLLoader, url)
  const meshRef = useRef()

  useEffect(() => {
    if (meshRef.current) {
      const g = meshRef.current.geometry
      g.computeVertexNormals()
      const center = new THREE.Vector3()
      g.computeBoundingBox()
      g.boundingBox.getCenter(center)
      g.translate(-center.x, -center.y, -center.z)
    }
  }, [geom])

  return (
    <mesh ref={meshRef} geometry={geom}>
      <meshStandardMaterial
        color={ghost ? '#4fc3f7' : '#4fc3f7'}
        metalness={ghost ? 0 : 0.6}
        roughness={ghost ? 1 : 0.3}
        transparent={ghost}
        opacity={ghost ? 0.25 : 1}
        depthWrite={!ghost}
      />
    </mesh>
  )
}

function MeasureLine({ points }) {
  if (points.length < 2) return null
  const start = new THREE.Vector3(points[0].x, points[0].y, points[0].z)
  const end = new THREE.Vector3(points[1].x, points[1].y, points[1].z)
  const mid = new THREE.Vector3().addVectors(start, end).multiplyScalar(0.5)
  const dist = start.distanceTo(end).toFixed(1)
  const positions = new Float32Array([
    start.x, start.y, start.z,
    end.x, end.y, end.z,
  ])
  const geom = new THREE.BufferGeometry()
  geom.setAttribute('position', new THREE.BufferAttribute(positions, 3))

  return (
    <group>
      <Line geometry={geom} color="#ff5252" lineWidth={2} />
      <sprite position={mid}>
        <spriteMaterial>
          <meshBasicMaterial>
            <canvasTexture />
          </meshBasicMaterial>
        </spriteMaterial>
      </sprite>
    </group>
  )
}

function MeasureHandler({ onAddPoint }) {
  const { raycaster, scene, camera } = useThree()
  const handleClick = useCallback((e) => {
    const meshes = []
    scene.traverse((child) => { if (child.isMesh) meshes.push(child) })
    if (meshes.length === 0) return
    const intersects = raycaster.intersectObjects(meshes)
    if (intersects.length > 0) {
      const pt = intersects[0].point
      onAddPoint({ x: pt.x, y: pt.y, z: pt.z })
    }
  }, [scene, raycaster, camera, onAddPoint])
  useEffect(() => {
    window.addEventListener('click', handleClick)
    return () => window.removeEventListener('click', handleClick)
  }, [handleClick])
  return null
}

function Viewport({ stlUrl, prevStlUrl, position, cameraProps, measureMode, measurePoints, onAddPoint }) {
  return (
    <>
      <PerspectiveCamera makeDefault position={position} fov={45} />
      {measureMode && <MeasureHandler onAddPoint={onAddPoint} />}
      <ambientLight intensity={0.5} />
      <directionalLight position={[200, 300, 200]} intensity={0.8} />
      <directionalLight position={[-200, 100, -200]} intensity={0.3} />
      <gridHelper args={[200, 20, '#444', '#333']} />
      <Suspense fallback={null}>
        {prevStlUrl && prevStlUrl !== stlUrl && <Model url={prevStlUrl} ghost />}
        {stlUrl && <Model url={stlUrl} />}
      </Suspense>
      <MeasureLine points={measurePoints} />
      <OrbitControls enableDamping dampingFactor={0.15} />
    </>
  )
}

export default function Viewer3D({ view, viewportMode }) {
  const stlUrl = useProjectStore((s) => s.stlUrl)
  const prevStlUrl = useProjectStore((s) => s.prevStlUrl)
  const measureMode = useProjectStore((s) => s.measureMode)
  const measurePoints = useProjectStore((s) => s.measurePoints)
  const setMeasurePoints = useProjectStore((s) => s.setMeasurePoints)
  const [key, setKey] = useState(0)

  useEffect(() => {
    setKey((k) => k + 1)
  }, [stlUrl, viewportMode])

  const handleAddPoint = useCallback((pt) => {
    setMeasurePoints([...measurePoints.slice(-1), pt])
  }, [measurePoints, setMeasurePoints])

  if (viewportMode === 'quad') {
    const views = [
      { pos: [150, 100, 200], label: 'Perspective' },
      { pos: [0, 200, 0], label: 'Top' },
      { pos: [200, 0, 0], label: 'Right' },
      { pos: [0, 0, 200], label: 'Front' },
    ]
    return (
      <div style={{ width: '100%', height: '100%', display: 'grid', gridTemplateColumns: '1fr 1fr', gridTemplateRows: '1fr 1fr' }}>
        {views.map((v, i) => (
          <div key={i} style={{ position: 'relative' }}>
            <Canvas key={`${key}-${i}`} style={{ width: '100%', height: '100%' }} gl={{ antialias: true, toneMapping: 0 }}>
              <Viewport
                stlUrl={stlUrl}
                prevStlUrl={prevStlUrl}
                position={v.pos}
                measureMode={measureMode}
                measurePoints={i === 0 ? measurePoints : []}
                onAddPoint={handleAddPoint}
              />
            </Canvas>
            <div style={{ position: 'absolute', top: 6, left: 8, fontSize: 11, color: '#888', background: 'rgba(0,0,0,0.5)', padding: '2px 8px', borderRadius: 4 }}>{v.label}</div>
          </div>
        ))}
      </div>
    )
  }

  return (
    <Canvas key={key} style={{ width: '100%', height: '100%' }} gl={{ antialias: true, toneMapping: 0 }}>
      <Viewport
        stlUrl={stlUrl}
        prevStlUrl={prevStlUrl}
        position={[150, 100, 200]}
        measureMode={measureMode}
        measurePoints={measurePoints}
        onAddPoint={handleAddPoint}
      />
    </Canvas>
  )
}
