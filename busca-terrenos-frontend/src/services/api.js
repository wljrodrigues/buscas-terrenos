import axios from 'axios'

// Configuração base da API
const API_BASE_URL = 'http://localhost:5002/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Interceptor para tratamento de erros
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Erro na API:', error)
    
    if (error.response) {
      // Erro com resposta do servidor
      const errorMessage = error.response.data?.erro || 'Erro no servidor'
      const errorDetails = error.response.data?.detalhes || ''
      
      throw new Error(`${errorMessage}${errorDetails ? ': ' + errorDetails : ''}`)
    } else if (error.request) {
      // Erro de rede
      throw new Error('Erro de conexão com o servidor. Verifique se o backend está rodando.')
    } else {
      // Outro tipo de erro
      throw new Error('Erro inesperado: ' + error.message)
    }
  }
)

// Serviços da API
export const apiService = {
  // Buscar terrenos
  async buscarTerrenos(texto) {
    try {
      const response = await api.post('/buscar', { texto })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Validar texto de busca
  async validarTexto(texto) {
    try {
      const response = await api.post('/validar-texto', { texto })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Obter APIs disponíveis
  async obterApisDisponiveis() {
    try {
      const response = await api.get('/apis-disponiveis')
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Obter exemplo de busca
  async obterExemplo() {
    try {
      const response = await api.get('/exemplo')
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Testar conexão com a API
  async testarConexao() {
    try {
      const response = await api.get('/exemplo')
      return { sucesso: true, dados: response.data }
    } catch (error) {
      return { sucesso: false, erro: error.message }
    }
  }
}

export default apiService

