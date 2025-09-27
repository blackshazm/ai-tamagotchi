"""
Configuração e gerenciamento do ChromaDB
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions
from loguru import logger
from typing import Optional

from app.core.config import settings


# Cliente global do ChromaDB
_chroma_client: Optional[chromadb.Client] = None


def get_chroma_client() -> chromadb.Client:
    """Retorna o cliente ChromaDB singleton"""
    global _chroma_client
    if _chroma_client is None:
        raise RuntimeError("ChromaDB não foi inicializado. Chame init_chromadb() primeiro.")
    return _chroma_client


async def init_chromadb():
    """Inicializa o cliente ChromaDB e cria as coleções necessárias"""
    global _chroma_client
    
    try:
        # Configurar cliente ChromaDB
        chroma_settings = ChromaSettings(
            persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
            anonymized_telemetry=False
        )
        
        _chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIRECTORY,
            settings=chroma_settings
        )
        
        logger.info(f"ChromaDB conectado em: {settings.CHROMA_PERSIST_DIRECTORY}")
        
        # Criar coleções se não existirem
        await create_collections()
        
        logger.info("✅ ChromaDB inicializado com sucesso")
        
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar ChromaDB: {e}")
        raise


async def create_collections():
    """Cria as coleções necessárias no ChromaDB"""
    client = get_chroma_client()
    
    # Função de embedding (será substituída pelo Ollama)
    embedding_function = embedding_functions.DefaultEmbeddingFunction()
    
    collections_config = [
        {
            "name": settings.DOCUMENTS_COLLECTION,
            "metadata": {"description": "Documentos processados via RAG"}
        },
        {
            "name": settings.MEMORY_COLLECTION,
            "metadata": {"description": "Memória persistente do Tamagotchi"}
        },
        {
            "name": settings.CONVERSATIONS_COLLECTION,
            "metadata": {"description": "Histórico de conversas"}
        }
    ]
    
    for config in collections_config:
        try:
            # Verificar se a coleção já existe
            existing_collections = [col.name for col in client.list_collections()]
            
            if config["name"] not in existing_collections:
                collection = client.create_collection(
                    name=config["name"],
                    embedding_function=embedding_function,
                    metadata=config["metadata"]
                )
                logger.info(f"✅ Coleção '{config['name']}' criada")
            else:
                logger.info(f"📁 Coleção '{config['name']}' já existe")
                
        except Exception as e:
            logger.error(f"❌ Erro ao criar coleção '{config['name']}': {e}")
            raise


def get_documents_collection():
    """Retorna a coleção de documentos"""
    client = get_chroma_client()
    return client.get_collection(settings.DOCUMENTS_COLLECTION)


def get_memory_collection():
    """Retorna a coleção de memória"""
    client = get_chroma_client()
    return client.get_collection(settings.MEMORY_COLLECTION)


def get_conversations_collection():
    """Retorna a coleção de conversas"""
    client = get_chroma_client()
    return client.get_collection(settings.CONVERSATIONS_COLLECTION)


async def reset_collection(collection_name: str):
    """Reseta uma coleção específica (útil para desenvolvimento)"""
    try:
        client = get_chroma_client()
        
        # Deletar coleção se existir
        try:
            client.delete_collection(collection_name)
            logger.info(f"🗑️ Coleção '{collection_name}' deletada")
        except ValueError:
            logger.info(f"📁 Coleção '{collection_name}' não existia")
        
        # Recriar coleção
        embedding_function = embedding_functions.DefaultEmbeddingFunction()
        client.create_collection(
            name=collection_name,
            embedding_function=embedding_function
        )
        logger.info(f"✅ Coleção '{collection_name}' recriada")
        
    except Exception as e:
        logger.error(f"❌ Erro ao resetar coleção '{collection_name}': {e}")
        raise


async def get_collection_stats():
    """Retorna estatísticas das coleções"""
    try:
        client = get_chroma_client()
        stats = {}
        
        for collection_name in [
            settings.DOCUMENTS_COLLECTION,
            settings.MEMORY_COLLECTION,
            settings.CONVERSATIONS_COLLECTION
        ]:
            try:
                collection = client.get_collection(collection_name)
                count = collection.count()
                stats[collection_name] = {
                    "count": count,
                    "status": "active"
                }
            except Exception as e:
                stats[collection_name] = {
                    "count": 0,
                    "status": f"error: {str(e)}"
                }
        
        return stats
        
    except Exception as e:
        logger.error(f"❌ Erro ao obter estatísticas: {e}")
        return {"error": str(e)}


class ChromaDBManager:
    """Gerenciador de operações do ChromaDB"""
    
    def __init__(self):
        self.client = None
    
    async def initialize(self):
        """Inicializa o gerenciador"""
        self.client = get_chroma_client()
    
    async def add_documents(self, collection_name: str, documents: list, metadatas: list, ids: list):
        """Adiciona documentos a uma coleção"""
        try:
            collection = self.client.get_collection(collection_name)
            collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"✅ {len(documents)} documentos adicionados à coleção '{collection_name}'")
        except Exception as e:
            logger.error(f"❌ Erro ao adicionar documentos: {e}")
            raise
    
    async def query_documents(self, collection_name: str, query_texts: list, n_results: int = 5):
        """Consulta documentos em uma coleção"""
        try:
            collection = self.client.get_collection(collection_name)
            results = collection.query(
                query_texts=query_texts,
                n_results=n_results
            )
            return results
        except Exception as e:
            logger.error(f"❌ Erro ao consultar documentos: {e}")
            raise
    
    async def delete_documents(self, collection_name: str, ids: list):
        """Deleta documentos de uma coleção"""
        try:
            collection = self.client.get_collection(collection_name)
            collection.delete(ids=ids)
            logger.info(f"🗑️ {len(ids)} documentos deletados da coleção '{collection_name}'")
        except Exception as e:
            logger.error(f"❌ Erro ao deletar documentos: {e}")
            raise


# Instância global do gerenciador
_chromadb_manager: Optional[ChromaDBManager] = None


async def get_chromadb_manager() -> ChromaDBManager:
    """Retorna a instância global do ChromaDBManager"""
    global _chromadb_manager
    if _chromadb_manager is None:
        _chromadb_manager = ChromaDBManager()
        await _chromadb_manager.initialize()
    return _chromadb_manager