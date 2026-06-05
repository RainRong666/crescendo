import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Layout } from '@/components/layout/Layout'
import { HomePage } from '@/pages/HomePage'
import { ResultsPage } from '@/pages/ResultsPage'
import { TracePage } from '@/pages/TracePage'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/attacks/:jobId" element={<ResultsPage />} />
          <Route path="/attacks/:jobId/trace" element={<TracePage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App
