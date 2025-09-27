"""
Configurações centralizadas do Tamagotchi-IA
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os
from datetime import datetime


class Settings(BaseSettings):
    """Configurações da aplicação"""
    
    # Configurações básicas
    APP_NAME: str = "Tamagotchi-IA"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Configurações de rede
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3210", "http://localhost:3000"]
    
    # Configurações do Ollama
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    OLLAMA_EMBEDDING_MODEL: str = Field(default="nomic-embed-text", env="OLLAMA_EMBEDDING_MODEL")
    OLLAMA_CHAT_MODEL: str = Field(default="llama3.1:8b", env="OLLAMA_CHAT_MODEL")
    OLLAMA_TIMEOUT: int = Field(default=300, env="OLLAMA_TIMEOUT")
    
    # Configurações do ChromaDB
    CHROMA_HOST: str = Field(default="localhost", env="CHROMA_HOST")
    CHROMA_PORT: int = Field(default=8001, env="CHROMA_PORT")
    CHROMA_PERSIST_DIRECTORY: str = Field(default="./chroma_data", env="CHROMA_PERSIST_DIRECTORY")
    
    # Configurações de coleções
    DOCUMENTS_COLLECTION: str = "documents"
    MEMORY_COLLECTION: str = "user_memory"
    CONVERSATIONS_COLLECTION: str = "conversations"
    
    # Configurações de processamento
    CHUNK_SIZE: int = Field(default=1000, env="CHUNK_SIZE")
    CHUNK_OVERLAP: int = Field(default=200, env="CHUNK_OVERLAP")
    MAX_FILE_SIZE: int = Field(default=50 * 1024 * 1024, env="MAX_FILE_SIZE")  # 50MB
    
    # Configurações de memória Tamagotchi
    MEMORY_EXTRACTION_INTERVAL: int = Field(default=5, env="MEMORY_EXTRACTION_INTERVAL")  # mensagens
    MEMORY_SUMMARY_INTERVAL: int = Field(default=20, env="MEMORY_SUMMARY_INTERVAL")  # mensagens
    MAX_MEMORY_CONTEXT: int = Field(default=10, env="MAX_MEMORY_CONTEXT")  # memórias por consulta
    
    # Estados do Tamagotchi
    INITIAL_ENERGY: int = Field(default=80, env="INITIAL_ENERGY")
    INITIAL_FOCUS: int = Field(default=70, env="INITIAL_FOCUS")
    INITIAL_MOOD: str = Field(default="curious", env="INITIAL_MOOD")
    
    # Configurações de upload
    UPLOAD_DIRECTORY: str = Field(default="./uploads", env="UPLOAD_DIRECTORY")
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".txt", ".md", ".docx"]
    
    # Configurações de logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FILE: str = Field(default="tamagotchi.log", env="LOG_FILE")
    
    # Configurações de Redis (para tarefas assíncronas)
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # Configurações de segurança
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        env_ignore_empty = True
        extra = "ignore"
    
    def get_current_timestamp(self) -> str:
        """Retorna timestamp atual formatado"""
        return datetime.now().isoformat()
    
    def get_ollama_url(self, endpoint: str = "") -> str:
        """Constrói URL completa para Ollama"""
        return f"{self.OLLAMA_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    
    def get_chroma_url(self) -> str:
        """Constrói URL completa para ChromaDB"""
        return f"http://{self.CHROMA_HOST}:{self.CHROMA_PORT}"
    
    def ensure_directories(self):
        """Garante que os diretórios necessários existem"""
        os.makedirs(self.UPLOAD_DIRECTORY, exist_ok=True)
        os.makedirs(self.CHROMA_PERSIST_DIRECTORY, exist_ok=True)


# Instância global das configurações
settings = Settings()

# Garantir que os diretórios existem
settings.ensure_directories()