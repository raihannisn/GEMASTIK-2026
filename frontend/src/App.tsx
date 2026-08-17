import { useState } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Sidebar from '@components/Layout/Sidebar'
import Header from '@components/Layout/Header'
import Dashboard from '@pages/Dashboard'
import AnalyzeVideo from '@pages/AnalyzeVideo'
import ModerationPanel from '@pages/ModerationPanel'
import Analytics from '@pages/Analytics'
import ModelInfo from '@pages/ModelInfo'
import LivestreamMonitor from '@pages/LivestreamMonitor'
import LivestreamViewer from '@pages/LivestreamViewer'
import LiveModerationDashboard from '@pages/LiveModerationDashboard'

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <BrowserRouter>
      <div className="flex h-screen bg-gray-100">
        <Sidebar open={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />
        <div className="flex flex-col flex-1 overflow-hidden">
          <Header onMenuClick={() => setSidebarOpen(!sidebarOpen)} />
          <main className="flex-1 overflow-auto">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/analyze" element={<AnalyzeVideo />} />
              <Route path="/moderation" element={<ModerationPanel />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/model-info" element={<ModelInfo />} />
              <Route path="/livestream/monitor" element={<LivestreamMonitor />} />
              <Route path="/livestream/viewer/:video_id" element={<LivestreamViewer />} />
              <Route path="/livestream/dashboard" element={<LiveModerationDashboard />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  )
}
