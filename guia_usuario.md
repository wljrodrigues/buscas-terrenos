# 📖 Guia do Usuário - Busca Inteligente de Terrenos

## 🎯 Como Usar o Aplicativo

### 1. Acesse o Aplicativo
Abra seu navegador e acesse: `http://localhost:5173`

### 2. Descreva o que Você Procura
No campo de busca, digite em linguagem natural o que você está procurando:

**Exemplos:**
- "Quero um terreno próximo a rios, mas fora de áreas de risco, com acesso por rodovia e até 20 km de Belém"
- "Procuro um lote com acesso por estrada e até 15 km de Belém"
- "Terreno próximo a rios, seguro e com boa localização"

### 3. Clique em "Buscar"
O sistema processará sua solicitação e mostrará os resultados no mapa e na lista lateral.

## 🔍 Tipos de Critérios Suportados

### 📍 Localização
- **Palavras-chave**: "Belém", "região metropolitana", "grande Belém"
- **Exemplo**: "até 20 km de Belém"

### 🌊 Proximidade a Rios
- **Palavras-chave**: "rio", "próximo", "beira", "água", "córrego"
- **Exemplo**: "terreno próximo a rios"

### 🛣️ Acesso a Rodovias
- **Palavras-chave**: "rodovia", "estrada", "via", "BR", "PA", "acesso"
- **Exemplo**: "com acesso por rodovia"

### ⚠️ Segurança (Áreas de Risco)
- **Palavras-chave**: "fora de risco", "seguro", "sem perigo", "longe de inundação"
- **Exemplo**: "mas fora de áreas de risco"

### 📏 Distância
- **Palavras-chave**: "até X km", "máximo X quilômetros", "raio de X km"
- **Exemplo**: "até 20 km de Belém"

## 🗺️ Entendendo o Mapa

### Símbolos no Mapa
- 📍 **Marcador roxo**: Localização de Belém (referência)
- 🏠 **Marcadores numerados**: Terrenos encontrados
- **Linhas azuis**: Rios e cursos d'água
- **Linhas vermelhas**: Rodovias e estradas
- **Áreas coloridas**: Zonas de risco ou áreas protegidas

### Controles do Mapa
- **+ / -**: Zoom in/out
- **Arrastar**: Mover o mapa
- **Botões "Ver no Mapa"**: Centralizar em um terreno específico

## 📊 Interpretando os Resultados

### Painel de Resultados
Cada terreno mostra:
- **ID do terreno**: Identificação única
- **Distância**: Quilômetros de Belém
- **Coordenadas**: Latitude e longitude
- **Critérios atendidos**: Badges coloridos indicando quais critérios foram atendidos

### Badges de Critérios
- 🟢 **Verde**: Critério totalmente atendido
- 🟡 **Amarelo**: Critério parcialmente atendido
- 🔴 **Vermelho**: Critério não atendido

### Estatísticas da Busca
- **Total encontrados**: Número de terrenos que atendem aos critérios
- **Qualidade média**: Pontuação média dos terrenos (0 a 1)
- **Dados utilizados**: Quais tipos de dados geográficos foram usados

## 💡 Dicas para Melhores Resultados

### ✅ Faça
- Use linguagem natural e clara
- Seja específico sobre distâncias
- Combine múltiplos critérios
- Experimente os exemplos fornecidos

### ❌ Evite
- Critérios muito restritivos (pode resultar em 0 terrenos)
- Linguagem muito técnica
- Distâncias muito pequenas (menos de 5 km)

## 🔧 Solução de Problemas

### "0 terrenos encontrados"
**Possíveis causas:**
- Critérios muito restritivos
- Distância muito pequena
- Combinação de critérios incompatíveis

**Soluções:**
- Aumente a distância máxima
- Remova alguns critérios
- Use os exemplos fornecidos

### "Status: Desconectado"
**Possíveis causas:**
- Servidor backend não está rodando
- Problema de conectividade

**Soluções:**
- Verifique se o backend está ativo
- Recarregue a página (F5)
- Aguarde alguns segundos e tente novamente

### Mapa não carrega
**Possíveis causas:**
- Conexão com internet lenta
- Problema com OpenStreetMap

**Soluções:**
- Aguarde o carregamento completo
- Recarregue a página
- Verifique sua conexão com internet

## 📱 Compatibilidade

### Navegadores Suportados
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

### Dispositivos
- ✅ Desktop/Laptop
- ✅ Tablet
- ✅ Smartphone (interface responsiva)

## 🎓 Exemplos Práticos

### Exemplo 1: Busca Básica
**Entrada**: "Terreno até 25 km de Belém"
**Resultado**: Lista todos os terrenos em um raio de 25 km

### Exemplo 2: Busca com Múltiplos Critérios
**Entrada**: "Quero um terreno próximo a rios, com acesso por rodovia e até 15 km de Belém"
**Resultado**: Terrenos que atendem todos os critérios, ordenados por qualidade

### Exemplo 3: Busca Focada em Segurança
**Entrada**: "Área rural segura, longe de áreas de risco, até 30 km de Belém"
**Resultado**: Terrenos em áreas consideradas seguras

## 📞 Precisa de Ajuda?

Se você encontrar problemas ou tiver dúvidas:
1. Consulte este guia novamente
2. Experimente os exemplos fornecidos na interface
3. Verifique se o backend está rodando
4. Recarregue a página e tente novamente

---

**Aproveite sua busca por terrenos! 🏡**

