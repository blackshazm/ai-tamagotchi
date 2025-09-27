"""
Endpoints da API do Tamagotchi-IA
"""

import os
import uuid
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, BackgroundTasks, Depends
from fastapi.responses import StreamingResponse
import logging

from ..models.schemas import (
    ChatRequest, ChatResponse, QueryRequest, QueryResponse,
    DocumentUploadResponse, DocumentProcessingStatus, SystemStatus,
    MemorySearchRequest, MemorySearchResponse, TamagotchiState
)
from ..services.ollama_service import ollama_service
from ..services.memory_service import TamagotchiMemoryService
from ..core.database import ChromaDBManager, get_chromadb_manager
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Dependências
async def get_memory_service() -> TamagotchiMemoryService:
    """Retorna instância do serviço de memória"""
    db_manager = await get_chromadb_manager()
    return TamagotchiMemoryService(db_manager)


@router.post("/chat", response_model=ChatResponse)
async def chat_with_tamagotchi(
    request: ChatRequest,
    memory_service: TamagotchiMemoryService = Depends(get_memory_service)
):
    """Endpoint principal para chat com o Tamagotchi"""
    
    start_time = datetime.now()
    
    try:
        # Gera prompt personalizado baseado no estado e memórias
        personalized_prompt = await memory_service.generate_personalized_prompt(request.message)
        
        # Prepara histórico de conversa
        messages = []
        for msg in request.conversation_history[-5:]:  # Últimas 5 mensagens
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Adiciona mensagem atual
        messages.append({
            "role": "user", 
            "content": request.message
        })
        
        # Gera resposta usando Ollama
        response = await ollama_service.generate_chat_response(
            messages=messages,
            stream=False
        )
        
        # Atualiza estado do Tamagotchi
        updated_state = await memory_service.update_interaction(request.message, response)
        
        # Calcula tempo de processamento
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return ChatResponse(
            response=response,
            emotion=updated_state.mood.value if updated_state else "calm",
            energy=updated_state.energy if updated_state else 70,
            happiness=updated_state.happiness if updated_state else 70,
            knowledge=updated_state.knowledge if updated_state else 70,
            response_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Erro no chat: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    memory_service: TamagotchiMemoryService = Depends(get_memory_service)
):
    """Endpoint para chat com streaming"""
    
    try:
        # Gera prompt personalizado
        personalized_prompt = await memory_service.generate_personalized_prompt(request.message)
        
        # Prepara mensagens
        messages = []
        for msg in request.conversation_history[-5:]:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": request.message})
        
        # Função geradora para streaming
        async def generate_stream():
            full_response = ""
            async for chunk in ollama_service.generate_chat_stream(
                messages=messages
            ):
                full_response += chunk
                yield f"data: {chunk}\n\n"
            
            # Atualiza estado após resposta completa
            await memory_service.update_interaction(request.message, full_response)
            yield f"data: [DONE]\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain",
            headers={"Cache-Control": "no-cache"}
        )
        
    except Exception as e:
        logger.error(f"Erro no streaming: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db_manager: ChromaDBManager = Depends(get_chromadb_manager)
):
    """Upload e processamento de documentos PDF"""
    
    # Validações
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Apenas arquivos PDF são suportados")
    
    if file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Arquivo muito grande")
    
    try:
        # Gera ID único para o arquivo
        file_id = str(uuid.uuid4())
        
        # Salva arquivo temporariamente
        upload_dir = settings.get_upload_dir()
        file_path = upload_dir / f"{file_id}_{file.filename}"
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Agenda processamento em background
        background_tasks.add_task(process_document_background, file_id, file_path, db_manager)
        
        return DocumentUploadResponse(
            file_id=file_id,
            filename=file.filename,
            status="processing",
            message="Documento enviado com sucesso. Processamento iniciado.",
            upload_time=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Erro no upload: {e}")
        raise HTTPException(status_code=500, detail=f"Erro no upload: {str(e)}")


@router.get("/documents/{file_id}/status", response_model=DocumentProcessingStatus)
async def get_document_status(file_id: str):
    """Verifica status do processamento de documento"""
    
    # Implementação simplificada - em produção usaria Redis/banco
    return DocumentProcessingStatus(
        file_id=file_id,
        status="completed",
        progress=100,
        message="Documento processado com sucesso",
        chunks_processed=10,
        total_chunks=10
    )


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    request: QueryRequest,
    memory_service: TamagotchiMemoryService = Depends(get_memory_service),
    db_manager: ChromaDBManager = Depends(get_chromadb_manager)
):
    """Consulta RAG nos documentos"""
    
    start_time = datetime.now()
    
    try:
        # Busca documentos relevantes
        results = db_manager.query_documents(
            collection_name="documents",
            query_texts=[request.query],
            n_results=request.max_results
        )
        
        # Prepara contexto
        context = ""
        sources = []
        
        if results and results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                context += f"\n\nDocumento {i+1}:\n{doc}"
                
                metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                sources.append({
                    "document_id": results['ids'][0][i],
                    "content": doc[:200] + "...",
                    "metadata": metadata,
                    "similarity": 1 - results['distances'][0][i] if results['distances'] else 0.5
                })
        
        # Gera resposta usando RAG
        rag_prompt = f"""Baseado nos seguintes documentos, responda à pergunta do usuário:

{context}

Pergunta: {request.query}

Instruções:
1. Use apenas informações dos documentos fornecidos
2. Se não houver informação suficiente, diga que não encontrou
3. Cite as fontes quando relevante
4. Seja preciso e objetivo

Resposta:"""

        # Gera resposta
        answer = await ollama_service.generate_chat_response(
            messages=[{"role": "user", "content": rag_prompt}],
            stream=False
        )
        
        # Atualiza estado do Tamagotchi
        current_state = await memory_service.update_interaction(request.query, answer)
        
        # Calcula confiança baseada na qualidade das fontes
        confidence = min(0.9, len(sources) * 0.2) if sources else 0.1
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return QueryResponse(
            answer=answer,
            sources=sources,
            confidence=confidence,
            processing_time=processing_time,
            tamagotchi_state=current_state
        )
        
    except Exception as e:
        logger.error(f"Erro na consulta RAG: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/search", response_model=MemorySearchResponse)
