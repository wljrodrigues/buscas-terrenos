"""
Cliente otimizado para consumir APIs reais da INDE com layers específicos.
"""

import requests
import json
from typing import Dict, List, Optional
import geopandas as gpd
from src.services.api_client import INDEApiClient

class RealINDEApiClient(INDEApiClient):
    def __init__(self):
        super().__init__()
        
        # Layers específicos identificados nas APIs reais
        self.layers_especificos = {
            'rios_ibge': 'CCAR:BC100_Trecho_Drenagem_L',  # Trechos de drenagem
            'massa_agua_ibge': 'CCAR:BC100_Massa_Dagua_A',  # Massas d'água
            'rodovias_ibge': 'CCAR:BC100_Trecho_Rodoviario_L',  # Trechos rodoviários
            'rodovias_dnit': 'DNIT:SNV202407A',  # Subsistema Rodoviário Federal
            'unidades_conservacao': 'MMA:cnuc_04_2024'  # Unidades de Conservação
        }

    def buscar_rios_reais_para_regiao(self, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
        """
        Busca dados reais de rios para uma região específica.
        """
        print(f"Buscando rios reais para bbox: {bbox}")
        
        # Tentar buscar trechos de drenagem do IBGE
        rios_gdf = self.buscar_dados_wfs('ibge_geral', self.layers_especificos['rios_ibge'], bbox, max_features=500)
        
        if rios_gdf is not None and not rios_gdf.empty:
            print(f"Encontrados {len(rios_gdf)} trechos de drenagem do IBGE")
            return rios_gdf
        
        # Fallback para dados simulados
        print("Usando dados simulados de rios")
        return self._gerar_dados_rios_simulados(bbox)

    def buscar_rodovias_reais_para_regiao(self, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
        """
        Busca dados reais de rodovias para uma região específica.
        """
        print(f"Buscando rodovias reais para bbox: {bbox}")
        
        # Tentar buscar do DNIT primeiro
        rodovias_gdf = self.buscar_dados_wfs('dnit_rodovias', self.layers_especificos['rodovias_dnit'], bbox, max_features=200)
        
        if rodovias_gdf is not None and not rodovias_gdf.empty:
            print(f"Encontradas {len(rodovias_gdf)} rodovias do DNIT")
            return rodovias_gdf
        
        # Tentar buscar do IBGE como fallback
        rodovias_gdf = self.buscar_dados_wfs('ibge_geral', self.layers_especificos['rodovias_ibge'], bbox, max_features=200)
        
        if rodovias_gdf is not None and not rodovias_gdf.empty:
            print(f"Encontradas {len(rodovias_gdf)} rodovias do IBGE")
            return rodovias_gdf
        
        # Fallback para dados simulados
        print("Usando dados simulados de rodovias")
        return self._gerar_dados_rodovias_simulados(bbox)

    def buscar_areas_protegidas_para_regiao(self, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
        """
        Busca unidades de conservação (como proxy para áreas de risco/protegidas).
        """
        print(f"Buscando áreas protegidas para bbox: {bbox}")
        
        # Buscar unidades de conservação do MMA
        areas_gdf = self.buscar_dados_wfs('mma_ambiente', self.layers_especificos['unidades_conservacao'], bbox, max_features=100)
        
        if areas_gdf is not None and not areas_gdf.empty:
            print(f"Encontradas {len(areas_gdf)} unidades de conservação")
            return areas_gdf
        
        # Fallback para dados simulados
        print("Usando dados simulados de áreas de risco")
        return self._gerar_dados_areas_risco_simulados(bbox)

    def buscar_dados_wfs_com_retry(self, api_key: str, layer_name: str, bbox: List[float], max_features: int = 1000) -> Optional[gpd.GeoDataFrame]:
        """
        Busca dados WFS com retry e tratamento de erros melhorado.
        """
        try:
            # Primeira tentativa com bbox completo
            gdf = self.buscar_dados_wfs(api_key, layer_name, bbox, max_features)
            
            if gdf is not None and not gdf.empty:
                return gdf
            
            # Segunda tentativa com bbox menor (área central)
            center_lon = (bbox[0] + bbox[2]) / 2
            center_lat = (bbox[1] + bbox[3]) / 2
            delta_lon = (bbox[2] - bbox[0]) / 4
            delta_lat = (bbox[3] - bbox[1]) / 4
            
            smaller_bbox = [
                center_lon - delta_lon,
                center_lat - delta_lat,
                center_lon + delta_lon,
                center_lat + delta_lat
            ]
            
            print(f"Tentando com bbox menor: {smaller_bbox}")
            gdf = self.buscar_dados_wfs(api_key, layer_name, smaller_bbox, max_features // 2)
            
            return gdf
            
        except Exception as e:
            print(f"Erro ao buscar dados de {api_key}/{layer_name}: {e}")
            return None

    def testar_conectividade_apis(self) -> Dict[str, bool]:
        """
        Testa a conectividade com todas as APIs e layers específicos.
        """
        resultados = {}
        
        for nome, layer in self.layers_especificos.items():
            api_key = 'ibge_geral' if 'ibge' in nome else ('dnit_rodovias' if 'dnit' in nome else 'mma_ambiente')
            
            try:
                # Testar com uma área pequena ao redor de Belém
                bbox_teste = [-48.6, -1.6, -48.4, -1.4]
                gdf = self.buscar_dados_wfs(api_key, layer, bbox_teste, max_features=10)
                
                resultados[nome] = gdf is not None and not gdf.empty
                
                if resultados[nome]:
                    print(f"✓ {nome}: {len(gdf)} features encontradas")
                else:
                    print(f"✗ {nome}: Nenhuma feature encontrada")
                    
            except Exception as e:
                resultados[nome] = False
                print(f"✗ {nome}: Erro - {e}")
        
        return resultados

# Exemplo de uso
if __name__ == "__main__":
    client = RealINDEApiClient()
    
    print("Testando conectividade com APIs reais...")
    resultados = client.testar_conectividade_apis()
    
    print(f"\nResumo:")
    for nome, sucesso in resultados.items():
        status = "✓" if sucesso else "✗"
        print(f"{status} {nome}")
    
    # Teste com área ao redor de Belém
    bbox_belem = [-48.7, -1.7, -48.3, -1.3]
    
    print(f"\nTestando busca real para região de Belém...")
    
    rios = client.buscar_rios_reais_para_regiao(bbox_belem)
    if rios is not None:
        print(f"Rios: {len(rios)} features")
    
    rodovias = client.buscar_rodovias_reais_para_regiao(bbox_belem)
    if rodovias is not None:
        print(f"Rodovias: {len(rodovias)} features")
    
    areas = client.buscar_areas_protegidas_para_regiao(bbox_belem)
    if areas is not None:
        print(f"Áreas protegidas: {len(areas)} features")

