# 🏠 Busca Inteligente de Terrenos/Imóveis

Um aplicativo web avançado que permite buscar terrenos e imóveis usando linguagem natural, integrando APIs públicas brasileiras e visualização interativa em mapas.

## 🚀 Funcionalidades Principais

### 🧠 Processamento de Linguagem Natural
- Interpreta consultas em português brasileiro
- Extrai critérios automaticamente: proximidade a rios, acesso a rodovias, distância de cidades, áreas de risco
- Suporte a consultas complexas e naturais

### 🗺️ Visualização Interativa
- Mapa interativo com Leaflet.js
- Marcadores numerados para terrenos encontrados
- Camadas de dados geográficos (rios, rodovias, áreas de risco)
- Navegação e zoom intuitivos

### 🔍 Busca Inteligente
- Algoritmo de pontuação baseado em múltiplos critérios
- Sistema de pesos configuráveis
- Grade otimizada de pontos candidatos
- Relatórios detalhados com recomendações

### 🌐 Integração com APIs Públicas
- **INDE (Infraestrutura Nacional de Dados Espaciais)**
- **DNIT**: Dados de rodovias federais
- **IBGE**: Hidrografia e infraestrutura
- **MMA**: Unidades de conservação
- Sistema de fallback para dados simulados

## 📋 Exemplos de Uso

```
"Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém."

"Procuro um lote com acesso por estrada e até 15 km de Belém"

"Terreno próximo a rios, seguro e com boa localização"

"Área rural com acesso por rodovia, longe de áreas de risco"
```

## 🏗️ Arquitetura

### Backend (Flask)
- **Processamento NLP**: Extração de critérios usando NLTK
- **APIs Geoespaciais**: Cliente para consumir APIs da INDE
- **Algoritmos Inteligentes**: Sistema de pontuação e filtragem
- **API REST**: Endpoints para comunicação com frontend

### Frontend (React + Leaflet.js)
- **Interface Responsiva**: Design moderno com Tailwind CSS
- **Mapa Interativo**: Visualização com Leaflet.js
- **Componentes Reutilizáveis**: Arquitetura modular
- **Estado Reativo**: Gerenciamento de estado com React

## 🛠️ Instalação e Execução

### Pré-requisitos
- Python 3.11+
- Node.js 20+
- Git

### Backend (Flask)

```bash
# Navegar para o diretório do backend
cd busca-terrenos-backend

# Ativar ambiente virtual
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Baixar recursos do NLTK
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"

# Executar servidor
python src/main.py
```

O backend estará disponível em: `http://localhost:5002`

### Frontend (React)

```bash
# Navegar para o diretório do frontend
cd busca-terrenos-frontend

# Instalar dependências
pnpm install

# Executar servidor de desenvolvimento
pnpm run dev
```

O frontend estará disponível em: `http://localhost:5173`

## 📁 Estrutura do Projeto

```
busca-terrenos/
├── busca-terrenos-backend/          # Backend Flask
│   ├── src/
│   │   ├── main.py                  # Aplicação principal
│   │   ├── routes/
│   │   │   └── busca.py             # Rotas da API
│   │   └── services/
│   │       ├── nlp_processor.py     # Processamento NLP
│   │       ├── enhanced_geo_service.py  # Serviço geoespacial
│   │       ├── real_api_client.py   # Cliente APIs reais
│   │       └── api_client.py        # Cliente base
│   ├── requirements.txt             # Dependências Python
│   └── venv/                        # Ambiente virtual
│
├── busca-terrenos-frontend/         # Frontend React
│   ├── src/
│   │   ├── App.jsx                  # Componente principal
│   │   ├── components/
│   │   │   ├── SearchBar.jsx        # Barra de busca
│   │   │   ├── MapView.jsx          # Mapa Leaflet
│   │   │   └── ResultsPanel.jsx     # Painel de resultados
│   │   └── services/
│   │       └── api.js               # Cliente da API
│   ├── package.json                 # Dependências Node.js
│   └── dist/                        # Build de produção
│
├── arquitetura_aplicativo.md        # Documentação da arquitetura
├── relatorio_testes.md              # Relatório de testes
├── relevant_geoservicos.json        # APIs relevantes da INDE
└── README.md                        # Este arquivo
```