async def search_memories(
    request: MemorySearchRequest,
    memory_service: TamagotchiMemoryService = Depends(get_memory_service)
):
    """Busca nas memórias do Tamagotchi"""
    
    start_time = datetime.now()
    
    try:
        memories = await memory_service.get_relevant_memories(
            request.query,
            max_memories=request.max_results
        )
        
        # Filtra por importância mínima
        filtered_memories = [
            m for m in memories 
            if m.importance >= request.min_importance
        ]
        
        # Filtra por tipo se especificado
        if request.memory_types:
            filtered_memories = [
                m for m in filtered_memories 
                if m.type in request.memory_types
            ]
        
        search_time = (datetime.now() - start_time).total_seconds()
        
        return MemorySearchResponse(
            memories=filtered_memories,
            total_found=len(filtered_memories),
            search_time=search_time
        )
        
    except Exception as e:
        logger.error(f"Erro na busca de memórias: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tamagotchi/state", response_model=TamagotchiState)
async def get_tamagotchi_state(
    memory_service: TamagotchiMemoryService = Depends(get_memory_service)
):
    """Retorna estado atual do Tamagotchi"""
    return memory_service.current_state


@router.get("/system/status", response_model=SystemStatus)
async def get_system_status(
    memory_service: TamagotchiMemoryService = Depends(get_memory_service),
    db_manager: ChromaDBManager = Depends(get_chromadb_manager)
):
    """Status geral do sistema"""
    
    try:
        # Verifica saúde dos serviços
        ollama_health = await ollama_service.check_health()
        
        # Estatísticas das coleções
        collections_stats = {}
        for collection_name in [settings.DOCUMENTS_COLLECTION, settings.MEMORY_COLLECTION, settings.CONVERSATIONS_COLLECTION]:
            try:
                collection = db_manager.get_collection(collection_name)
                collections_stats[collection_name] = {
                    "count": collection.count(),
                    "status": "healthy"
                }
            except Exception as e:
                collections_stats[collection_name] = {
                    "count": 0,
                    "status": "error",
                    "error": str(e)
                }
        
        # Estatísticas de memória
        memory_stats = await memory_service.get_memory_stats()
        
        services_status = {
            "ollama": ollama_health.get("status", "unknown"),
            "chromadb": "healthy" if collections_stats else "error",
            "memory_service": "healthy",
            "api": "healthy"
        }
        
        overall_status = "healthy" if all(
            status == "healthy" for status in services_status.values()
        ) else "degraded"
        
        return SystemStatus(
            status=overall_status,
            services=services_status,
            tamagotchi_state=memory_service.current_state,
            collections_stats=collections_stats,
            uptime="N/A",  # Implementar contador de uptime
            memory_usage=memory_stats
        )
        
    except Exception as e:
        logger.error(f"Erro no status do sistema: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Função auxiliar para processamento em background
async def process_document_background(file_id: str, file_path: str, db_manager: ChromaDBManager):
    """Processa documento em background"""
    
    try:
        import pypdf
        import pdfplumber
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        
        # Extrai texto do PDF usando pypdf e pdfplumber
        text = ""
        
        # Primeiro tenta com pdfplumber (melhor para texto estruturado)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning(f"Erro com pdfplumber, tentando pypdf: {e}")
            
            # Fallback para pypdf
            with open(file_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        
        # Divide em chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        chunks = text_splitter.split_text(text)
        
        # Gera embeddings
        embeddings = await ollama_service.generate_embeddings(chunks)
        
        # Prepara metadados
        metadatas = []
        ids = []
        for i, chunk in enumerate(chunks):
            metadatas.append({
                "file_id": file_id,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "processed_at": datetime.now().isoformat()
            })
            ids.append(f"{file_id}_chunk_{i}")
        
        # Armazena no ChromaDB
        db_manager.add_documents(
            collection_name="documents",
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )
        
        # Remove arquivo temporário
        os.remove(file_path)
        
        logger.info(f"Documento {file_id} processado com sucesso: {len(chunks)} chunks")
        
    except Exception as e:
        logger.error(f"Erro no processamento do documento {file_id}: {e}")
        # Em produção, atualizaria status no banco