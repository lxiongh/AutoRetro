import { useState, useEffect, useRef } from 'react'
import './App.css'

const API_BASE = '/api'
const WS_BASE = `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}`

function App() {
  const [screenFrame, setScreenFrame] = useState(null)
  const [templates, setTemplates] = useState([])
  const [running, setRunning] = useState(false)
  const [interval, setInterval] = useState(2)
  const [selectedTemplate, setSelectedTemplate] = useState('')
  const wsScreenRef = useRef(null)
  const wsControlRef = useRef(null)

  // WebSocket 屏幕预览
  useEffect(() => {
    const connectScreen = () => {
      const ws = new WebSocket(`${WS_BASE}/ws/screen`)
      ws.onmessage = (e) => {
        const msg = JSON.parse(e.data)
        if (msg.type === 'frame') setScreenFrame(msg.data)
      }
      ws.onclose = () => setTimeout(connectScreen, 3000)
      ws.onerror = () => ws.close()
      wsScreenRef.current = ws
    }
    connectScreen()
    return () => wsScreenRef.current?.close()
  }, [])

  // WebSocket 控制
  useEffect(() => {
    const ws = new WebSocket(`${WS_BASE}/ws/control`)
    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data)
      if (msg.type === 'status') setRunning(msg.running)
    }
    wsControlRef.current = ws
    return () => ws.close()
  }, [])

  // 加载模板列表
  useEffect(() => {
    fetch(`${API_BASE}/templates`)
      .then(r => r.json())
      .then(d => setTemplates(d.templates || []))
      .catch(() => setTemplates([]))
  }, [])

  const handleStart = () => {
    if (wsControlRef.current?.readyState === WebSocket.OPEN) {
      wsControlRef.current.send(JSON.stringify({
        command: 'start',
        config: {
          template: selectedTemplate || null,
          interval: Number(interval)
        }
      }))
    }
  }

  const handleStop = () => {
    wsControlRef.current?.send(JSON.stringify({ command: 'stop' }))
  }

  const handleScreenClick = (e) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = Math.round((e.clientX - rect.left) / rect.width * (e.currentTarget.naturalWidth || rect.width))
    const y = Math.round((e.clientY - rect.top) / rect.height * (e.currentTarget.naturalHeight || rect.height))
    fetch(`${API_BASE}/click?x=${x}&y=${y}`, { method: 'POST' })
  }

  return (
    <div className="app">
      <header className="header">
        <h1>AI 游戏自动化</h1>
        <p className="subtitle">屏幕识别 · 自动点击 · 实时预览</p>
      </header>

      <main className="main">
        <section className="preview-card">
          <div className="card-header">
            <h2>实时屏幕</h2>
            <span className={`status-badge ${running ? 'running' : 'idle'}`}>
              {running ? '运行中' : '已停止'}
            </span>
          </div>
          <div className="preview-wrap">
            {screenFrame ? (
              <img
                src={`data:image/jpeg;base64,${screenFrame}`}
                alt="屏幕预览"
                className="preview-img"
                onClick={handleScreenClick}
              />
            ) : (
              <div className="preview-placeholder">
                <span>连接中...</span>
              </div>
            )}
          </div>
          <p className="hint">点击画面可手动触发点击</p>
        </section>

        <section className="control-card">
          <h2>自动化控制</h2>
          <div className="control-form">
            <div className="field">
              <label>目标模板</label>
              <select
                value={selectedTemplate}
                onChange={e => setSelectedTemplate(e.target.value)}
              >
                <option value="">无（点击屏幕中心）</option>
                {templates.map(t => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>点击间隔 (秒)</label>
              <input
                type="number"
                min="0.5"
                max="60"
                step="0.5"
                value={interval}
                onChange={e => setInterval(e.target.value)}
              />
            </div>
            <div className="actions">
              <button
                className="btn btn-start"
                onClick={handleStart}
                disabled={running}
              >
                启动
              </button>
              <button
                className="btn btn-stop"
                onClick={handleStop}
                disabled={!running}
              >
                停止
              </button>
            </div>
          </div>
          <div className="tips">
            <p>将 PNG 模板放入 <code>backend/templates/</code> 目录即可识别</p>
          </div>
        </section>
      </main>
    </div>
  )
}

export default App