## 🔧 Configuração

### Variáveis de Ambiente
O aplicativo usa as seguintes configurações:

```python
# Backend
HOST = '0.0.0.0'
PORT = 5002
DEBUG = True

# Frontend
API_BASE_URL = 'http://localhost:5002/api'
```

### APIs Externas
O aplicativo se conecta automaticamente com:
- **DNIT**: `https://servicos.dnit.gov.br/geoserver/wfs`
- **IBGE**: `https://geoservicos.ibge.gov.br/geoserver/wfs`
- **MMA**: `https://geoservicos.mma.gov.br/geoserver/wfs`

## 📊 API Endpoints

### POST /api/buscar
Busca terrenos baseado em texto em linguagem natural.

**Request:**
```json
{
  "texto": "Quero um terreno próximo a rios, até 20 km de Belém"
}
```

**Response:**
```json
{
  "sucesso": true,
  "criterios_processados": {
    "proximidade_rios": true,
    "distancia_maxima_km": 20,
    "localizacao_referencia": "Belém"
  },
  "estatisticas": {
    "total_encontrados": 35,
    "qualidade_media": 0.347,
    "melhor_pontuacao": 0.368
  },
  "resultados": [...],
  "camadas_mapa": {...},
  "relatorio": {...}
}
```

### GET /api/exemplo
Retorna exemplo de uso e critérios suportados.

### POST /api/validar-texto
Valida se o texto contém critérios suficientes para busca.

## 🎯 Algoritmo de Busca

### Sistema de Pontuação
Cada terreno recebe uma pontuação de 0 a 1 baseada em:

- **Proximidade a rios** (30%): Distância ideal entre 500m e 2km
- **Fora de áreas de risco** (40%): Distância mínima de áreas protegidas
- **Acesso a rodovias** (20%): Distância máxima de 5km
- **Distância de referência** (10%): Proximidade da cidade especificada

### Critérios Suportados
- **Proximidade a rios**: "próximo a rios", "beira d'água", "córrego"
- **Acesso a rodovias**: "acesso por rodovia", "estrada", "BR", "PA"
- **Áreas de risco**: "fora de risco", "seguro", "sem perigo"
- **Distância**: "até X km", "máximo X quilômetros"
- **Localização**: "Belém", "região metropolitana"

## 🧪 Testes

O aplicativo foi testado extensivamente:

- ✅ **Funcionalidade completa**: 35 terrenos encontrados
- ✅ **Robustez**: Tratamento de critérios restritivos
- ✅ **APIs reais**: Conectividade com INDE validada
- ✅ **Interface**: Design responsivo e intuitivo
- ✅ **Performance**: Algoritmos otimizados

Ver `relatorio_testes.md` para detalhes completos.

## 🚀 Deploy

### Desenvolvimento
```bash
# Backend
cd busca-terrenos-backend && source venv/bin/activate && python src/main.py

# Frontend
cd busca-terrenos-frontend && pnpm run dev
```

### Produção
```bash
# Build do frontend
cd busca-terrenos-frontend && pnpm run build

# Deploy com servidor WSGI (ex: Gunicorn)
cd busca-terrenos-backend && gunicorn -w 4 -b 0.0.0.0:5002 src.main:app
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Ver `LICENSE` para mais informações.

## 🙏 Agradecimentos

- **INDE** - Infraestrutura Nacional de Dados Espaciais
- **DNIT** - Departamento Nacional de Infraestrutura de Transportes
- **IBGE** - Instituto Brasileiro de Geografia e Estatística
- **MMA** - Ministério do Meio Ambiente
- **Leaflet.js** - Biblioteca de mapas interativos
- **OpenStreetMap** - Dados cartográficos

## 📞 Suporte

Para dúvidas ou suporte:
- Abra uma issue no GitHub
- Consulte a documentação em `arquitetura_aplicativo.md`
- Veja os testes em `relatorio_testes.md`

---

**Desenvolvido com ❤️ para facilitar a busca inteligente de terrenos no Brasil**

