import { useEffect, useRef } from 'react'
import { MapContainer, TileLayer, Marker, Popup, GeoJSON, useMap } from 'react-leaflet'
import L from 'leaflet'

// Fix para ícones do Leaflet no React
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

// Ícones customizados
const createCustomIcon = (color, symbol) => {
  return L.divIcon({
    className: 'custom-marker',
    html: `
      <div style="
        background-color: ${color};
        width: 25px;
        height: 25px;
        border-radius: 50%;
        border: 2px solid white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        color: white;
        font-weight: bold;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
      ">
        ${symbol}
      </div>
    `,
    iconSize: [25, 25],
    iconAnchor: [12, 12]
  })
}

const terrenoIcon = createCustomIcon('#10b981', '🏠')
const belemIcon = createCustomIcon('#ef4444', '📍')

// Componente para ajustar o zoom do mapa
const MapController = ({ results, layers }) => {
  const map = useMap()

  useEffect(() => {
    if (results && results.length > 0) {
      // Criar bounds incluindo todos os resultados
      const bounds = L.latLngBounds()
      
      // Adicionar Belém
      bounds.extend([-1.4558, -48.5044])
      
      // Adicionar todos os terrenos
      results.forEach(terreno => {
        bounds.extend([terreno.latitude, terreno.longitude])
      })
      
      // Ajustar o mapa para mostrar todos os pontos
      map.fitBounds(bounds, { padding: [20, 20] })
    }
  }, [map, results])

  return null
}

const MapView = ({ results, layers, loading }) => {
  const mapRef = useRef()
  
  // Coordenadas de Belém
  const belemCoords = [-1.4558, -48.5044]
  
  // Posição inicial do mapa (Belém)
  const initialPosition = belemCoords
  const initialZoom = 10

  // Estilo para camadas GeoJSON
  const getLayerStyle = (layerType) => {
    switch (layerType) {
      case 'rios':
        return {
          color: '#3b82f6',
          weight: 2,
          opacity: 0.8
        }
      case 'rodovias':
        return {
          color: '#ef4444',
          weight: 3,
          opacity: 0.9
        }
      case 'areas_risco':
        return {
          color: '#dc2626',
          fillColor: '#dc2626',
          fillOpacity: 0.3,
          weight: 2,
          opacity: 0.8
        }
      default:
        return {
          color: '#6b7280',
          weight: 2,
          opacity: 0.7
        }
    }
  }

  return (
    <div className="w-full h-full bg-gray-100 rounded-lg overflow-hidden shadow-lg">
      {loading && (
        <div className="absolute top-4 left-4 z-[1000] bg-white px-3 py-2 rounded shadow-lg">
          <div className="flex items-center gap-2">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
            <span className="text-sm">Carregando mapa...</span>
          </div>
        </div>
      )}
      
      <MapContainer
        center={initialPosition}
        zoom={initialZoom}
        style={{ height: '100%', width: '100%' }}
        ref={mapRef}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        
        {/* Marcador de Belém */}
        <Marker position={belemCoords} icon={belemIcon}>
          <Popup>
            <div className="text-center">
              <h3 className="font-bold">Belém - PA</h3>
              <p className="text-sm text-gray-600">Ponto de referência</p>
            </div>
          </Popup>
        </Marker>

        {/* Camadas GeoJSON */}
        {layers && Object.entries(layers).map(([layerType, layerData]) => {
          if (layerData.geojson) {
            try {
              const geojsonData = JSON.parse(layerData.geojson)
              return (
                <GeoJSON
                  key={layerType}
                  data={geojsonData}
                  style={getLayerStyle(layerType)}
                  onEachFeature={(feature, layer) => {
                    const popupContent = `
                      <div>
                        <h4 class="font-bold">${layerType.charAt(0).toUpperCase() + layerType.slice(1)}</h4>
                        ${feature.properties ? Object.entries(feature.properties)
                          .slice(0, 3)
                          .map(([key, value]) => `<p class="text-sm"><strong>${key}:</strong> ${value}</p>`)
                          .join('') : ''}
                      </div>
                    `
                    layer.bindPopup(popupContent)
                  }}
                />
              )
            } catch (error) {
              console.error(`Erro ao renderizar camada ${layerType}:`, error)
              return null
            }
          }
          return null
        })}

        {/* Marcadores dos terrenos encontrados */}
        {results && results.map((terreno) => (
          <Marker
            key={terreno.id}
            position={[terreno.latitude, terreno.longitude]}
            icon={terrenoIcon}
          >
            <Popup>
              <div className="min-w-[200px]">
                <h3 className="font-bold text-green-700 mb-2">Terreno Encontrado</h3>
                <div className="space-y-1 text-sm">
                  <p><strong>Distância de Belém:</strong> {terreno.distancia_belem_km} km</p>
                  <p><strong>Coordenadas:</strong> {terreno.latitude.toFixed(4)}, {terreno.longitude.toFixed(4)}</p>
                  
                  {terreno.criterios_atendidos && (
                    <div className="mt-2">
                      <p className="font-medium text-gray-700">Critérios atendidos:</p>
                      <ul className="list-disc list-inside text-xs space-y-1">
                        {terreno.criterios_atendidos.proximo_rios && (
                          <li className="text-blue-600">Próximo a rios</li>
                        )}
                        {terreno.criterios_atendidos.fora_areas_risco && (
                          <li className="text-green-600">Fora de áreas de risco</li>
                        )}
                        {terreno.criterios_atendidos.acesso_rodovia && (
                          <li className="text-red-600">Acesso por rodovia</li>
                        )}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            </Popup>
          </Marker>
        ))}

        {/* Controlador do mapa */}
        <MapController results={results} layers={layers} />
      </MapContainer>
    </div>
  )
}

export default MapView

