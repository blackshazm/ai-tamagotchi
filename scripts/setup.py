#!/usr/bin/env python3
"""
Script de configuração inicial do Tamagotchi-IA
"""

import os
import sys
import subprocess
import asyncio
import httpx
from pathlib import Path

# Adiciona o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))

async def check_ollama_connection():
    """Verifica conexão com Ollama"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:11434/api/tags", timeout=10.0)
            return response.status_code == 200
    except:
        return False

async def pull_required_models():
    """Baixa modelos necessários"""
    models = [
        "llama3.2:3b",  # Modelo de chat
        "nomic-embed-text"  # Modelo de embeddings
    ]
    
    for model in models:
        print(f"Baixando modelo {model}...")
        try:
            process = await asyncio.create_subprocess_exec(
                "ollama", "pull", model,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                print(f"✅ Modelo {model} baixado com sucesso")
            else:
                print(f"❌ Erro ao baixar {model}: {stderr.decode()}")
        except Exception as e:
            print(f"❌ Erro ao baixar {model}: {e}")

def create_env_file():
    """Cria arquivo .env com configurações padrão"""
    env_content = """# Configurações do Tamagotchi-IA

# Aplicação
APP_NAME=Tamagotchi-IA
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Rede
HOST=0.0.0.0
PORT=8000
ALLOWED_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=llama3.2:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text

# ChromaDB
CHROMADB_HOST=localhost
CHROMADB_PORT=8001
CHROMADB_PERSIST_DIR=./data/chromadb

# Processamento
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_FILE_SIZE=10485760

# Tamagotchi
INITIAL_ENERGY=80
INITIAL_FOCUS=70
INITIAL_MOOD=curious
MEMORY_RETENTION_DAYS=30

# Upload
UPLOAD_DIR=./data/uploads
ALLOWED_EXTENSIONS=[".pdf"]

# Logging
LOG_DIR=./logs
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s

# Redis (opcional)
REDIS_URL=redis://localhost:6379

# Segurança
SECRET_KEY=your-secret-key-here-change-in-production
"""
    
    env_path = Path(__file__).parent.parent / "backend" / ".env"
    with open(env_path, "w") as f:
        f.write(env_content)
    
    print(f"✅ Arquivo .env criado em {env_path}")

def create_directories():
    """Cria diretórios necessários"""
    base_path = Path(__file__).parent.parent
    
    directories = [
        "backend/data/uploads",
        "backend/data/chromadb", 
        "backend/logs",
        "lobe-chat/plugins/tamagotchi",
        "nginx"
    ]
    
    for directory in directories:
        dir_path = base_path / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✅ Diretório criado: {dir_path}")

async def main():
    """Função principal de configuração"""
    print("🤖 Configurando Tamagotchi-IA...")
    print("=" * 50)
    
    # 1. Criar diretórios
    print("\n📁 Criando diretórios...")
    create_directories()
    
    # 2. Criar arquivo .env
    print("\n⚙️ Criando configurações...")
    create_env_file()
    
    # 3. Verificar Ollama
    print("\n🔍 Verificando Ollama...")
    if await check_ollama_connection():
        print("✅ Ollama está rodando")
        
        # 4. Baixar modelos
        print("\n📥 Baixando modelos necessários...")
        await pull_required_models()
    else:
        print("❌ Ollama não está rodando")
        print("💡 Inicie o Ollama primeiro: ollama serve")
        print("💡 Ou use Docker: docker-compose -f docker-compose.dev.yml up ollama")
    
    print("\n" + "=" * 50)
    print("🎉 Configuração concluída!")
    print("\n📋 Próximos passos:")
    print("1. Instalar dependências: pip install -r backend/requirements.txt")
    print("2. Iniciar serviços: docker-compose -f docker-compose.dev.yml up")
    print("3. Iniciar backend: cd backend && uvicorn app.main:app --reload")
    print("4. Acessar documentação: http://localhost:8000/docs")

if __name__ == "__main__":
    asyncio.run(main())