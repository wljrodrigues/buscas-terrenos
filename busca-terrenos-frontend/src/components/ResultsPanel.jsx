import { MapPin, CheckCircle, XCircle, Navigation } from 'lucide-react'
import { Button } from '@/components/ui/button.jsx'

const ResultsPanel = ({ results, criterios, estatisticas, onTerremoClick }) => {
  if (!results || results.length === 0) {
    return (
      <div className="w-full h-full flex items-center justify-center text-gray-500">
        <div className="text-center">
          <MapPin className="h-12 w-12 mx-auto mb-4 text-gray-300" />
          <p className="text-lg font-medium">Nenhum resultado ainda</p>
          <p className="text-sm">Faça uma busca para ver os terrenos disponíveis</p>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full h-full flex flex-col">
      {/* Header com estatísticas */}
      <div className="p-4 border-b bg-gray-50">
        <h2 className="text-xl font-bold text-gray-800 mb-2">
          Resultados da Busca
        </h2>
        
        {criterios && (
          <div className="mb-3">
            <p className="text-sm text-gray-600 mb-2">Critérios processados:</p>
            <div className="flex flex-wrap gap-2">
              {criterios.proximidade_rios && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-blue-100 text-blue-800">
                  <CheckCircle className="h-3 w-3 mr-1" />
                  Próximo a rios
                </span>
              )}
              {criterios.evitar_areas_risco && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-green-100 text-green-800">
                  <CheckCircle className="h-3 w-3 mr-1" />
                  Fora de áreas de risco
                </span>
              )}
              {criterios.acesso_rodovia && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-red-100 text-red-800">
                  <CheckCircle className="h-3 w-3 mr-1" />
                  Acesso por rodovia
                </span>
              )}
              {criterios.distancia_maxima_km && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-purple-100 text-purple-800">
                  <Navigation className="h-3 w-3 mr-1" />
                  Até {criterios.distancia_maxima_km} km
                </span>
              )}
            </div>
          </div>
        )}

        {estatisticas && (
          <div className="text-sm text-gray-600">
            <p><strong>{estatisticas.total_encontrados}</strong> terrenos encontrados</p>
            {estatisticas.dados_utilizados && (
              <div className="mt-1">
                <span>Dados: </span>
                {estatisticas.dados_utilizados.rios && <span className="text-blue-600">Rios </span>}
                {estatisticas.dados_utilizados.rodovias && <span className="text-red-600">Rodovias </span>}
                {estatisticas.dados_utilizados.areas_risco && <span className="text-green-600">Áreas de Risco</span>}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Lista de resultados */}
      <div className="flex-1 overflow-y-auto">
        <div className="space-y-2 p-4">
          {results.slice(0, 20).map((terreno, index) => (
            <div
              key={terreno.id}
              className="border rounded-lg p-3 hover:bg-gray-50 cursor-pointer transition-colors"
              onClick={() => onTerremoClick && onTerremoClick(terreno)}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <MapPin className="h-4 w-4 text-green-600" />
                    <span className="font-medium text-gray-800">
                      Terreno #{index + 1}
                    </span>
                    <span className="text-sm text-gray-500">
                      {terreno.distancia_belem_km} km de Belém
                    </span>
                  </div>
                  
                  <div className="text-xs text-gray-600 mb-2">
                    Lat: {terreno.latitude.toFixed(4)}, Lng: {terreno.longitude.toFixed(4)}
                  </div>

                  {terreno.criterios_atendidos && (
                    <div className="flex flex-wrap gap-1">
                      {terreno.criterios_atendidos.proximo_rios && (
                        <span className="inline-flex items-center px-1.5 py-0.5 rounded text-xs bg-blue-100 text-blue-700">
                          <CheckCircle className="h-2.5 w-2.5 mr-1" />
                          Rio
                        </span>
                      )}
                      {terreno.criterios_atendidos.fora_areas_risco && (
                        <span className="inline-flex items-center px-1.5 py-0.5 rounded text-xs bg-green-100 text-green-700">
                          <CheckCircle className="h-2.5 w-2.5 mr-1" />
                          Seguro
                        </span>
                      )}
                      {terreno.criterios_atendidos.acesso_rodovia && (
                        <span className="inline-flex items-center px-1.5 py-0.5 rounded text-xs bg-red-100 text-red-700">
                          <CheckCircle className="h-2.5 w-2.5 mr-1" />
                          Rodovia
                        </span>
                      )}
                    </div>
                  )}
                </div>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={(e) => {
                    e.stopPropagation()
                    onTerremoClick && onTerremoClick(terreno)
                  }}
                >
                  Ver no Mapa
                </Button>
              </div>
            </div>
          ))}

          {results.length > 20 && (
            <div className="text-center py-4 text-gray-500">
              <p className="text-sm">
                Mostrando os primeiros 20 de {results.length} resultados
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default ResultsPanel

