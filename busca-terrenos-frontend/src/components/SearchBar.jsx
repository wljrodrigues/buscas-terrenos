import { useState } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Search, Loader2 } from 'lucide-react'

const SearchBar = ({ onSearch, loading }) => {
  const [searchText, setSearchText] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (searchText.trim() && !loading) {
      onSearch(searchText.trim())
    }
  }

  const handleExampleClick = (example) => {
    setSearchText(example)
  }

  const examples = [
    "Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém.",
    "Procuro um lote com acesso por estrada e até 15 km de Belém",
    "Terreno próximo a rios, seguro e com boa localização",
    "Área rural com acesso por rodovia, longe de áreas de risco"
  ]

  return (
    <div className="w-full max-w-4xl mx-auto p-6 bg-white rounded-lg shadow-lg">
      <div className="mb-4">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">
          🏠 Busca Inteligente de Terrenos
        </h1>
        <p className="text-gray-600">
          Descreva em linguagem natural o terreno que você procura
        </p>
      </div>

      <form onSubmit={handleSubmit} className="mb-4">
        <div className="flex gap-2">
          <Input
            type="text"
            placeholder="Ex: Quero um terreno próximo a rios, mas fora de áreas de risco..."
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            className="flex-1 text-base"
            disabled={loading}
          />
          <Button 
            type="submit" 
            disabled={!searchText.trim() || loading}
            className="px-6"
          >
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Search className="h-4 w-4" />
            )}
            {loading ? 'Buscando...' : 'Buscar'}
          </Button>
        </div>
      </form>

      <div className="space-y-2">
        <p className="text-sm font-medium text-gray-700">Exemplos:</p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {examples.map((example, index) => (
            <button
              key={index}
              onClick={() => handleExampleClick(example)}
              className="text-left text-sm text-blue-600 hover:text-blue-800 hover:bg-blue-50 p-2 rounded border border-blue-200 transition-colors"
              disabled={loading}
            >
              "{example}"
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

export default SearchBar

