#!/usr/bin/env python3
"""
Script de teste do sistema Tamagotchi-IA
"""

import asyncio
import httpx
import json
from pathlib import Path
import sys

# Adiciona o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))

BASE_URL = "http://localhost:8000"

async def test_health():
    """Testa endpoint de saúde"""
    print("🔍 Testando health check...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health")
            
            if response.status_code == 200:
                print("✅ Health check OK")
                return True
            else:
                print(f"❌ Health check falhou: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Erro no health check: {e}")
        return False

async def test_system_status():
    """Testa status do sistema"""
    print("🔍 Testando status do sistema...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/api/v1/system/status")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Status do sistema OK")
                print(f"   Status geral: {data.get('status')}")
                print(f"   Serviços: {data.get('services')}")
                return True
            else:
                print(f"❌ Status do sistema falhou: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Erro no status do sistema: {e}")
        return False

async def test_tamagotchi_state():
    """Testa estado do Tamagotchi"""
    print("🔍 Testando estado do Tamagotchi...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/api/v1/tamagotchi/state")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Estado do Tamagotchi OK")
                print(f"   Energia: {data.get('energy')}")
                print(f"   Foco: {data.get('focus')}")
                print(f"   Humor: {data.get('mood')}")
                return True
            else:
                print(f"❌ Estado do Tamagotchi falhou: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Erro no estado do Tamagotchi: {e}")
        return False

async def test_chat():
    """Testa funcionalidade de chat"""
    print("🔍 Testando chat...")
    
    try:
        chat_request = {
            "message": "Olá! Como você está?",
            "conversation_history": [],
            "include_memory": True
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{BASE_URL}/api/v1/chat",
                json=chat_request
            )
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Chat OK")
                print(f"   Resposta: {data.get('message')[:100]}...")
                print(f"   Tempo: {data.get('processing_time'):.2f}s")
                return True
            else:
                print(f"❌ Chat falhou: {response.status_code}")
                print(f"   Erro: {response.text}")
                return False
    except Exception as e:
        print(f"❌ Erro no chat: {e}")
        return False

async def test_memory_search():
    """Testa busca na memória"""
    print("🔍 Testando busca na memória...")
    
    try:
        search_request = {
            "query": "teste",
            "max_results": 5,
            "min_importance": 0.0
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BASE_URL}/api/v1/memory/search",
                json=search_request
            )
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Busca na memória OK")
                print(f"   Memórias encontradas: {data.get('total_found')}")
                return True
            else:
                print(f"❌ Busca na memória falhou: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Erro na busca na memória: {e}")
        return False

async def test_ollama_connection():
    """Testa conexão com Ollama"""
    print("🔍 Testando conexão com Ollama...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:11434/api/tags")
            
            if response.status_code == 200:
                data = response.json()
                models = [model["name"] for model in data.get("models", [])]
                print("✅ Ollama OK")
                print(f"   Modelos disponíveis: {len(models)}")
                for model in models[:3]:  # Mostra apenas os primeiros 3
                    print(f"   - {model}")
                return True
            else:
                print(f"❌ Ollama falhou: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Erro na conexão com Ollama: {e}")
        return False

async def test_chromadb_connection():
    """Testa conexão com ChromaDB"""
    print("🔍 Testando conexão com ChromaDB...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8001/api/v1/heartbeat")
            
            if response.status_code == 200:
                print("✅ ChromaDB OK")
                return True
            else:
                print(f"❌ ChromaDB falhou: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Erro na conexão com ChromaDB: {e}")
        return False

async def run_all_tests():
    """Executa todos os testes"""
    print("🤖 Testando Sistema Tamagotchi-IA")
    print("=" * 50)
    
    tests = [
        ("Ollama", test_ollama_connection),
        ("ChromaDB", test_chromadb_connection),
        ("Health Check", test_health),
        ("Status do Sistema", test_system_status),
        ("Estado do Tamagotchi", test_tamagotchi_state),
        ("Chat", test_chat),
        ("Busca na Memória", test_memory_search),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Erro inesperado em {test_name}: {e}")
            results.append((test_name, False))
    
    # Resumo
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:.<30} {status}")
        if result:
            passed += 1
    
    print("-" * 50)
    print(f"Total: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 Todos os testes passaram! Sistema funcionando corretamente.")
    else:
        print("⚠️ Alguns testes falharam. Verifique a configuração.")
    
    return passed == total

async def main():
    """Função principal"""
    success = await run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())