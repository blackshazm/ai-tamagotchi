# 🤖 Projeto Tamagotchi-IA: Companheiro Digital Inteligente

## 🎯 Visão Geral

O **Tamagotchi-IA** é um companheiro digital avançado que combina inteligência artificial, memória persistente e processamento de documentos para criar uma experiência de interação verdadeiramente personalizada. Mais do que um chatbot, é um "amigo digital" que evolui, aprende e se lembra de suas conversas.

## 🏗️ Arquitetura do Sistema

O projeto é construído sobre uma arquitetura de microserviços desacoplada com quatro componentes principais:

### 🧠 Componentes Principais

1. **Frontend (Lobe Chat)** - Interface de usuário rica e extensível
2. **Backend (FastAPI)** - Núcleo de inteligência com RAG e memória
3. **Banco Vetorial (ChromaDB)** - Repositório de conhecimento e memória
4. **Motor de IA (Ollama)** - Modelos de linguagem e embeddings

### 📊 Fluxo de Dados

```
Usuário → Lobe Chat → Plugin Custom → FastAPI Backend → Ollama/ChromaDB
                                    ↓
                              Sistema de Memória
                                    ↓
                              Resposta Personalizada
```

## ✨ Funcionalidades Principais

### 🔍 RAG (Retrieval-Augmented Generation)
- Upload e processamento de documentos PDF
- Análise semântica de conteúdo
- Respostas contextualizadas baseadas em documentos

### 🧠 Sistema de Memória "Tamagotchi"
- **Memória de Curto Prazo**: Contexto da conversa atual
- **Memória de Longo Prazo**: Fatos, preferências e histórico do usuário
- **Estados Emocionais**: Energia, foco, humor que evoluem com as interações

### 🔌 Plugin Customizado
- Interface de upload de arquivos
- Visualização rica de relatórios
- Integração seamless com Lobe Chat

## 🚀 Início Rápido

### Pré-requisitos
- Docker e Docker Compose
- Python 3.11+
- Node.js 18+
- Git

### Instalação

1. **Clone o repositório**
```bash
git clone <repository-url>
cd tamagotchi-ia
```

2. **Configure as variáveis de ambiente**
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Inicie os serviços**
```bash
docker-compose up -d
```

4. **Acesse a aplicação**
- Lobe Chat: http://localhost:3210
- Backend API: http://localhost:8000
- ChromaDB: http://localhost:8001

## 📁 Estrutura do Projeto

```
tamagotchi-ia/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # Endpoints da API
│   │   ├── core/           # Configurações e utilitários
│   │   ├── models/         # Modelos de dados
│   │   ├── services/       # Lógica de negócio
│   │   └── main.py         # Aplicação principal
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               # Plugin Lobe Chat
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── deployment/             # Configurações de deploy
│   ├── docker-compose.yml
│   ├── nginx.conf
│   └── dyad-config.json
├── docs/                   # Documentação
└── scripts/               # Scripts utilitários
```

## 🔧 Configuração Avançada

### Modelos Ollama Recomendados
```bash
# Modelo principal para conversação
ollama pull llama3.1:8b

# Modelo para embeddings
ollama pull nomic-embed-text

# Modelo para análise de documentos
ollama pull mistral:7b
```

### Variáveis de Ambiente
```env
# Backend
OLLAMA_BASE_URL=http://ollama:11434
CHROMA_HOST=chromadb
CHROMA_PORT=8000

# Lobe Chat
OLLAMA_PROXY_URL=http://backend:8000/ollama-proxy
NEXT_PUBLIC_BASE_URL=http://localhost:3210
```

## 📖 Guias de Uso

### 1. Upload de Documentos
1. Acesse o Lobe Chat
2. Use o plugin "Tamagotchi Upload"
3. Faça upload do seu PDF
4. Aguarde o processamento
5. Faça perguntas sobre o documento

### 2. Conversação com Memória
1. Inicie uma conversa normal
2. O sistema automaticamente:
   - Extrai fatos sobre você
   - Armazena preferências
   - Lembra de conversas anteriores
3. Pergunte "Como você está se sentindo?" para ver o estado do Tamagotchi

### 3. Análise de Estado
- Acesse `/status` na API para ver métricas do sistema
- Monitore energia, foco e humor do seu companheiro digital

## 🔬 Desenvolvimento

### Executar em Modo de Desenvolvimento

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend Plugin:**
```bash
cd frontend
npm install
npm run dev
```

### Testes
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

## 🚀 Deploy em Produção

### Usando Dyad.sh
```bash
# Configure o projeto
dyad init

# Deploy
dyad up
```

### Usando Docker Swarm
```bash
docker stack deploy -c docker-compose.prod.yml tamagotchi
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

- [Lobe Chat](https://github.com/lobehub/lobe-chat) - Framework de UI
- [Ollama](https://ollama.ai/) - Motor de IA local
- [ChromaDB](https://www.trychroma.com/) - Banco de dados vetorial
- [FastAPI](https://fastapi.tiangolo.com/) - Framework web moderno

## 📞 Suporte

Para suporte e dúvidas:
- Abra uma [Issue](../../issues)
- Consulte a [Documentação](./docs/)
- Entre em contato: [seu-email@exemplo.com]

---

**"Seu companheiro digital que evolui com você"** 🤖✨