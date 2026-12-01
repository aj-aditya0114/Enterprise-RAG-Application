import { Routes, Route } from 'react-router-dom'

function App() {
  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      <Routes>
        <Route path="/" element={<div className="p-8 text-2xl font-semibold">Enterprise RAG Chatbot</div>} />
      </Routes>
    </div>
  )
}

export default App
