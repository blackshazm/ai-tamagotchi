"""
Serviço de integração com Ollama
"""

import asyncio
import httpx
import logging
from typing import List, Dict, Any, Optional, AsyncGenerator
from ..core.config import settings

logger = logging.getLogger(__name__)


class OllamaService:
    """Serviço para comunicação com Ollama"""
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.chat_model = settings.OLLAMA_CHAT_MODEL
        self.embedding_model = settings.OLLAMA_EMBEDDING_MODEL
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def is_available(self) -> bool:
        """Verifica se o Ollama está disponível"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Erro ao verificar disponibilidade do Ollama: {e}")
            return False
    
    async def health_check(self) -> bool:
        """Verifica saúde do serviço Ollama"""
        return await self.is_available()
    
    async def list_models(self) -> List[Dict[str, Any]]:
        """Lista modelos disponíveis"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return data.get("models", [])
            return []
        except Exception as e:
            logger.error(f"Erro ao listar modelos: {e}")
            return []
    
    async def generate_chat_response(
        self, 
        messages: List[Dict[str, str]], 
        stream: bool = False
    ) -> str:
        """Gera resposta de chat"""
        try:
            payload = {
                "model": self.chat_model,
                "messages": messages,
                "stream": stream
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            
            if response.status_code == 200:
                if stream:
                    # Para streaming, retornamos apenas a primeira resposta por simplicidade
                    lines = response.text.strip().split('\n')
                    for line in lines:
                        if line:
                            try:
                                import json
                                data = json.loads(line)
                                if 'message' in data and 'content' in data['message']:
                                    return data['message']['content']
                            except:
                                continue
                    return "Desculpe, não consegui gerar uma resposta."
                else:
                    data = response.json()
                    if 'message' in data and 'content' in data['message']:
                        return data['message']['content']
            
            logger.error(f"Erro na resposta do Ollama: {response.status_code}")
            return "Desculpe, não consegui gerar uma resposta no momento."
            
        except Exception as e:
            logger.error(f"Erro ao gerar resposta: {e}")
            return "Desculpe, ocorreu um erro ao processar sua mensagem."
    
    async def generate_chat_stream(
        self, 
        messages: List[Dict[str, str]]
    ) -> AsyncGenerator[str, None]:
        """Gera resposta de chat em streaming"""
        try:
            payload = {
                "model": self.chat_model,
                "messages": messages,
                "stream": True
            }
            
            async with self.client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=payload
            ) as response:
                if response.status_code == 200:
                    async for line in response.aiter_lines():
                        if line:
                            try:
                                import json
                                data = json.loads(line)
                                if 'message' in data and 'content' in data['message']:
                                    content = data['message']['content']
                                    if content:
                                        yield content
                            except:
                                continue
                else:
                    yield "Erro ao conectar com o modelo de linguagem."
                    
        except Exception as e:
            logger.error(f"Erro no streaming: {e}")
            yield "Erro ao processar a mensagem."
    
    async def generate_embeddings(self, text: str) -> List[float]:
        """Gera embeddings para um texto"""
        try:
            payload = {
                "model": self.embedding_model,
                "prompt": text
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/embeddings",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("embedding", [])
            
            logger.error(f"Erro ao gerar embeddings: {response.status_code}")
            return []
            
        except Exception as e:
            logger.error(f"Erro ao gerar embeddings: {e}")
            return []
    
    async def pull_model(self, model_name: str) -> bool:
        """Baixa um modelo"""
        try:
            payload = {"name": model_name}
            
            response = await self.client.post(
                f"{self.base_url}/api/pull",
                json=payload
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Erro ao baixar modelo: {e}")
            return False


# Instância global do serviço
ollama_service = OllamaService()