# Arquitetura do Aplicativo de Busca Inteligente de Terrenos/Imóveis

## Visão Geral

O aplicativo será uma solução web completa que permite aos usuários descrever em linguagem natural suas necessidades para encontrar terrenos/imóveis e visualizar as áreas candidatas em um mapa interativo.

## Arquitetura do Sistema

### Frontend (React + Leaflet.js)
- **Framework**: React 18 com TypeScript
- **Mapa**: Leaflet.js para visualização geográfica
- **UI/UX**: Interface moderna e responsiva
- **Componentes principais**:
  - Campo de entrada de texto para descrição em linguagem natural
  - Mapa interativo com marcadores e áreas destacadas
  - Painel de resultados com detalhes dos terrenos encontrados
  - Filtros avançados (opcional)

### Backend (Flask + Python)
- **Framework**: Flask com extensões para API REST
- **Processamento de Linguagem Natural**: 
  - Análise de texto para extrair critérios (proximidade de rios, distância de Belém, etc.)
  - Uso de bibliotecas como spaCy ou NLTK
- **Integração com APIs Geográficas**:
  - Consumo de WFS/WMS da INDE
  - Processamento de dados geoespaciais
- **Lógica de Negócio**:
  - Algoritmos de filtragem geográfica
  - Cálculo de distâncias e proximidades
  - Análise de áreas de risco

### APIs Selecionadas (INDE)
Com base na análise das APIs disponíveis, as mais relevantes são:

1. **ANA - Agência Nacional de Águas** (para dados de rios)
   - URL: https://www.snirh.gov.br/arcgis/services/INDE/Camadas/MapServer/WMSServer
   - Tipo: WMS (visualização)

2. **DNIT - Departamento Nacional de Infraestrutura de Transportes** (para rodovias)
   - URL: https://geoservicos.inde.gov.br/geoserver/DNIT/ows
   - Tipos: WMS, WFS, WCS

3. **IBAMA - Instituto Brasileiro do Meio Ambiente** (para áreas protegidas/risco)
   - URL: https://geoservicos.inde.gov.br/geoserver/IBAMA/ows
   - Tipos: WMS, WFS, WCS

4. **MMA - Ministério do Meio Ambiente** (para dados ambientais e áreas de risco)
   - URL: https://geoservicos.inde.gov.br/geoserver/MMA/ows
   - Tipos: WMS, WFS, WCS

5. **IBGE - Instituto Brasileiro de Geografia e Estatística** (para dados geográficos gerais)
   - URL: https://geoservicos.ibge.gov.br/geoserver/ows
   - Tipos: WMS, WFS, WCS

## Fluxo de Funcionamento

1. **Entrada do Usuário**: 
   - Usuário digita: "Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém"

2. **Processamento NLP**:
   - Extração de critérios: proximidade_rios=true, areas_risco=false, acesso_rodovia=true, distancia_belem=20km

3. **Consulta às APIs**:
   - Busca dados de rios (ANA)
   - Busca dados de rodovias (DNIT)
   - Busca áreas de risco (IBAMA/MMA)
   - Obtém limites municipais e dados geográficos (IBGE)

4. **Processamento Geoespacial**:
   - Filtra áreas próximas a rios (buffer de distância)
   - Remove áreas de risco
   - Verifica acesso por rodovias
   - Calcula distância até Belém

5. **Visualização**:
   - Marca áreas candidatas no mapa
   - Exibe camadas de rios, rodovias e áreas de risco
   - Fornece detalhes de cada área encontrada

## Interface do Usuário

### Layout Principal
```
┌─────────────────────────────────────────────────────────┐
│                    HEADER                               │
│  🏠 Busca Inteligente de Terrenos                      │
└─────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────┐
│  BARRA DE BUSCA                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ "Descreva o terreno que você procura..."        │🔍  │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
┌─────────────────┬───────────────────────────────────────┐
│  PAINEL DE      │                                       │
│  RESULTADOS     │            MAPA INTERATIVO            │
│                 │                                       │
│  • Terreno 1    │         🗺️ Leaflet.js                │
│  • Terreno 2    │                                       │
│  • Terreno 3    │                                       │
│                 │                                       │
│  [Filtros]      │                                       │
└─────────────────┴───────────────────────────────────────┘
```

### Componentes da Interface

1. **Campo de Busca**:
   - Input de texto grande e destacado
   - Placeholder com exemplo de uso
   - Botão de busca com ícone
   - Sugestões automáticas (opcional)

2. **Mapa Interativo**:
   - Base map do OpenStreetMap ou similar
   - Camadas toggleáveis (rios, rodovias, áreas de risco)
   - Marcadores para áreas candidatas
   - Popup com informações detalhadas
   - Controles de zoom e navegação

3. **Painel de Resultados**:
   - Lista de terrenos encontrados
   - Informações resumidas de cada terreno
   - Botões para visualizar no mapa
   - Filtros adicionais

4. **Camadas do Mapa**:
   - **Rios**: Linhas azuis (dados da ANA)
   - **Rodovias**: Linhas vermelhas/amarelas (dados do DNIT)
   - **Áreas de Risco**: Polígonos vermelhos semi-transparentes (IBAMA/MMA)
   - **Terrenos Candidatos**: Marcadores verdes
   - **Belém**: Marcador especial como referência

## Tecnologias e Bibliotecas

### Frontend
- React 18
- TypeScript
- Leaflet.js + React-Leaflet
- Axios para requisições HTTP
- Material-UI ou Tailwind CSS para styling
- React Router para navegação

### Backend
- Flask
- Flask-CORS para CORS
- Requests para consumo de APIs
- GeoPandas para processamento geoespacial
- Shapely para operações geométricas
- spaCy ou NLTK para processamento de linguagem natural

### Dados e APIs
- APIs WFS/WMS da INDE
- OpenStreetMap para base map
- Nominatim para geocodificação (se necessário)

## Estrutura de Pastas

```
busca-terrenos/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Map/
│   │   │   ├── SearchBar/
│   │   │   ├── ResultsPanel/
│   │   │   └── LayerControl/
│   │   ├── services/
│   │   ├── types/
│   │   └── App.tsx
│   ├── public/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   │   ├── nlp_processor.py
│   │   │   ├── geo_service.py
│   │   │   └── api_client.py
│   │   └── models/
│   ├── requirements.txt
│   └── app.py
└── README.md
```

## Próximos Passos

1. Implementar o backend Flask com processamento NLP básico
2. Criar o frontend React com mapa Leaflet
3. Integrar as APIs da INDE selecionadas
4. Implementar a lógica de filtragem geoespacial
5. Testar e refinar o sistema

