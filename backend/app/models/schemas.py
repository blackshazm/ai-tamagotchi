"""
Modelos Pydantic para a API do Tamagotchi-IA
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class TamagotchiMood(str, Enum):
    """Estados de humor do Tamagotchi"""
    HAPPY = "happy"
    CURIOUS = "curious"
    EXCITED = "excited"
    CALM = "calm"
    TIRED = "tired"
    CONFUSED = "confused"
    FOCUSED = "focused"
    PLAYFUL = "playful"
    CONTEMPLATIVE = "contemplative"


class MemoryEntry(BaseModel):
    """Entrada de memória do Tamagotchi"""
    id: str = Field(..., description="ID único da memória")
    content: str = Field(..., description="Conteúdo da memória")
    memory_type: str = Field(..., description="Tipo de memória")
    importance: float = Field(..., description="Importância da memória")
    timestamp: datetime = Field(default_factory=datetime.now)
    access_count: int = Field(default=0, description="Número de acessos")
    last_accessed: Optional[datetime] = Field(default=None, description="Último acesso")


class ChatMessage(BaseModel):
    """Mensagem de chat"""
    role: str = Field(..., description="Papel da mensagem (user/assistant)")
    content: str = Field(..., description="Conteúdo da mensagem")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Requisição de chat"""
    message: str = Field(..., description="Mensagem do usuário")
    conversation_history: List[ChatMessage] = Field(default=[], description="Histórico da conversa")
    context: Optional[Dict[str, Any]] = Field(default={}, description="Contexto adicional")


class ChatResponse(BaseModel):
    """Resposta de chat"""
    response: str = Field(..., description="Resposta do Tamagotchi")
    emotion: str = Field(..., description="Emoção atual do Tamagotchi")
    energy: int = Field(..., description="Nível de energia")
    happiness: int = Field(..., description="Nível de felicidade")
    knowledge: int = Field(..., description="Nível de conhecimento")
    response_time: float = Field(..., description="Tempo de resposta em segundos")
    timestamp: datetime = Field(default_factory=datetime.now)


class QueryRequest(BaseModel):
    """Requisição de consulta a documentos"""
    query: str = Field(..., description="Consulta a ser realizada")
    max_results: int = Field(default=5, description="Número máximo de resultados")
    similarity_threshold: float = Field(default=0.7, description="Limiar de similaridade")


class QueryResponse(BaseModel):
    """Resposta de consulta a documentos"""
    results: List[Dict[str, Any]] = Field(..., description="Resultados da consulta")
    total_results: int = Field(..., description="Total de resultados encontrados")
    query_time: float = Field(..., description="Tempo da consulta em segundos")


class DocumentUploadResponse(BaseModel):
    """Resposta de upload de documento"""
    file_id: str = Field(..., description="ID único do arquivo")
    filename: str = Field(..., description="Nome do arquivo")
    status: str = Field(..., description="Status do processamento")
    message: str = Field(..., description="Mensagem de status")
    upload_time: datetime = Field(default_factory=datetime.now)


class DocumentProcessingStatus(BaseModel):
    """Status de processamento de documento"""
    file_id: str = Field(..., description="ID do arquivo")
    status: str = Field(..., description="Status atual")
    progress: float = Field(default=0.0, description="Progresso em porcentagem")
    message: str = Field(..., description="Mensagem de status")
    chunks_processed: int = Field(default=0, description="Chunks processados")
    total_chunks: int = Field(default=0, description="Total de chunks")


class MemorySearchRequest(BaseModel):
    """Requisição de busca na memória"""
    query: str = Field(..., description="Consulta de busca")
    memory_type: Optional[str] = Field(default=None, description="Tipo de memória")
    limit: int = Field(default=10, description="Limite de resultados")


class MemorySearchResponse(BaseModel):
    """Resposta de busca na memória"""
    memories: List[Dict[str, Any]] = Field(..., description="Memórias encontradas")
    total_found: int = Field(..., description="Total encontrado")
    search_time: float = Field(..., description="Tempo de busca")


class TamagotchiState(BaseModel):
    """Estado atual do Tamagotchi"""
    energy: int = Field(..., description="Nível de energia (0-100)")
    happiness: int = Field(..., description="Nível de felicidade (0-100)")
    knowledge: int = Field(..., description="Nível de conhecimento (0-100)")
    focus: int = Field(default=70, description="Nível de foco (0-100)")
    mood: TamagotchiMood = Field(..., description="Humor atual")
    last_interaction: Optional[datetime] = Field(default=None, description="Última interação")
    total_interactions: int = Field(default=0, description="Total de interações")
    documents_learned: int = Field(default=0, description="Documentos aprendidos")


class SystemStatus(BaseModel):
    """Status do sistema"""
    status: str = Field(..., description="Status geral do sistema")
    uptime: float = Field(..., description="Tempo de atividade em segundos")
    memory_usage: Dict[str, Any] = Field(..., description="Uso de memória")
    database_status: Dict[str, Any] = Field(..., description="Status do banco de dados")
    ollama_status: Dict[str, Any] = Field(..., description="Status do Ollama")
    tamagotchi_state: TamagotchiState = Field(..., description="Estado do Tamagotchi")