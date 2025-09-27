"""
Tamagotchi-IA Backend
Aplicação principal FastAPI para o companheiro digital inteligente
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
from loguru import logger

from app.core.config import settings
from app.core.database import init_chromadb
from app.api.endpoints import router as endpoints_router
from app.api.plugin import router as plugin_router
from app.services.ollama_service import OllamaService
from app.services.memory_service import TamagotchiMemoryService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação"""
    logger.info("🚀 Iniciando Tamagotchi-IA Backend...")
    
    # Inicializar ChromaDB
    await init_chromadb()
    logger.info("✅ ChromaDB inicializado")
    
    # Inicializar serviços
    ollama_service = OllamaService()
    try:
        await ollama_service.health_check()
        logger.info("✅ Ollama conectado")
    except Exception as e:
        logger.warning(f"⚠️ Ollama não disponível durante inicialização: {e}")
        logger.info("📡 Continuando inicialização sem Ollama (será testado nas requisições)")
    
    # memory_service = TamagotchiMemoryService()  # Será inicializado via dependency injection
    # await memory_service.initialize()
    logger.info("✅ Sistema de memória configurado")
    
    logger.info("🎯 Tamagotchi-IA Backend pronto!")
    
    yield
    
    logger.info("🔄 Finalizando Tamagotchi-IA Backend...")


# Criar aplicação FastAPI
app = FastAPI(
    title="Tamagotchi-IA Backend",
    description="Backend inteligente para companheiro digital com RAG e memória persistente",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(endpoints_router, prefix="/api/v1")
app.include_router(plugin_router, prefix="/plugin")


@app.get("/")
async def root():
    """Endpoint raiz com informações do sistema"""
    return {
        "message": "🤖 Tamagotchi-IA Backend",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Verificação de saúde do sistema"""
    try:
        # Verificar Ollama
        ollama_service = OllamaService()
        ollama_status = await ollama_service.health_check()
        
        # Verificar ChromaDB
        from app.core.database import get_chroma_client
        chroma_client = get_chroma_client()
        chroma_status = chroma_client.heartbeat() is not None
        
        return {
            "status": "healthy",
            "services": {
                "ollama": "online" if ollama_status else "offline",
                "chromadb": "online" if chroma_status else "offline"
            },
            "timestamp": settings.get_current_timestamp()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handler global para exceções"""
    logger.error(f"Erro não tratado: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno do servidor"}
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )