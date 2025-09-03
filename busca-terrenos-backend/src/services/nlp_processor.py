"""
Módulo de processamento de linguagem natural para interpretar requisições de busca de terrenos.
"""

import re
from typing import Dict, List, Optional, Tuple
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

class NLPProcessor:
    def __init__(self):
        """Inicializa o processador NLP."""
        try:
            # Baixar recursos necessários do NLTK se não existirem
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        # Palavras-chave para diferentes critérios
        self.keywords = {
            'proximidade_rios': [
                'rio', 'rios', 'próximo', 'perto', 'margem', 'beira', 'água', 'águas',
                'córrego', 'riacho', 'igarapé', 'nascente', 'manancial'
            ],
            'areas_risco': [
                'risco', 'riscos', 'perigo', 'perigoso', 'seguro', 'segura', 'protegido',
                'inundação', 'alagamento', 'enchente', 'deslizamento', 'erosão'
            ],
            'acesso_rodovia': [
                'rodovia', 'rodovias', 'estrada', 'estradas', 'acesso', 'via', 'vias',
                'BR', 'PA', 'highway', 'asfalto', 'pavimentada', 'trafegável'
            ],
            'distancia': [
                'km', 'quilômetros', 'metros', 'distância', 'raio', 'até', 'máximo',
                'perto', 'próximo', 'longe', 'distante'
            ],
            'localizacao': [
                'Belém', 'Ananindeua', 'Marituba', 'Benevides', 'Santa Bárbara',
                'região metropolitana', 'grande Belém'
            ]
        }
        
        # Padrões regex para extrair informações específicas
        self.patterns = {
            'distancia_numerica': r'(\d+)\s*(km|quilômetros?|metros?)',
            'negacao': r'(não|sem|fora|longe|evitar|excluir)',
            'proximidade': r'(próximo|perto|junto|ao lado|na beira|margem)',
            'locais': r'(Belém|Ananindeua|Marituba|Benevides|Santa Bárbara)'
        }

    def processar_texto(self, texto: str) -> Dict:
        """
        Processa o texto de entrada e extrai critérios de busca.
        
        Args:
            texto (str): Texto de entrada do usuário
            
        Returns:
            Dict: Dicionário com critérios extraídos
        """
        texto_lower = texto.lower()
        tokens = word_tokenize(texto_lower, language='portuguese')
        
        # Remover stopwords
        try:
            stop_words = set(stopwords.words('portuguese'))
        except LookupError:
            stop_words = set()
        
        tokens_filtrados = [token for token in tokens if token not in stop_words]
        
        criterios = {
            'proximidade_rios': self._detectar_proximidade_rios(texto_lower, tokens_filtrados),
            'evitar_areas_risco': self._detectar_areas_risco(texto_lower, tokens_filtrados),
            'acesso_rodovia': self._detectar_acesso_rodovia(texto_lower, tokens_filtrados),
            'distancia_maxima': self._extrair_distancia(texto_lower),
            'localizacao_referencia': self._extrair_localizacao(texto_lower),
            'texto_original': texto
        }
        
        return criterios

    def _detectar_proximidade_rios(self, texto: str, tokens: List[str]) -> bool:
        """Detecta se o usuário quer proximidade com rios."""
        # Verifica negação
        if re.search(self.patterns['negacao'], texto):
            # Se há negação, verifica se é específica para rios
            negacao_rios = any(
                palavra in texto for palavra in ['longe de rios', 'sem rios', 'fora de rios']
            )
            if negacao_rios:
                return False
        
        # Verifica palavras-chave de rios
        palavras_rios = any(palavra in tokens for palavra in self.keywords['proximidade_rios'])
        palavras_proximidade = bool(re.search(self.patterns['proximidade'], texto))
        
        return palavras_rios or (palavras_proximidade and 'rio' in texto)

    def _detectar_areas_risco(self, texto: str, tokens: List[str]) -> bool:
        """Detecta se o usuário quer evitar áreas de risco."""
        # Procura por negação + áreas de risco
        negacao_presente = bool(re.search(self.patterns['negacao'], texto))
        palavras_risco = any(palavra in tokens for palavra in self.keywords['areas_risco'])
        
        # Se há negação E palavras de risco, quer evitar
        if negacao_presente and palavras_risco:
            return True
        
        # Procura por frases específicas
        frases_evitar = [
            'fora de áreas de risco', 'sem risco', 'área segura', 
            'longe de perigo', 'evitar inundação'
        ]
        
        return any(frase in texto for frase in frases_evitar)

    def _detectar_acesso_rodovia(self, texto: str, tokens: List[str]) -> bool:
        """Detecta se o usuário quer acesso por rodovia."""
        palavras_rodovia = any(palavra in tokens for palavra in self.keywords['acesso_rodovia'])
        
        # Verifica frases específicas
        frases_acesso = [
            'acesso por rodovia', 'próximo à estrada', 'com acesso',
            'perto de rodovia', 'via de acesso'
        ]
        
        return palavras_rodovia or any(frase in texto for frase in frases_acesso)

    def _extrair_distancia(self, texto: str) -> Optional[float]:
        """Extrai distância em quilômetros do texto."""
        match = re.search(self.patterns['distancia_numerica'], texto)
        if match:
            numero = float(match.group(1))
            unidade = match.group(2)
            
            # Converter para km se necessário
            if 'metro' in unidade and 'quilômetro' not in unidade:
                numero = numero / 1000
            
            return numero
        
        return None

    def _extrair_localizacao(self, texto: str) -> Optional[str]:
        """Extrai localização de referência do texto."""
        match = re.search(self.patterns['locais'], texto)
        if match:
            return match.group(1)
        
        return None

    def validar_criterios(self, criterios: Dict) -> Tuple[bool, List[str]]:
        """
        Valida se os critérios extraídos são suficientes para uma busca.
        
        Args:
            criterios (Dict): Critérios extraídos
            
        Returns:
            Tuple[bool, List[str]]: (é_válido, lista_de_erros)
        """
        erros = []
        
        # Verifica se há pelo menos um critério espacial
        criterios_espaciais = [
            criterios.get('proximidade_rios'),
            criterios.get('acesso_rodovia'),
            criterios.get('localizacao_referencia')
        ]
        
        if not any(criterios_espaciais):
            erros.append("É necessário especificar pelo menos um critério espacial (proximidade de rios, acesso por rodovia, ou localização de referência)")
        
        # Verifica se a distância é razoável
        distancia = criterios.get('distancia_maxima')
        if distancia and (distancia < 0.1 or distancia > 200):
            erros.append("A distância deve estar entre 100 metros e 200 km")
        
        return len(erros) == 0, erros

# Exemplo de uso
if __name__ == "__main__":
    processor = NLPProcessor()
    
    # Teste com o exemplo fornecido
    texto_exemplo = "Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém."
    
    criterios = processor.processar_texto(texto_exemplo)
    valido, erros = processor.validar_criterios(criterios)
    
    print("Critérios extraídos:")
    for chave, valor in criterios.items():
        print(f"  {chave}: {valor}")
    
    print(f"\nVálido: {valido}")
    if erros:
        print("Erros:")
        for erro in erros:
            print(f"  - {erro}")

