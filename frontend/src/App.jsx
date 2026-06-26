import React, { useState } from 'react'
import { Routes, Route, useLocation } from 'react-router-dom'
import Sidebar from './components/layout/Sidebar.jsx'
import Topbar from './components/layout/Topbar.jsx'
import ChatPage from './pages/ChatPage.jsx'
import ProductAnalysisPage from './pages/ProductAnalysisPage.jsx'
import ComparePage from './pages/ComparePage.jsx'
import DatabasePage from './pages/DatabasePage.jsx'
import SearchPage from './pages/SearchPage.jsx'
import MaterialDetailPage from './pages/MaterialDetailPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'
import SavedPage from './pages/SavedPage.jsx'

const PAGE_META = {
  '/': { title: 'AI Chat', subtitle: 'Ask anything about materials, products, or engineering tradeoffs' },
  '/analyze': { title: 'Product Analysis', subtitle: 'Describe a product to get material recommendations' },
  '/compare': { title: 'Compare Materials', subtitle: 'Side-by-side engineering and cost comparison' },
  '/database': { title: 'Material Database', subtitle: 'Browse the full curated materials library' },
  '/search': { title: 'Search & Filter', subtitle: 'Find materials by name or engineering requirements' },
  '/history': { title: 'Project History', subtitle: 'Your past product analyses' },
  '/saved': { title: 'Saved Analyses', subtitle: 'Bookmarked comparisons and reports' },
}

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()

  const meta =
    PAGE_META[location.pathname] ||
    (location.pathname.startsWith('/material/')
      ? { title: 'Material Profile', subtitle: 'Detailed engineering properties' }
      : { title: 'MaterialMind AI', subtitle: '' })

  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="flex flex-1 flex-col overflow-hidden">
        <Topbar onMenuClick={() => setSidebarOpen(true)} title={meta.title} subtitle={meta.subtitle} />
        <main className="flex-1 overflow-y-auto scrollbar-thin">
          <Routes>
            <Route path="/" element={<ChatPage />} />
            <Route path="/analyze" element={<ProductAnalysisPage />} />
            <Route path="/compare" element={<ComparePage />} />
            <Route path="/database" element={<DatabasePage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/material/:id" element={<MaterialDetailPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/saved" element={<SavedPage />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}
