"""
Endpoints específicos para integração com Lobe Chat Plugin
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from typing import Dict, Any
import json
from pathlib import Path

from ..core.config import settings

router = APIRouter()

@router.get("/manifest.json")
async def get_plugin_manifest():
    """Retorna o manifesto do plugin para Lobe Chat"""
    
    manifest = {
        "api": {
            "type": "openapi",
            "url": f"http://{settings.HOST}:{settings.PORT}/openapi.json"
        },
        "identifier": "tamagotchi-ia",
        "ui": {
            "height": 600,
            "mode": "iframe",
            "url": f"http://{settings.HOST}:{settings.PORT}/plugin/ui"
        },
        "version": "1.0.0",
        "settings": {
            "type": "object",
            "properties": {
                "apiUrl": {
                    "type": "string",
                    "title": "API URL",
                    "description": "URL da API do Tamagotchi-IA",
                    "default": f"http://{settings.HOST}:{settings.PORT}"
                },
                "enableMemory": {
                    "type": "boolean",
                    "title": "Habilitar Memória",
                    "description": "Permite que o Tamagotchi use memória persistente",
                    "default": True
                },
                "tamagotchiName": {
                    "type": "string",
                    "title": "Nome do Tamagotchi",
                    "description": "Nome personalizado para seu Tamagotchi",
                    "default": settings.TAMAGOTCHI_NAME
                },
                "responseStyle": {
                    "type": "string",
                    "title": "Estilo de Resposta",
                    "description": "Como o Tamagotchi deve responder",
                    "enum": ["friendly", "professional", "playful", "wise"],
                    "default": "friendly"
                }
            },
            "required": ["apiUrl"]
        },
        "meta": {
            "avatar": "🤖",
            "tags": ["ai", "companion", "memory", "rag"],
            "title": "Tamagotchi-IA",
            "description": "Um companheiro digital inteligente com memória persistente e capacidades RAG",
            "author": "Tamagotchi Team"
        }
    }
    
    return JSONResponse(content=manifest)

@router.get("/ui", response_class=HTMLResponse)
async def get_plugin_ui():
    """Interface do usuário do plugin"""
    
    html_content = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Tamagotchi-IA Plugin</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                margin: 0;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                min-height: 100vh;
            }
            .container {
                max-width: 500px;
                margin: 0 auto;
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 30px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            }
            .tamagotchi {
                text-align: center;
                font-size: 4em;
                margin-bottom: 20px;
                animation: bounce 2s infinite;
            }
            @keyframes bounce {
                0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
                40% { transform: translateY(-10px); }
                60% { transform: translateY(-5px); }
            }
            .status-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
                margin: 20px 0;
            }
            .status-item {
                background: rgba(255, 255, 255, 0.2);
                padding: 15px;
                border-radius: 10px;
                text-align: center;
            }
            .status-label {
                font-size: 0.9em;
                opacity: 0.8;
                margin-bottom: 5px;
            }
            .status-value {
                font-size: 1.2em;
                font-weight: bold;
            }
            .progress-bar {
                width: 100%;
                height: 8px;
                background: rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                margin-top: 8px;
                overflow: hidden;
            }
            .progress-fill {
                height: 100%;
                background: linear-gradient(90deg, #4CAF50, #8BC34A);
                border-radius: 4px;
                transition: width 0.3s ease;
            }
            .commands {
                margin-top: 30px;
            }
            .command-item {
                background: rgba(255, 255, 255, 0.1);
                padding: 10px 15px;
                margin: 8px 0;
                border-radius: 8px;
                font-family: monospace;
                font-size: 0.9em;
            }
            .refresh-btn {
                background: rgba(255, 255, 255, 0.2);
                border: none;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                cursor: pointer;
                margin-top: 20px;
                width: 100%;
                font-size: 1em;
                transition: background 0.3s ease;
            }
            .refresh-btn:hover {
                background: rgba(255, 255, 255, 0.3);
            }
            .mood-indicator {
                display: inline-block;
                margin-left: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="tamagotchi" id="tamagotchi">🤖</div>
            
            <h2 style="text-align: center; margin-bottom: 30px;">Tamagotchi-IA</h2>
            
            <div class="status-grid">
                <div class="status-item">
                    <div class="status-label">Energia</div>
                    <div class="status-value" id="energy">--</div>
                    <div class="progress-bar">
                        <div class="progress-fill" id="energy-bar"></div>
                    </div>
                </div>
                
                <div class="status-item">
                    <div class="status-label">Foco</div>
                    <div class="status-value" id="focus">--</div>
                    <div class="progress-bar">
                        <div class="progress-fill" id="focus-bar"></div>
                    </div>
                </div>
                
                <div class="status-item">
                    <div class="status-label">Humor</div>
                    <div class="status-value" id="mood">
                        -- <span class="mood-indicator" id="mood-emoji">😊</span>
                    </div>
                </div>
                
                <div class="status-item">
                    <div class="status-label">Memórias</div>
                    <div class="status-value" id="memories">--</div>
                </div>
            </div>
            
            <div class="commands">
                <h3>Comandos Disponíveis:</h3>
                <div class="command-item">/status - Ver estado atual</div>
                <div class="command-item">/memory &lt;consulta&gt; - Buscar memórias</div>
                <div class="command-item">/upload &lt;arquivo&gt; - Enviar documento</div>
                <div class="command-item">/reset - Reiniciar estado</div>
            </div>
            
            <button class="refresh-btn" onclick="loadStatus()">🔄 Atualizar Status</button>
        </div>

        <script>
            const moodEmojis = {
                'happy': '😊',
                'sad': '😢',
                'excited': '🤩',
                'neutral': '😐',
                'tired': '😴',
                'focused': '🤔'
            };

            async function loadStatus() {
                try {
                    const response = await fetch('/api/v1/tamagotchi/state');
                    const data = await response.json();
                    
                    // Atualizar valores
                    document.getElementById('energy').textContent = data.energy + '%';
                    document.getElementById('focus').textContent = data.focus + '%';
                    document.getElementById('mood').innerHTML = 
                        data.mood + ' <span class="mood-indicator">' + 
                        (moodEmojis[data.mood] || '😊') + '</span>';
                    
                    // Atualizar barras de progresso
                    document.getElementById('energy-bar').style.width = data.energy + '%';
                    document.getElementById('focus-bar').style.width = data.focus + '%';
                    
                    // Atualizar emoji do Tamagotchi baseado no estado
                    let tamagotchiEmoji = '🤖';
                    if (data.energy < 30) tamagotchiEmoji = '😴';
                    else if (data.mood === 'happy') tamagotchiEmoji = '😊';
                    else if (data.mood === 'excited') tamagotchiEmoji = '🤩';
                    
                    document.getElementById('tamagotchi').textContent = tamagotchiEmoji;
                    
                    // Buscar informações de memória
                    const memoryResponse = await fetch('/api/v1/memory/search', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ query: '', max_results: 1 })
                    });
                    
                    if (memoryResponse.ok) {
                        const memoryData = await memoryResponse.json();
                        document.getElementById('memories').textContent = memoryData.total_found || 0;
                    }
                    
                } catch (error) {
                    console.error('Erro ao carregar status:', error);
                    document.getElementById('energy').textContent = 'Erro';
                    document.getElementById('focus').textContent = 'Erro';
                    document.getElementById('mood').textContent = 'Erro';
                }
            }

            // Carregar status inicial
            loadStatus();
            
            // Atualizar a cada 30 segundos
            setInterval(loadStatus, 30000);
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)

@router.get("/config")
async def get_plugin_config():
    """Retorna configuração atual do plugin"""
    
    config = {
        "name": settings.TAMAGOTCHI_NAME,
        "version": "1.0.0",
        "api_url": f"http://{settings.HOST}:{settings.PORT}",
        "features": {
            "memory": True,
            "rag": True,
            "file_upload": True,
            "streaming": True
        },
        "models": {
            "chat": settings.OLLAMA_CHAT_MODEL,
            "embedding": settings.OLLAMA_EMBEDDING_MODEL
        },
        "limits": {
            "max_file_size_mb": settings.MAX_FILE_SIZE_MB,
            "max_chunk_size": settings.MAX_CHUNK_SIZE,
            "max_memories": settings.MAX_LONG_TERM_MEMORIES
        }
    }
    
    return JSONResponse(content=config)

@router.post("/config")
async def update_plugin_config(config: Dict[str, Any]):
    """Atualiza configuração do plugin"""
    
    # Aqui você pode implementar lógica para atualizar configurações
    # Por enquanto, apenas retorna sucesso
    
    return JSONResponse(content={
        "status": "success",
        "message": "Configuração atualizada com sucesso",
        "config": config
    })

@router.get("/stats")
async def get_plugin_stats():
    """Retorna estatísticas do plugin"""
    
    try:
        # Importar serviços aqui para evitar dependências circulares
        from ..services.memory_service import TamagotchiMemoryService
        from ..core.database import get_collection_stats
        
        # Estatísticas das coleções
        docs_stats = await get_collection_stats(settings.DOCUMENTS_COLLECTION)
        memory_stats = await get_collection_stats(settings.MEMORY_COLLECTION)
        conv_stats = await get_collection_stats(settings.CONVERSATIONS_COLLECTION)
        
        stats = {
            "collections": {
                "documents": docs_stats,
                "memory": memory_stats,
                "conversations": conv_stats
            },
            "total_interactions": memory_stats.get("count", 0),
            "plugin_version": "1.0.0",
            "uptime": "N/A"  # Implementar se necessário
        }
        
        return JSONResponse(content=stats)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter estatísticas: {str(e)}")