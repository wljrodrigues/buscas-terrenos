"""
Serviço de processamento geoespacial para análise de terrenos.
"""

import json
from typing import Dict, List, Tuple, Optional
import geopandas as gpd
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union
import pandas as pd
import math

class GeoService:
    def __init__(self):
        """Inicializa o serviço geoespacial."""
        # Coordenadas de Belém (centro aproximado)
        self.belem_coords = (-48.5044, -1.4558)  # (longitude, latitude)
        
        # Raio da Terra em km
        self.earth_radius_km = 6371.0

    def calcular_distancia_haversine(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """
        Calcula a distância entre duas coordenadas usando a fórmula de Haversine.
        
        Args:
            coord1: Tupla (longitude, latitude) do primeiro ponto
            coord2: Tupla (longitude, latitude) do segundo ponto
            
        Returns:
            float: Distância em quilômetros
        """
        lon1, lat1 = coord1
        lon2, lat2 = coord2
        
        # Converter graus para radianos
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
        # Fórmula de Haversine
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return self.earth_radius_km * c

    def criar_buffer_circular(self, centro: Tuple[float, float], raio_km: float) -> Polygon:
        """
        Cria um buffer circular aproximado em coordenadas geográficas.
        
        Args:
            centro: Tupla (longitude, latitude) do centro
            raio_km: Raio em quilômetros
            
        Returns:
            Polygon: Polígono representando o buffer
        """
        lon, lat = centro
        
        # Aproximação: 1 grau ≈ 111 km
        # Ajuste para latitude (os graus de longitude ficam menores próximo aos polos)
        lat_rad = math.radians(lat)
        km_per_degree_lat = 111.0
        km_per_degree_lon = 111.0 * math.cos(lat_rad)
        
        delta_lat = raio_km / km_per_degree_lat
        delta_lon = raio_km / km_per_degree_lon
        
        # Criar um círculo aproximado com 16 pontos
        pontos = []
        for i in range(16):
            angulo = 2 * math.pi * i / 16
            ponto_lat = lat + delta_lat * math.sin(angulo)
            ponto_lon = lon + delta_lon * math.cos(angulo)
            pontos.append((ponto_lon, ponto_lat))
        
        return Polygon(pontos)

    def filtrar_por_distancia_belem(self, geometrias: gpd.GeoDataFrame, distancia_maxima_km: float) -> gpd.GeoDataFrame:
        """
        Filtra geometrias por distância máxima de Belém.
        
        Args:
            geometrias: GeoDataFrame com as geometrias
            distancia_maxima_km: Distância máxima em km
            
        Returns:
            GeoDataFrame: Geometrias filtradas
        """
        if geometrias.empty:
            return geometrias
        
        # Criar buffer ao redor de Belém
        buffer_belem = self.criar_buffer_circular(self.belem_coords, distancia_maxima_km)
        
        # Filtrar geometrias que intersectam com o buffer
        geometrias_filtradas = geometrias[geometrias.geometry.intersects(buffer_belem)]
        
        return geometrias_filtradas

    def calcular_proximidade_rios(self, pontos: gpd.GeoDataFrame, rios: gpd.GeoDataFrame, 
                                 distancia_maxima_m: float = 1000) -> gpd.GeoDataFrame:
        """
        Calcula quais pontos estão próximos a rios.
        
        Args:
            pontos: GeoDataFrame com pontos de interesse
            rios: GeoDataFrame com geometrias de rios
            distancia_maxima_m: Distância máxima em metros
            
        Returns:
            GeoDataFrame: Pontos próximos a rios
        """
        if pontos.empty or rios.empty:
            return gpd.GeoDataFrame()
        
        # Criar buffer ao redor dos rios
        rios_buffer = rios.copy()
        rios_buffer['geometry'] = rios.geometry.buffer(distancia_maxima_m / 111000)  # Aproximação para graus
        
        # Unir todos os buffers em uma única geometria
        buffer_unido = unary_union(rios_buffer.geometry)
        
        # Filtrar pontos que intersectam com os buffers dos rios
        pontos_proximos = pontos[pontos.geometry.intersects(buffer_unido)]
        
        return pontos_proximos

    def filtrar_areas_risco(self, pontos: gpd.GeoDataFrame, areas_risco: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """
        Remove pontos que estão em áreas de risco.
        
        Args:
            pontos: GeoDataFrame com pontos de interesse
            areas_risco: GeoDataFrame com áreas de risco
            
        Returns:
            GeoDataFrame: Pontos fora de áreas de risco
        """
        if pontos.empty:
            return pontos
        
        if areas_risco.empty:
            return pontos
        
        # Unir todas as áreas de risco
        areas_risco_unidas = unary_union(areas_risco.geometry)
        
        # Filtrar pontos que NÃO intersectam com áreas de risco
        pontos_seguros = pontos[~pontos.geometry.intersects(areas_risco_unidas)]
        
        return pontos_seguros

    def verificar_acesso_rodovia(self, pontos: gpd.GeoDataFrame, rodovias: gpd.GeoDataFrame,
                                distancia_maxima_m: float = 2000) -> gpd.GeoDataFrame:
        """
        Verifica quais pontos têm acesso a rodovias.
        
        Args:
            pontos: GeoDataFrame com pontos de interesse
            rodovias: GeoDataFrame com geometrias de rodovias
            distancia_maxima_m: Distância máxima em metros
            
        Returns:
            GeoDataFrame: Pontos com acesso a rodovias
        """
        if pontos.empty or rodovias.empty:
            return gpd.GeoDataFrame()
        
        # Criar buffer ao redor das rodovias
        rodovias_buffer = rodovias.copy()
        rodovias_buffer['geometry'] = rodovias.geometry.buffer(distancia_maxima_m / 111000)  # Aproximação para graus
        
        # Unir todos os buffers
        buffer_unido = unary_union(rodovias_buffer.geometry)
        
        # Filtrar pontos que intersectam com os buffers das rodovias
        pontos_com_acesso = pontos[pontos.geometry.intersects(buffer_unido)]
        
        return pontos_com_acesso

    def gerar_grade_pontos(self, bbox: Tuple[float, float, float, float], 
                          espacamento_km: float = 1.0) -> gpd.GeoDataFrame:
        """
        Gera uma grade de pontos para análise.
        
        Args:
            bbox: Bounding box (min_lon, min_lat, max_lon, max_lat)
            espacamento_km: Espaçamento entre pontos em km
            
        Returns:
            GeoDataFrame: Grade de pontos
        """
        min_lon, min_lat, max_lon, max_lat = bbox
        
        # Converter espaçamento para graus (aproximação)
        espacamento_graus = espacamento_km / 111.0
        
        # Gerar coordenadas
        lons = []
        lats = []
        lon = min_lon
        while lon <= max_lon:
            lat = min_lat
            while lat <= max_lat:
                lons.append(lon)
                lats.append(lat)
                lat += espacamento_graus
            lon += espacamento_graus
        
        # Criar GeoDataFrame
        pontos = [Point(lon, lat) for lon, lat in zip(lons, lats)]
        gdf = gpd.GeoDataFrame({'id': range(len(pontos))}, geometry=pontos)
        gdf.crs = 'EPSG:4326'  # WGS84
        
        return gdf

    def processar_criterios_busca(self, criterios: Dict, dados_geograficos: Dict) -> List[Dict]:
        """
        Processa os critérios de busca e retorna áreas candidatas.
        
        Args:
            criterios: Critérios extraídos do NLP
            dados_geograficos: Dados geográficos das APIs
            
        Returns:
            List[Dict]: Lista de áreas candidatas
        """
        # Definir área de busca baseada em Belém e distância máxima
        distancia_maxima = criterios.get('distancia_maxima', 50)  # Default 50km
        
        # Criar bounding box ao redor de Belém
        buffer_belem = self.criar_buffer_circular(self.belem_coords, distancia_maxima)
        bbox = buffer_belem.bounds  # (minx, miny, maxx, maxy)
        
        # Gerar grade de pontos candidatos
        pontos_candidatos = self.gerar_grade_pontos(bbox, espacamento_km=2.0)
        
        # Aplicar filtros baseados nos critérios
        if criterios.get('proximidade_rios') and 'rios' in dados_geograficos:
            rios_gdf = dados_geograficos['rios']
            pontos_candidatos = self.calcular_proximidade_rios(pontos_candidatos, rios_gdf)
        
        if criterios.get('evitar_areas_risco') and 'areas_risco' in dados_geograficos:
            areas_risco_gdf = dados_geograficos['areas_risco']
            pontos_candidatos = self.filtrar_areas_risco(pontos_candidatos, areas_risco_gdf)
        
        if criterios.get('acesso_rodovia') and 'rodovias' in dados_geograficos:
            rodovias_gdf = dados_geograficos['rodovias']
            pontos_candidatos = self.verificar_acesso_rodovia(pontos_candidatos, rodovias_gdf)
        
        # Filtrar por distância de Belém
        pontos_candidatos = self.filtrar_por_distancia_belem(pontos_candidatos, distancia_maxima)
        
        # Converter para lista de dicionários
        resultados = []
        for idx, row in pontos_candidatos.iterrows():
            ponto = row.geometry
            distancia_belem = self.calcular_distancia_haversine(
                (ponto.x, ponto.y), self.belem_coords
            )
            
            resultado = {
                'id': f"terreno_{idx}",
                'latitude': ponto.y,
                'longitude': ponto.x,
                'distancia_belem_km': round(distancia_belem, 2),
                'criterios_atendidos': self._verificar_criterios_atendidos(
                    ponto, criterios, dados_geograficos
                )
            }
            resultados.append(resultado)
        
        # Ordenar por distância de Belém
        resultados.sort(key=lambda x: x['distancia_belem_km'])
        
        return resultados[:50]  # Limitar a 50 resultados

    def _verificar_criterios_atendidos(self, ponto: Point, criterios: Dict, 
                                     dados_geograficos: Dict) -> Dict:
        """Verifica quais critérios são atendidos por um ponto específico."""
        criterios_atendidos = {}
        
        # Verificar proximidade de rios
        if criterios.get('proximidade_rios') and 'rios' in dados_geograficos:
            rios_gdf = dados_geograficos['rios']
            ponto_gdf = gpd.GeoDataFrame([{'id': 1}], geometry=[ponto])
            proximos = self.calcular_proximidade_rios(ponto_gdf, rios_gdf)
            criterios_atendidos['proximo_rios'] = not proximos.empty
        
        # Verificar áreas de risco
        if criterios.get('evitar_areas_risco') and 'areas_risco' in dados_geograficos:
            areas_risco_gdf = dados_geograficos['areas_risco']
            ponto_gdf = gpd.GeoDataFrame([{'id': 1}], geometry=[ponto])
            seguros = self.filtrar_areas_risco(ponto_gdf, areas_risco_gdf)
            criterios_atendidos['fora_areas_risco'] = not seguros.empty
        
        # Verificar acesso a rodovias
        if criterios.get('acesso_rodovia') and 'rodovias' in dados_geograficos:
            rodovias_gdf = dados_geograficos['rodovias']
            ponto_gdf = gpd.GeoDataFrame([{'id': 1}], geometry=[ponto])
            com_acesso = self.verificar_acesso_rodovia(ponto_gdf, rodovias_gdf)
            criterios_atendidos['acesso_rodovia'] = not com_acesso.empty
        
        return criterios_atendidos

# Exemplo de uso
if __name__ == "__main__":
    geo_service = GeoService()
    
    # Teste de distância
    coord1 = (-48.5044, -1.4558)  # Belém
    coord2 = (-48.4000, -1.3000)  # Ponto próximo
    
    distancia = geo_service.calcular_distancia_haversine(coord1, coord2)
    print(f"Distância entre pontos: {distancia:.2f} km")
    
    # Teste de buffer
    buffer = geo_service.criar_buffer_circular(coord1, 10)
    print(f"Buffer criado com {len(buffer.exterior.coords)} pontos")

