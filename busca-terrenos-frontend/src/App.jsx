import { useState, useEffect } from 'react'
import SearchBar from './components/SearchBar'
import MapView from './components/MapView'
import ResultsPanel from './components/ResultsPanel'
import { apiService } from './services/api'
import { Alert, AlertDescription } from '@/components/ui/alert.jsx'
import { AlertCircle, Wifi, WifiOff } from 'lucide-react'
import './App.css'

function App() {
  const [searchResults, setSearchResults] = useState(null)
  const [searchCriteria, setSearchCriteria] = useState(null)
  const [searchStats, setSearchStats] = useState(null)
  const [mapLayers, setMapLayers] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [connectionStatus, setConnectionStatus] = useState('checking')

  // Testar conexão com a API ao carregar
  useEffect(() => {
    const testarConexao = async () => {
      try {
        const resultado = await apiService.testarConexao()
        setConnectionStatus(resultado.sucesso ? 'connected' : 'disconnected')
        if (!resultado.sucesso) {
          setError(resultado.erro)
        }
      } catch (error) {
        setConnectionStatus('disconnected')
        setError('Não foi possível conectar com o servidor')
      }
    }

    testarConexao()
  }, [])

  const handleSearch = async (searchText) => {
    setLoading(true)
    setError(null)
    
    try {
      const response = await apiService.buscarTerrenos(searchText)
      
      if (response.sucesso) {
        setSearchResults(response.resultados)
        setSearchCriteria(response.criterios_processados)
        setSearchStats(response.estatisticas)
        setMapLayers(response.camadas_mapa)
        setConnectionStatus('connected')
      } else {
        throw new Error('Resposta inválida do servidor')
      }
    } catch (error) {
      setError(error.message)
      setConnectionStatus('disconnected')
      console.error('Erro na busca:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleTerrenoClick = (terreno) => {
    // Aqui poderia implementar zoom no mapa ou outras ações
    console.log('Terreno selecionado:', terreno)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header com status de conexão */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-2">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-sm font-medium text-gray-700">Status:</span>
              {connectionStatus === 'checking' && (
                <span className="flex items-center gap-1 text-sm text-yellow-600">
                  <div className="animate-spin rounded-full h-3 w-3 border-b border-yellow-600"></div>
                  Verificando conexão...
                </span>
              )}
              {connectionStatus === 'connected' && (
                <span className="flex items-center gap-1 text-sm text-green-600">
                  <Wifi className="h-3 w-3" />
                  Conectado
                </span>
              )}
              {connectionStatus === 'disconnected' && (
                <span className="flex items-center gap-1 text-sm text-red-600">
                  <WifiOff className="h-3 w-3" />
                  Desconectado
                </span>
              )}
            </div>
            
            {searchStats && (
              <div className="text-sm text-gray-600">
                {searchStats.total_encontrados} terrenos encontrados
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Conteúdo principal */}
      <div className="max-w-7xl mx-auto p-4">
        {/* Barra de busca */}
        <div className="mb-6">
          <SearchBar onSearch={handleSearch} loading={loading} />
        </div>

        {/* Alerta de erro */}
        {error && (
          <div className="mb-6">
            <Alert variant="destructive">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                {error}
                {connectionStatus === 'disconnected' && (
                  <div className="mt-2 text-sm">
                    Certifique-se de que o servidor backend está rodando em http://localhost:5001
                  </div>
                )}
              </AlertDescription>
            </Alert>
          </div>
        )}

        {/* Layout principal com mapa e resultados */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[600px]">
          {/* Painel de resultados */}
          <div className="lg:col-span-1 bg-white rounded-lg shadow-lg overflow-hidden">
            <ResultsPanel
              results={searchResults}
              criterios={searchCriteria}
              estatisticas={searchStats}
              onTerremoClick={handleTerrenoClick}
            />
          </div>

          {/* Mapa */}
          <div className="lg:col-span-2">
            <MapView
              results={searchResults}
              layers={mapLayers}
              loading={loading}
            />
          </div>
        </div>

        {/* Informações adicionais */}
        {searchCriteria && (
          <div className="mt-6 bg-white rounded-lg shadow-lg p-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-2">
              Texto Original Processado
            </h3>
            <p className="text-gray-600 italic">
              "{searchCriteria.texto_original}"
            </p>
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="mt-12 bg-white border-t">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="text-center text-sm text-gray-500">
            <p>Busca Inteligente de Terrenos - Powered by INDE APIs</p>
            <p className="mt-1">
              Dados geográficos fornecidos pela Infraestrutura Nacional de Dados Espaciais
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
