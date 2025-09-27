#!/usr/bin/env python3
"""
Script para iniciar o ambiente de desenvolvimento do Tamagotchi-IA
"""

import subprocess
import sys
import time
import os
from pathlib import Path
import asyncio
import httpx

def run_command(command, cwd=None, shell=True):
    """Executa comando e retorna resultado"""
    try:
        result = subprocess.run(
            command,
            shell=shell,
            cwd=cwd,
            capture_output=True,
            text=True
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_docker():
    """Verifica se Docker está disponível"""
    print("🐳 Verificando Docker...")
    success, stdout, stderr = run_command("docker --version")
    
    if success:
        print(f"✅ Docker encontrado: {stdout.strip()}")
        return True
    else:
        print("❌ Docker não encontrado. Instale o Docker Desktop.")
        return False

def check_docker_compose():
    """Verifica se Docker Compose está disponível"""
    print("🐳 Verificando Docker Compose...")
    success, stdout, stderr = run_command("docker compose version")
    
    if success:
        print(f"✅ Docker Compose encontrado: {stdout.strip()}")
        return True
    else:
        print("❌ Docker Compose não encontrado.")
        return False

async def wait_for_service(url, service_name, max_attempts=30):
    """Aguarda serviço ficar disponível"""
    print(f"⏳ Aguardando {service_name}...")
    
    for attempt in range(max_attempts):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url)
                if response.status_code == 200:
                    print(f"✅ {service_name} está disponível!")
                    return True
        except:
            pass
        
        if attempt < max_attempts - 1:
            await asyncio.sleep(2)
    
    print(f"❌ {service_name} não ficou disponível após {max_attempts * 2}s")
    return False

def start_infrastructure():
    """Inicia infraestrutura com Docker Compose"""
    print("🚀 Iniciando infraestrutura...")
    
    project_root = Path(__file__).parent.parent
    
    # Para serviços de desenvolvimento
    success, stdout, stderr = run_command(
        "docker compose -f docker-compose.dev.yml up -d",
        cwd=project_root
    )
    
    if success:
        print("✅ Infraestrutura iniciada com sucesso!")
        print("   - Ollama: http://localhost:11434")
        print("   - ChromaDB: http://localhost:8001")
        print("   - Redis: localhost:6379")
        return True
    else:
        print(f"❌ Erro ao iniciar infraestrutura: {stderr}")
        return False

def install_backend_dependencies():
    """Instala dependências do backend"""
    print("📦 Instalando dependências do backend...")
    
    backend_path = Path(__file__).parent.parent / "backend"
    
    # Verifica se requirements.txt existe
    requirements_file = backend_path / "requirements.txt"
    if not requirements_file.exists():
        print("❌ Arquivo requirements.txt não encontrado!")
        return False
    
    success, stdout, stderr = run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        cwd=backend_path
    )
    
    if success:
        print("✅ Dependências instaladas com sucesso!")
        return True
    else:
        print(f"❌ Erro ao instalar dependências: {stderr}")
        return False

def start_backend():
    """Inicia o backend FastAPI"""
    print("🚀 Iniciando backend FastAPI...")
    
    backend_path = Path(__file__).parent.parent / "backend"
    
    # Define variáveis de ambiente
    env = os.environ.copy()
    env.update({
        "PYTHONPATH": str(backend_path),
        "ENVIRONMENT": "development"
    })
    
    try:
        # Inicia o servidor em background
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
            cwd=backend_path,
            env=env
        )
        
        print("✅ Backend iniciado!")
        print("   - API: http://localhost:8000")
        print("   - Docs: http://localhost:8000/docs")
        
        return process
    except Exception as e:
        print(f"❌ Erro ao iniciar backend: {e}")
        return None

async def setup_ollama_models():
    """Configura modelos do Ollama"""
    print("🤖 Configurando modelos do Ollama...")
    
    models = [
        "llama3.2:3b",
        "nomic-embed-text"
    ]
    
    for model in models:
        print(f"📥 Baixando modelo {model}...")
        success, stdout, stderr = run_command(f"docker exec tamagotchi-ollama ollama pull {model}")
        
        if success:
            print(f"✅ Modelo {model} baixado com sucesso!")
        else:
            print(f"❌ Erro ao baixar modelo {model}: {stderr}")

async def main():
    """Função principal"""
    print("🤖 Tamagotchi-IA - Ambiente de Desenvolvimento")
    print("=" * 50)
    
    # Verificações iniciais
    if not check_docker():
        return False
    
    if not check_docker_compose():
        return False
    
    # Instala dependências
    if not install_backend_dependencies():
        return False
    
    # Inicia infraestrutura
    if not start_infrastructure():
        return False
    
    # Aguarda serviços ficarem disponíveis
    services = [
        ("http://localhost:11434/api/tags", "Ollama"),
        ("http://localhost:8001/api/v1/heartbeat", "ChromaDB"),
    ]
    
    for url, name in services:
        if not await wait_for_service(url, name):
            return False
    
    # Configura modelos do Ollama
    await setup_ollama_models()
    
    # Inicia backend
    backend_process = start_backend()
    if not backend_process:
        return False
    
    # Aguarda backend ficar disponível
    if not await wait_for_service("http://localhost:8000/health", "Backend FastAPI"):
        backend_process.terminate()
        return False
    
    print("\n" + "=" * 50)
    print("🎉 AMBIENTE DE DESENVOLVIMENTO PRONTO!")
    print("=" * 50)
    print("📍 URLs importantes:")
    print("   - Backend API: http://localhost:8000")
    print("   - API Docs: http://localhost:8000/docs")
    print("   - Ollama: http://localhost:11434")
    print("   - ChromaDB: http://localhost:8001")
    print("\n💡 Para testar o sistema, execute:")
    print("   python scripts/test_system.py")
    print("\n⏹️ Para parar os serviços:")
    print("   docker compose -f docker-compose.dev.yml down")
    
    try:
        print("\n⌨️ Pressione Ctrl+C para parar o backend...")
        backend_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Parando backend...")
        backend_process.terminate()
        backend_process.wait()
    
    return True

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Operação cancelada pelo usuário.")
        sys.exit(1)