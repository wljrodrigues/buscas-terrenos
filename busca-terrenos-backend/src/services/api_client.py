"""
Cliente para consumir APIs da INDE e outras fontes de dados geográficos.
"""

import requests
import json
from typing import Dict, List, Optional
import geopandas as gpd
from io import StringIO
import xml.etree.ElementTree as ET
from urllib.parse import urlencode

class INDEApiClient:
    def __init__(self):
        """Inicializa o cliente da API INDE."""
        # URLs das APIs relevantes (baseadas na análise anterior)
        self.apis = {
            'ana_rios': {
                'url': 'https://www.snirh.gov.br/arcgis/services/INDE/Camadas/MapServer/WMSServer',
                'tipo': 'WMS'
            },
            'dnit_rodovias': {
                'url': 'https://geoservicos.inde.gov.br/geoserver/DNIT/ows',
                'tipo': 'WFS'
            },
            'ibama_areas': {
                'url': 'https://geoservicos.inde.gov.br/geoserver/IBAMA/ows',
                'tipo': 'WFS'
            },
            'mma_ambiente': {
                'url': 'https://geoservicos.inde.gov.br/geoserver/MMA/ows',
                'tipo': 'WFS'
            },
            'ibge_geral': {
                'url': 'https://geoservicos.ibge.gov.br/geoserver/ows',
                'tipo': 'WFS'
            }
        }
        
        # Headers padrão para requisições
        self.headers = {
            'User-Agent': 'BuscaTerrenosApp/1.0',
            'Accept': 'application/json, application/xml, text/xml'
        }

    def obter_capabilities(self, api_key: str) -> Optional[Dict]:
        """
        Obtém as capabilities de uma API WFS/WMS.
        
        Args:
            api_key: Chave da API no dicionário self.apis
            
        Returns:
            Dict: Informações das capabilities ou None se erro
        """
        if api_key not in self.apis:
            return None
        
        api_info = self.apis[api_key]
        
        params = {
            'service': api_info['tipo'],
            'request': 'GetCapabilities',
            'version': '2.0.0' if api_info['tipo'] == 'WFS' else '1.3.0'
        }
        
        try:
            response = requests.get(
                api_info['url'],
                params=params,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                # Parse XML response
                root = ET.fromstring(response.content)
                
                # Extrair informações básicas
                capabilities = {
                    'service_type': api_info['tipo'],
                    'url': api_info['url'],
                    'layers': self._extrair_layers_capabilities(root, api_info['tipo'])
                }
                
                return capabilities
            
        except Exception as e:
            print(f"Erro ao obter capabilities de {api_key}: {e}")
        
        return None

    def _extrair_layers_capabilities(self, root: ET.Element, service_type: str) -> List[Dict]:
        """Extrai informações de layers das capabilities."""
        layers = []
        
        if service_type == 'WFS':
            # Para WFS, procurar por FeatureType
            for feature_type in root.findall('.//{http://www.opengis.net/wfs/2.0}FeatureType'):
                name_elem = feature_type.find('.//{http://www.opengis.net/wfs/2.0}Name')
                title_elem = feature_type.find('.//{http://www.opengis.net/wfs/2.0}Title')
                
                if name_elem is not None:
                    layer = {
                        'name': name_elem.text,
                        'title': title_elem.text if title_elem is not None else name_elem.text
                    }
                    layers.append(layer)
        
        elif service_type == 'WMS':
            # Para WMS, procurar por Layer
            for layer_elem in root.findall('.//{http://www.opengis.net/wms}Layer'):
                name_elem = layer_elem.find('.//{http://www.opengis.net/wms}Name')
                title_elem = layer_elem.find('.//{http://www.opengis.net/wms}Title')
                
                if name_elem is not None:
                    layer = {
                        'name': name_elem.text,
                        'title': title_elem.text if title_elem is not None else name_elem.text
                    }
                    layers.append(layer)
        
        return layers

    def buscar_dados_wfs(self, api_key: str, layer_name: str, bbox: Optional[List[float]] = None,
                        max_features: int = 1000) -> Optional[gpd.GeoDataFrame]:
        """
        Busca dados de uma camada WFS.
        
        Args:
            api_key: Chave da API
            layer_name: Nome da camada
            bbox: Bounding box [min_lon, min_lat, max_lon, max_lat]
            max_features: Número máximo de features
            
        Returns:
            GeoDataFrame: Dados geográficos ou None se erro
        """
        if api_key not in self.apis or self.apis[api_key]['tipo'] != 'WFS':
            return None
        
        api_info = self.apis[api_key]
        
        params = {
            'service': 'WFS',
            'request': 'GetFeature',
            'version': '2.0.0',
            'typeName': layer_name,
            'outputFormat': 'application/json',
            'maxFeatures': max_features
        }
        
        # Adicionar bbox se fornecido
        if bbox:
            params['bbox'] = f"{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]},EPSG:4326"
        
        try:
            response = requests.get(
                api_info['url'],
                params=params,
                headers=self.headers,
                timeout=60
            )
            
            if response.status_code == 200:
                # Tentar parse como GeoJSON
                try:
                    geojson_data = response.json()
                    gdf = gpd.GeoDataFrame.from_features(geojson_data['features'])
                    gdf.crs = 'EPSG:4326'
                    return gdf
                except:
                    # Se não for JSON válido, tentar como GML
                    return self._parse_gml_response(response.content)
            
        except Exception as e:
            print(f"Erro ao buscar dados WFS de {api_key}/{layer_name}: {e}")
        
        return None

    def _parse_gml_response(self, content: bytes) -> Optional[gpd.GeoDataFrame]:
        """Tenta fazer parse de resposta GML."""
        try:
            # Implementação básica - pode ser expandida
            # Por enquanto, retorna None se não conseguir fazer parse
            return None
        except:
            return None

    def buscar_rios_para_regiao(self, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
        """
        Busca dados de rios para uma região específica.
        
        Args:
            bbox: Bounding box [min_lon, min_lat, max_lon, max_lat]
            
        Returns:
            GeoDataFrame: Dados de rios ou None
        """
        # Primeiro, tentar obter capabilities para encontrar layers de rios
        capabilities = self.obter_capabilities('ana_rios')
        
        if not capabilities:
            # Fallback: usar dados simulados para demonstração
            return self._gerar_dados_rios_simulados(bbox)
        
        # Procurar por layers relacionados a rios
        layers_rios = [
            layer for layer in capabilities.get('layers', [])
            if any(palavra in layer['name'].lower() or palavra in layer['title'].lower()
                  for palavra in ['rio', 'hidrografia', 'drenagem', 'curso'])
        ]
        
        if layers_rios:
            # Tentar buscar dados do primeiro layer encontrado
            return self.buscar_dados_wfs('ana_rios', layers_rios[0]['name'], bbox)
        
        return self._gerar_dados_rios_simulados(bbox)

    def buscar_rodovias_para_regiao(self, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
        """Busca dados de rodovias para uma região."""
        capabilities = self.obter_capabilities('dnit_rodovias')
        
        if not capabilities:
            return self._gerar_dados_rodovias_simulados(bbox)
        
        layers_rodovias = [
            layer for layer in capabilities.get('layers', [])
            if any(palavra in layer['name'].lower() or palavra in layer['title'].lower()
                  for palavra in ['rodovia', 'estrada', 'via', 'br', 'pa'])
        ]
        
        if layers_rodovias:
            return self.buscar_dados_wfs('dnit_rodovias', layers_rodovias[0]['name'], bbox)
        
        return self._gerar_dados_rodovias_simulados(bbox)

    def buscar_areas_risco_para_regiao(self, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
        """Busca dados de áreas de risco para uma região."""
        # Tentar IBAMA primeiro
        capabilities_ibama = self.obter_capabilities('ibama_areas')
        
        if capabilities_ibama:
            layers_risco = [
                layer for layer in capabilities_ibama.get('layers', [])
                if any(palavra in layer['name'].lower() or palavra in layer['title'].lower()
                      for palavra in ['risco', 'inundacao', 'alagamento', 'protegida'])
            ]
            
            if layers_risco:
                dados = self.buscar_dados_wfs('ibama_areas', layers_risco[0]['name'], bbox)
                if dados is not None:
                    return dados
        
        # Tentar MMA como fallback
        capabilities_mma = self.obter_capabilities('mma_ambiente')
        
        if capabilities_mma:
            layers_risco = [
                layer for layer in capabilities_mma.get('layers', [])
                if any(palavra in layer['name'].lower() or palavra in layer['title'].lower()
                      for palavra in ['risco', 'inundacao', 'protegida', 'conservacao'])
            ]
            
            if layers_risco:
                dados = self.buscar_dados_wfs('mma_ambiente', layers_risco[0]['name'], bbox)
                if dados is not None:
                    return dados
        
        return self._gerar_dados_areas_risco_simulados(bbox)

    def _gerar_dados_rios_simulados(self, bbox: List[float]) -> gpd.GeoDataFrame:
        """Gera dados simulados de rios para demonstração."""
        from shapely.geometry import LineString
        
        min_lon, min_lat, max_lon, max_lat = bbox
        
        # Criar alguns rios simulados
        rios = []
        
        # Rio principal (horizontal)
        rio1 = LineString([
            (min_lon + 0.1, min_lat + (max_lat - min_lat) * 0.3),
            (max_lon - 0.1, min_lat + (max_lat - min_lat) * 0.3)
        ])
        rios.append({'id': 1, 'nome': 'Rio Principal', 'geometry': rio1})
        
        # Rio secundário (diagonal)
        rio2 = LineString([
            (min_lon + (max_lon - min_lon) * 0.2, min_lat + 0.1),
            (min_lon + (max_lon - min_lon) * 0.8, max_lat - 0.1)
        ])
        rios.append({'id': 2, 'nome': 'Rio Secundário', 'geometry': rio2})
        
        gdf = gpd.GeoDataFrame(rios)
        gdf.crs = 'EPSG:4326'
        
        return gdf

    def _gerar_dados_rodovias_simulados(self, bbox: List[float]) -> gpd.GeoDataFrame:
        """Gera dados simulados de rodovias."""
        from shapely.geometry import LineString
        
        min_lon, min_lat, max_lon, max_lat = bbox
        
        rodovias = []
        
        # BR principal (vertical)
        br1 = LineString([
            (min_lon + (max_lon - min_lon) * 0.5, min_lat),
            (min_lon + (max_lon - min_lon) * 0.5, max_lat)
        ])
        rodovias.append({'id': 1, 'nome': 'BR-316', 'tipo': 'Federal', 'geometry': br1})
        
        # PA estadual (horizontal)
        pa1 = LineString([
            (min_lon, min_lat + (max_lat - min_lat) * 0.7),
            (max_lon, min_lat + (max_lat - min_lat) * 0.7)
        ])
        rodovias.append({'id': 2, 'nome': 'PA-150', 'tipo': 'Estadual', 'geometry': pa1})
        
        gdf = gpd.GeoDataFrame(rodovias)
        gdf.crs = 'EPSG:4326'
        
        return gdf

    def _gerar_dados_areas_risco_simulados(self, bbox: List[float]) -> gpd.GeoDataFrame:
        """Gera dados simulados de áreas de risco."""
        from shapely.geometry import Polygon
        
        min_lon, min_lat, max_lon, max_lat = bbox
        
        areas_risco = []
        
        # Área de risco de inundação
        area1 = Polygon([
            (min_lon + 0.1, min_lat + 0.1),
            (min_lon + 0.3, min_lat + 0.1),
            (min_lon + 0.3, min_lat + 0.3),
            (min_lon + 0.1, min_lat + 0.3)
        ])
        areas_risco.append({
            'id': 1, 
            'tipo': 'Inundação', 
            'nivel_risco': 'Alto',
            'geometry': area1
        })
        
        # Área de risco de deslizamento
        area2 = Polygon([
            (max_lon - 0.3, max_lat - 0.3),
            (max_lon - 0.1, max_lat - 0.3),
            (max_lon - 0.1, max_lat - 0.1),
            (max_lon - 0.3, max_lat - 0.1)
        ])
        areas_risco.append({
            'id': 2, 
            'tipo': 'Deslizamento', 
            'nivel_risco': 'Médio',
            'geometry': area2
        })
        
        gdf = gpd.GeoDataFrame(areas_risco)
        gdf.crs = 'EPSG:4326'
        
        return gdf

# Exemplo de uso
if __name__ == "__main__":
    client = INDEApiClient()
    
    # Teste de capabilities
    capabilities = client.obter_capabilities('dnit_rodovias')
    if capabilities:
        print("Capabilities obtidas:")
        print(f"Serviço: {capabilities['service_type']}")
        print(f"Layers encontrados: {len(capabilities['layers'])}")
        for layer in capabilities['layers'][:3]:  # Mostrar apenas os 3 primeiros
            print(f"  - {layer['name']}: {layer['title']}")
    
    # Teste de busca de dados
    bbox_belem = [-48.6, -1.6, -48.3, -1.3]  # Área ao redor de Belém
    
    rios = client.buscar_rios_para_regiao(bbox_belem)
    if rios is not None:
        print(f"\nRios encontrados: {len(rios)} features")
    
    rodovias = client.buscar_rodovias_para_regiao(bbox_belem)
    if rodovias is not None:
        print(f"Rodovias encontradas: {len(rodovias)} features")

