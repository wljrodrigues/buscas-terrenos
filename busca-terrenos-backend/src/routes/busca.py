"""
Rotas da API para busca de terrenos.
"""

from flask import Blueprint, request, jsonify
from src.services.nlp_processor import NLPProcessor
from src.services.enhanced_geo_service import EnhancedGeoService
from src.services.real_api_client import RealINDEApiClient

busca_bp = Blueprint('busca', __name__)

# Inicializar serviços aprimorados
nlp_processor = NLPProcessor()
geo_service = EnhancedGeoService()
api_client = RealINDEApiClient()

@busca_bp.route('/buscar', methods=['POST'])
def buscar_terrenos():
    """
    Endpoint principal para busca de terrenos.
    
    Esperado no body:
    {
        "texto": "Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém."
    }
    """
    try:
        # Obter dados da requisição
        data = request.get_json()
        
        if not data or 'texto' not in data:
            return jsonify({
                'erro': 'Campo "texto" é obrigatório',
                'codigo': 'CAMPO_OBRIGATORIO'
            }), 400
        
        texto_busca = data['texto'].strip()
        
        if not texto_busca:
            return jsonify({
                'erro': 'Texto de busca não pode estar vazio',
                'codigo': 'TEXTO_VAZIO'
            }), 400
        
        # Processar texto com NLP
        criterios = nlp_processor.processar_texto(texto_busca)
        
        # Validar critérios
        valido, erros = nlp_processor.validar_criterios(criterios)
        
        if not valido:
            return jsonify({
                'erro': 'Critérios de busca inválidos',
                'detalhes': erros,
                'codigo': 'CRITERIOS_INVALIDOS'
            }), 400
        
        # Definir área de busca baseada nos critérios
        distancia_maxima = criterios.get('distancia_maxima', 50)
        
        # Criar bounding box ao redor de Belém
        buffer_belem = geo_service.criar_buffer_circular(geo_service.belem_coords, distancia_maxima)
        bbox = list(buffer_belem.bounds)  # [minx, miny, maxx, maxy]
        
        # Buscar dados geográficos das APIs (tentar APIs reais primeiro)
        dados_geograficos = {}
        
        # Buscar rios se necessário
        if criterios.get('proximidade_rios'):
            rios = api_client.buscar_rios_reais_para_regiao(bbox)
            if rios is not None and not rios.empty:
                dados_geograficos['rios'] = rios
        
        # Buscar rodovias se necessário
        if criterios.get('acesso_rodovia'):
            rodovias = api_client.buscar_rodovias_reais_para_regiao(bbox)
            if rodovias is not None and not rodovias.empty:
                dados_geograficos['rodovias'] = rodovias
        
        # Buscar áreas de risco/protegidas se necessário
        if criterios.get('evitar_areas_risco'):
            areas_risco = api_client.buscar_areas_protegidas_para_regiao(bbox)
            if areas_risco is not None and not areas_risco.empty:
                dados_geograficos['areas_risco'] = areas_risco
        
        # Processar critérios com algoritmo aprimorado
        resultados = geo_service.processar_criterios_busca_inteligente(criterios, dados_geograficos)
        
        # Gerar relatório detalhado
        relatorio = geo_service.gerar_relatorio_busca(criterios, resultados, dados_geograficos)
        
        # Preparar resposta
        resposta = {
            'sucesso': True,
            'criterios_processados': {
                'texto_original': criterios['texto_original'],
                'proximidade_rios': criterios.get('proximidade_rios', False),
                'evitar_areas_risco': criterios.get('evitar_areas_risco', False),
                'acesso_rodovia': criterios.get('acesso_rodovia', False),
                'distancia_maxima_km': criterios.get('distancia_maxima'),
                'localizacao_referencia': criterios.get('localizacao_referencia', 'Belém')
            },
            'estatisticas': {
                'total_encontrados': len(resultados),
                'qualidade_media': relatorio.get('qualidade_media', 0),
                'melhor_pontuacao': relatorio.get('melhor_pontuacao', 0),
                'distancia_media': relatorio.get('distancia_media', 0),
                'dados_utilizados': {
                    'rios': 'rios' in dados_geograficos,
                    'rodovias': 'rodovias' in dados_geograficos,
                    'areas_risco': 'areas_risco' in dados_geograficos
                }
            },
            'resultados': resultados,
            'camadas_mapa': _preparar_camadas_mapa(dados_geograficos),
            'relatorio': relatorio
        }
        
        return jsonify(resposta)
    
    except Exception as e:
        return jsonify({
            'erro': 'Erro interno do servidor',
            'detalhes': str(e),
            'codigo': 'ERRO_INTERNO'
        }), 500

@busca_bp.route('/validar-texto', methods=['POST'])
def validar_texto():
    """
    Endpoint para validar texto de busca sem executar a busca completa.
    """
    try:
        data = request.get_json()
        
        if not data or 'texto' not in data:
            return jsonify({
                'erro': 'Campo "texto" é obrigatório',
                'codigo': 'CAMPO_OBRIGATORIO'
            }), 400
        
        texto_busca = data['texto'].strip()
        
        # Processar texto
        criterios = nlp_processor.processar_texto(texto_busca)
        
        # Validar critérios
        valido, erros = nlp_processor.validar_criterios(criterios)
        
        resposta = {
            'valido': valido,
            'criterios_extraidos': {
                'proximidade_rios': criterios.get('proximidade_rios', False),
                'evitar_areas_risco': criterios.get('evitar_areas_risco', False),
                'acesso_rodovia': criterios.get('acesso_rodovia', False),
                'distancia_maxima_km': criterios.get('distancia_maxima'),
                'localizacao_referencia': criterios.get('localizacao_referencia')
            },
            'erros': erros if not valido else []
        }
        
        return jsonify(resposta)
    
    except Exception as e:
        return jsonify({
            'erro': 'Erro interno do servidor',
            'detalhes': str(e),
            'codigo': 'ERRO_INTERNO'
        }), 500

@busca_bp.route('/apis-disponiveis', methods=['GET'])
def apis_disponiveis():
    """
    Endpoint para listar APIs disponíveis e seu status.
    """
    try:
        apis_status = {}
        
        for api_key in api_client.apis.keys():
            try:
                capabilities = api_client.obter_capabilities(api_key)
                apis_status[api_key] = {
                    'disponivel': capabilities is not None,
                    'url': api_client.apis[api_key]['url'],
                    'tipo': api_client.apis[api_key]['tipo'],
                    'layers': len(capabilities.get('layers', [])) if capabilities else 0
                }
            except:
                apis_status[api_key] = {
                    'disponivel': False,
                    'url': api_client.apis[api_key]['url'],
                    'tipo': api_client.apis[api_key]['tipo'],
                    'layers': 0
                }
        
        return jsonify({
            'apis': apis_status,
            'total_apis': len(apis_status),
            'apis_disponiveis': sum(1 for status in apis_status.values() if status['disponivel'])
        })
    
    except Exception as e:
        return jsonify({
            'erro': 'Erro interno do servidor',
            'detalhes': str(e),
            'codigo': 'ERRO_INTERNO'
        }), 500

@busca_bp.route('/exemplo', methods=['GET'])
def exemplo_busca():
    """
    Endpoint que retorna um exemplo de busca para demonstração.
    """
    exemplo = {
        'texto_exemplo': "Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém.",
        'outros_exemplos': [
            "Procuro um lote com acesso por estrada e até 15 km de Belém",
            "Terreno próximo a rios, seguro e com boa localização",
            "Área rural com acesso por rodovia, longe de áreas de risco",
            "Lote próximo a Belém, com água por perto e acesso fácil"
        ],
        'criterios_suportados': {
            'proximidade_rios': "Use palavras como: rio, próximo, beira, água, córrego",
            'evitar_areas_risco': "Use palavras como: fora de risco, seguro, sem perigo, longe de inundação",
            'acesso_rodovia': "Use palavras como: acesso por rodovia, estrada, via, BR, PA",
            'distancia': "Especifique distância: até X km, máximo X quilômetros",
            'localizacao': "Mencione: Belém, região metropolitana, grande Belém"
        }
    }
    
    return jsonify(exemplo)

def _preparar_camadas_mapa(dados_geograficos: dict) -> dict:
    """
    Prepara dados das camadas para visualização no mapa.
    """
    camadas = {}
    
    # Converter GeoDataFrames para GeoJSON
    for tipo, gdf in dados_geograficos.items():
        if gdf is not None and not gdf.empty:
            try:
                # Converter para GeoJSON
                geojson = gdf.to_json()
                camadas[tipo] = {
                    'tipo': tipo,
                    'geojson': geojson,
                    'total_features': len(gdf)
                }
            except Exception as e:
                print(f"Erro ao converter {tipo} para GeoJSON: {e}")
                camadas[tipo] = {
                    'tipo': tipo,
                    'geojson': None,
                    'total_features': 0,
                    'erro': str(e)
                }
    
    return camadas

