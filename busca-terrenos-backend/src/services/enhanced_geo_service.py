"""
Serviço geoespacial aprimorado com algoritmos de busca mais inteligentes.
"""

import json
from typing import Dict, List, Tuple, Optional
import geopandas as gpd
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union
import pandas as pd
import math
import numpy as np
from src.services.geo_service import GeoService

class EnhancedGeoService(GeoService):
    def __init__(self):
        super().__init__()
        
        # Pesos para diferentes critérios na pontuação
        self.pesos_criterios = {
            'proximidade_rios': 0.3,
            'fora_areas_risco': 0.4,
            'acesso_rodovia': 0.2,
            'distancia_belem': 0.1
        }
        
        # Distâncias de influência em metros (convertidas para graus aproximadamente)
        self.distancias_influencia = {
            'rios': 2000 / 111000,  # 2km em graus
            'rodovias': 5000 / 111000,  # 5km em graus
            'areas_risco': 1000 / 111000  # 1km em graus (buffer de segurança)
        }

    def gerar_grade_inteligente(self, bbox: Tuple[float, float, float, float], 
                               espacamento_km: float = 1.0, dados_geograficos: Dict = None) -> gpd.GeoDataFrame:
        """
        Gera uma grade de pontos mais inteligente, evitando áreas obviamente inadequadas.
        """
        min_lon, min_lat, max_lon, max_lat = bbox
        
        # Converter espaçamento para graus
        espacamento_graus = espacamento_km / 111.0
        
        # Gerar coordenadas base
        lons = np.arange(min_lon, max_lon, espacamento_graus)
        lats = np.arange(min_lat, max_lat, espacamento_graus)
        
        # Criar grade de pontos
        pontos = []
        for lon in lons:
            for lat in lats:
                # Filtros básicos de viabilidade
                ponto = Point(lon, lat)
                
                # Verificar se não está muito longe de Belém
                distancia_belem = self.calcular_distancia_haversine((lon, lat), self.belem_coords)
                if distancia_belem > 50:  # Máximo 50km
                    continue
                
                # Verificar se não está em área obviamente inadequada (ex: muito longe da costa)
                if self._ponto_viavel_basico(ponto, dados_geograficos):
                    pontos.append({
                        'id': len(pontos),
                        'longitude': lon,
                        'latitude': lat,
                        'geometry': ponto
                    })
        
        gdf = gpd.GeoDataFrame(pontos)
        if not gdf.empty:
            gdf.crs = 'EPSG:4326'
        
        return gdf

    def _ponto_viavel_basico(self, ponto: Point, dados_geograficos: Dict) -> bool:
        """
        Verifica se um ponto tem viabilidade básica para ser um terreno.
        """
        # Por enquanto, aceitar todos os pontos
        # Aqui poderia adicionar filtros como:
        # - Não estar em água (oceano)
        # - Não estar em áreas urbanas densas
        # - Não estar em terrenos muito inclinados
        return True

    def calcular_pontuacao_terreno(self, ponto: Point, criterios: Dict, dados_geograficos: Dict) -> float:
        """
        Calcula uma pontuação de 0 a 1 para um terreno baseado nos critérios.
        """
        pontuacao = 0.0
        
        # Proximidade a rios
        if criterios.get('proximidade_rios') and 'rios' in dados_geograficos:
            score_rios = self._calcular_score_proximidade_rios(ponto, dados_geograficos['rios'])
            pontuacao += score_rios * self.pesos_criterios['proximidade_rios']
        
        # Distância de áreas de risco
        if criterios.get('evitar_areas_risco') and 'areas_risco' in dados_geograficos:
            score_seguranca = self._calcular_score_seguranca(ponto, dados_geograficos['areas_risco'])
            pontuacao += score_seguranca * self.pesos_criterios['fora_areas_risco']
        
        # Acesso a rodovias
        if criterios.get('acesso_rodovia') and 'rodovias' in dados_geograficos:
            score_rodovias = self._calcular_score_acesso_rodovias(ponto, dados_geograficos['rodovias'])
            pontuacao += score_rodovias * self.pesos_criterios['acesso_rodovia']
        
        # Distância de Belém (quanto mais próximo, melhor, até certo ponto)
        distancia_belem = self.calcular_distancia_haversine((ponto.x, ponto.y), self.belem_coords)
        distancia_maxima = criterios.get('distancia_maxima', 50)
        
        if distancia_belem <= distancia_maxima:
            # Pontuação baseada na distância (mais próximo = melhor, mas não linear)
            score_distancia = 1.0 - (distancia_belem / distancia_maxima) ** 0.5
            pontuacao += score_distancia * self.pesos_criterios['distancia_belem']
        
        return min(pontuacao, 1.0)

    def _calcular_score_proximidade_rios(self, ponto: Point, rios_gdf: gpd.GeoDataFrame) -> float:
        """
        Calcula score de proximidade a rios (0 = longe, 1 = muito próximo).
        """
        if rios_gdf.empty:
            return 0.0
        
        # Encontrar a distância mínima para qualquer rio
        distancias = rios_gdf.geometry.distance(ponto)
        distancia_min = distancias.min()
        
        # Converter para score (distância ideal: 500m a 2km)
        distancia_ideal_min = 500 / 111000  # 500m em graus
        distancia_ideal_max = 2000 / 111000  # 2km em graus
        
        if distancia_min <= distancia_ideal_min:
            # Muito próximo pode ser risco de inundação
            return 0.7
        elif distancia_min <= distancia_ideal_max:
            # Distância ideal
            return 1.0
        else:
            # Longe demais, score decresce exponencialmente
            return math.exp(-(distancia_min - distancia_ideal_max) / distancia_ideal_max)

    def _calcular_score_seguranca(self, ponto: Point, areas_risco_gdf: gpd.GeoDataFrame) -> float:
        """
        Calcula score de segurança (0 = em área de risco, 1 = muito seguro).
        """
        if areas_risco_gdf.empty:
            return 1.0
        
        # Verificar se está dentro de alguma área de risco
        dentro_area_risco = areas_risco_gdf.geometry.contains(ponto).any()
        
        if dentro_area_risco:
            return 0.0
        
        # Calcular distância mínima para áreas de risco
        distancias = areas_risco_gdf.geometry.distance(ponto)
        distancia_min = distancias.min()
        
        # Buffer de segurança: quanto mais longe, melhor
        buffer_seguranca = self.distancias_influencia['areas_risco']
        
        if distancia_min >= buffer_seguranca:
            return 1.0
        else:
            # Score proporcional à distância dentro do buffer
            return distancia_min / buffer_seguranca

    def _calcular_score_acesso_rodovias(self, ponto: Point, rodovias_gdf: gpd.GeoDataFrame) -> float:
        """
        Calcula score de acesso a rodovias (0 = sem acesso, 1 = acesso excelente).
        """
        if rodovias_gdf.empty:
            return 0.0
        
        # Encontrar a distância mínima para qualquer rodovia
        distancias = rodovias_gdf.geometry.distance(ponto)
        distancia_min = distancias.min()
        
        # Distância ideal para acesso: até 5km
        distancia_maxima = self.distancias_influencia['rodovias']
        
        if distancia_min <= distancia_maxima:
            # Score inversamente proporcional à distância
            return 1.0 - (distancia_min / distancia_maxima)
        else:
            return 0.0

    def processar_criterios_busca_inteligente(self, criterios: Dict, dados_geograficos: Dict) -> List[Dict]:
        """
        Versão aprimorada do processamento de critérios com pontuação.
        """
        # Definir área de busca
        distancia_maxima = criterios.get('distancia_maxima', 50)
        buffer_belem = self.criar_buffer_circular(self.belem_coords, distancia_maxima)
        bbox = buffer_belem.bounds
        
        # Gerar grade inteligente de pontos candidatos
        pontos_candidatos = self.gerar_grade_inteligente(bbox, espacamento_km=1.5, dados_geograficos=dados_geograficos)
        
        if pontos_candidatos.empty:
            return []
        
        # Calcular pontuação para cada ponto
        resultados = []
        
        for idx, row in pontos_candidatos.iterrows():
            ponto = row.geometry
            
            # Calcular pontuação
            pontuacao = self.calcular_pontuacao_terreno(ponto, criterios, dados_geograficos)
            
            # Só incluir pontos com pontuação mínima
            if pontuacao >= 0.3:
                distancia_belem = self.calcular_distancia_haversine(
                    (ponto.x, ponto.y), self.belem_coords
                )
                
                resultado = {
                    'id': f"terreno_{idx}",
                    'latitude': ponto.y,
                    'longitude': ponto.x,
                    'distancia_belem_km': round(distancia_belem, 2),
                    'pontuacao': round(pontuacao, 3),
                    'criterios_atendidos': self._verificar_criterios_atendidos(
                        ponto, criterios, dados_geograficos
                    )
                }
                resultados.append(resultado)
        
        # Ordenar por pontuação (melhor primeiro) e depois por distância
        resultados.sort(key=lambda x: (-x['pontuacao'], x['distancia_belem_km']))
        
        return resultados[:30]  # Retornar os 30 melhores

    def gerar_relatorio_busca(self, criterios: Dict, resultados: List[Dict], dados_geograficos: Dict) -> Dict:
        """
        Gera um relatório detalhado da busca realizada.
        """
        if not resultados:
            return {
                'total_encontrados': 0,
                'qualidade_media': 0,
                'recomendacoes': ['Tente expandir os critérios de busca', 'Considere aumentar a distância máxima']
            }
        
        pontuacoes = [r['pontuacao'] for r in resultados]
        distancias = [r['distancia_belem_km'] for r in resultados]
        
        relatorio = {
            'total_encontrados': len(resultados),
            'qualidade_media': round(sum(pontuacoes) / len(pontuacoes), 3),
            'melhor_pontuacao': max(pontuacoes),
            'distancia_media': round(sum(distancias) / len(distancias), 2),
            'distancia_minima': min(distancias),
            'criterios_mais_atendidos': self._analisar_criterios_atendidos(resultados),
            'recomendacoes': self._gerar_recomendacoes(criterios, resultados, dados_geograficos)
        }
        
        return relatorio

    def _analisar_criterios_atendidos(self, resultados: List[Dict]) -> Dict:
        """
        Analisa quais critérios são mais frequentemente atendidos.
        """
        contadores = {
            'proximo_rios': 0,
            'fora_areas_risco': 0,
            'acesso_rodovia': 0
        }
        
        for resultado in resultados:
            criterios = resultado.get('criterios_atendidos', {})
            for criterio, atendido in criterios.items():
                if atendido and criterio in contadores:
                    contadores[criterio] += 1
        
        total = len(resultados)
        percentuais = {k: round((v / total) * 100, 1) for k, v in contadores.items()}
        
        return percentuais

    def _gerar_recomendacoes(self, criterios: Dict, resultados: List[Dict], dados_geograficos: Dict) -> List[str]:
        """
        Gera recomendações baseadas nos resultados da busca.
        """
        recomendacoes = []
        
        if not resultados:
            recomendacoes.append("Nenhum terreno encontrado com os critérios atuais")
            recomendacoes.append("Considere relaxar alguns critérios ou expandir a área de busca")
            return recomendacoes
        
        qualidade_media = sum(r['pontuacao'] for r in resultados) / len(resultados)
        
        if qualidade_media < 0.5:
            recomendacoes.append("A qualidade média dos terrenos encontrados é baixa")
            recomendacoes.append("Considere ajustar os critérios para obter melhores resultados")
        
        # Analisar disponibilidade de dados
        if 'rios' not in dados_geograficos and criterios.get('proximidade_rios'):
            recomendacoes.append("Dados de rios não disponíveis - usando dados simulados")
        
        if 'rodovias' not in dados_geograficos and criterios.get('acesso_rodovia'):
            recomendacoes.append("Dados de rodovias não disponíveis - usando dados simulados")
        
        # Sugestões baseadas nos melhores resultados
        if resultados:
            melhor_resultado = resultados[0]
            if melhor_resultado['pontuacao'] > 0.8:
                recomendacoes.append(f"Excelente opção encontrada a {melhor_resultado['distancia_belem_km']} km de Belém")
        
        return recomendacoes

# Exemplo de uso
if __name__ == "__main__":
    service = EnhancedGeoService()
    
    # Teste com critérios exemplo
    criterios_teste = {
        'proximidade_rios': True,
        'evitar_areas_risco': True,
        'acesso_rodovia': True,
        'distancia_maxima': 20
    }
    
    # Dados simulados para teste
    dados_teste = {}
    
    print("Testando serviço geoespacial aprimorado...")
    resultados = service.processar_criterios_busca_inteligente(criterios_teste, dados_teste)
    
    print(f"Encontrados {len(resultados)} terrenos")
    
    if resultados:
        print("Top 3 terrenos:")
        for i, terreno in enumerate(resultados[:3]):
            print(f"{i+1}. Pontuação: {terreno['pontuacao']}, Distância: {terreno['distancia_belem_km']} km")
    
    # Gerar relatório
    relatorio = service.gerar_relatorio_busca(criterios_teste, resultados, dados_teste)
    print(f"\nRelatório: {relatorio}")

